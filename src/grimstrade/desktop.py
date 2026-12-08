"""Jobs for the owner's desktop (data-exit-2; docs/data-sources.md, "The runner's data path").

Two commands, each run by a systemd user timer (`scripts/desktop/install-timers.sh`):

`python -m grimstrade.desktop intraday`: the hourly store, off GitHub. Collects the crypto
hours, futures funding and open interest (`grimstrade.intraday`, keyless exchanges) into
`<cache root>/intraday-desktop/`, never into a repo. No ETF hours: Yahoo's robots.txt disallows
scripts, and the licensed feed's rows may not feed the RL work this store is for. Each run
appends one line to `collect-log.jsonl` there; a gap since the previous run (the desktop was off)
is written into that line. Each series asks its source from its newest stored row on (crypto
hours and open interest page forward from it; funding comes back for the last 12 months the
exchange serves), so a gap inside the source's window is filled by the next run; a longer one
stays a gap and the log says so. The first run seeds the
folder with a copy of the newest GitHub cache entry rescued to
`<cache root>/actions-cache-rescue/intraday-<run>-<attempt>/store`, so the series continue.

`python -m grimstrade.desktop ledger`: the private ledger. In private mode the public record has
no cash, units, equity or daily returns; the owner reads them here. The job fetches the record
branch into a scratch clone under the cache root, re-fetches every downloaded row the record
used since the switch day (exactly the rows its digests list; with the market-data key from the
local key file), replays the ledger with the runner's own code, and checks the result against
the runner's keyed state digest (`publish.commitment`): a match means the private ledger is what
the runner computed. It writes `<private_dir>/ledger/` (the detailed state, the full scoreboard,
backtests and weekly summary, `verify.jsonl`). Nothing it writes goes into this public repo.
Missed days need no catch-up: every run rebuilds the whole ledger from the record.

Settings come from the gitignored `local.toml` (`local.toml.example`): `[cache] root`,
`private_dir`, `[marketdata] env_file` (the key file; `MARKETDATA_API_KEY=<key id>:<secret key>`,
or the key id and secret key on two lines whose names end in `_KEY_ID` and `_SECRET_KEY`) and
`[marketdata] config_file` (the endpoints as one JSON object, the value of the
`MARKETDATA_API_CONFIG` secret). Neither value is ever printed.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from grimstrade import data, intraday, ledger, marketdata, publish, rates, report, sources, weekly

LOCAL = Path(__file__).resolve().parents[2] / "local.toml"
GAP = timedelta(hours=2)  # the collector runs hourly: a longer pause is a gap worth logging
TRAIL_BRANCH = ledger.RECORD_BRANCH


def settings(path: Path = LOCAL) -> dict[str, Any]:
    with path.open("rb") as f:
        cfg: dict[str, Any] = tomllib.load(f)
    return cfg


def _path(value: str, base: Path) -> Path:
    p = Path(os.path.expanduser(value))
    return p if p.is_absolute() else base / p


def cache_root(cfg: Mapping[str, Any], base: Path = LOCAL.parent) -> Path:
    return _path(str(cfg["cache"]["root"]), base)


def private_dir(cfg: Mapping[str, Any], base: Path = LOCAL.parent) -> Path:
    return _path(str(cfg["private_dir"]), base)


def secrets_from(cfg: Mapping[str, Any], base: Path = LOCAL.parent) -> dict[str, str]:
    """The two values the runner gets as Actions secrets, read from the local files named in
    `[marketdata]`. Raises ValueError (naming no value) when one is missing."""
    md = cfg.get("marketdata", {})
    env: dict[str, str] = {}
    if "env_file" in md:
        for line in _path(str(md["env_file"]), base).read_text().splitlines():
            k, sep, v = line.strip().partition("=")
            if sep and not k.startswith("#"):
                env[k.strip()] = v.strip().strip("\"'")
    key = env.get(marketdata.SECRET)
    if not key:
        ids = [v for k, v in env.items() if k.endswith("_KEY_ID")]
        secrets = [v for k, v in env.items() if k.endswith("_SECRET_KEY")]
        if len(ids) == 1 and len(secrets) == 1:
            key = f"{ids[0]}:{secrets[0]}"
    config = env.get(marketdata.CONFIG)
    if not config and "config_file" in md:
        config = _path(str(md["config_file"]), base).read_text().strip()
    if not key or not config:
        raise ValueError("local.toml [marketdata]: the key file or the endpoint config is missing")
    return {marketdata.SECRET: key, marketdata.CONFIG: config}


# --- the hourly collector ---

RESCUED = "actions-cache-rescue"  # <cache root>/<this>/intraday-<run>-<attempt>/store


def newest_rescue(root: Path) -> Path | None:
    """The store of the newest GitHub cache entry rescued to `root` (by run number), or None."""
    found = []
    for d in (root / RESCUED).glob("intraday-*-*"):
        parts = d.name.split("-")
        if (d / "store").is_dir() and parts[1].isdigit() and parts[2].isdigit():
            found.append(((int(parts[1]), int(parts[2])), d / "store"))
    return max(found)[1] if found else None


def seed(base: Path, rescued: Path | None) -> str | None:
    """Before the first run: copy (never move) the newest rescued GitHub store into `base`, so
    every series continues where the GitHub collection stopped. Only into an empty `base`."""
    if rescued is None or (base.exists() and any(base.rglob("*.csv"))):
        return None
    shutil.copytree(rescued, base, dirs_exist_ok=True)
    return rescued.parent.name


def collect(
    base: Path, now: datetime, get: sources.Get = sources.http_get, rescued: Path | None = None
) -> dict[str, Any]:
    """One collector run into `base`; appends its line to `base/collect-log.jsonl`. The first
    run seeds `base` from `rescued` (`seed`)."""
    seeded = seed(base, rescued)
    log = base / "collect-log.jsonl"
    previous = None
    if log.exists() and (lines := log.read_text().splitlines()):
        previous = ledger.parse_time(json.loads(lines[-1])["time"])
    try:
        results = intraday.collect(base, now, get, etf_hours=False)
    except Exception as e:  # noqa: BLE001 - a log line is written whatever happens
        results = {"intraday": f"error: {e!r}"}
    entry: dict[str, Any] = {"time": ledger.iso(now), "results": results}
    if seeded:
        entry["seeded_from"] = seeded
    if previous is not None and now - previous > GAP:
        entry["gap"] = {
            "from": ledger.iso(previous),
            "hours": round((now - previous).total_seconds() / 3600, 1),
            "note": "desktop off or job stopped; series whose source window covers the gap "
            "were filled by this run (crypto hours and open interest: paged from the newest "
            "stored row; funding: the last 12 months), others keep the gap",
        }
    ledger._append(log, entry)
    return entry


# --- the private ledger ---


def restore(root: Path, secret: str, get: sources.Get, now: datetime) -> None:
    """Re-fetch, under the record checkout `root`, exactly the downloaded rows its digests list
    (P2 for the ETFs, the exchanges for crypto, the Treasury and H.15 for the bill rate), each
    rate with the time it was first stored."""
    table = sources.licensed_sources(marketdata.daily_source(secret))
    for sym in data.UNIVERSE:
        rel = data.bars_path(Path(), sym)
        keys = {d.key for d in publish.digests(root, rel)}
        if not keys:
            continue
        stored = data.load(root, sym)
        since = stored[-1].date + timedelta(days=1) if stored else min(map(_day, keys))
        _, bars = sources.fetch_from(sym, since, now, get, continues=bool(stored), table=table)
        data.append(root, sym, [b for b in bars if b.date.isoformat() in keys])
    keys = {d.key for d in publish.digests(root, data.DIVIDENDS)}
    for sym, ticker in sources.DIVIDEND_TICKERS.items():
        mine = {k for k in keys if k.startswith(f"{sym}:")}
        bars = data.load(root, sym)
        if mine and bars:
            fetched = marketdata.dividends(ticker, bars[0].date, get, now)
            keep = [d for d in fetched if f"{sym}:{d.ex_date.isoformat()}" in mine]
            data.append_dividends(root, sym, keep, bars)
    seen = publish.first_seen(root)
    if seen:
        stored_rates = rates.load(root)
        since = stored_rates[-1].date + timedelta(days=1) if stored_rates else min(seen)
        found, _, _ = rates.fetch(since, now, get)
        rates.append(root, [replace(r, seen=seen[r.date]) for _, r in found if r.date in seen])


def _day(k: str) -> Any:
    return datetime.fromisoformat(k).date()


def rebuild(
    root: Path,
    secret: str,
    out: Path,
    now: datetime,
    get: sources.Get = sources.http_get,
    repo: Path = Path("."),
) -> dict[str, Any]:
    """Rebuild the private ledger from the record checkout `root` (its HEAD: one daily run's
    commit) into `out`. Returns the line appended to `out/verify.jsonl`."""
    from grimstrade import run_daily  # the runner's own state rows

    commitments = [json.loads(x) for x in _lines(root / publish.STATE_DIGESTS)]
    if not commitments:
        return {"time": ledger.iso(now), "status": "public mode: the record has no private part"}
    restore(root, secret, get, now)
    history = data.load_all(root)
    results = report.live_results(root, history)
    state = {name: run_daily.state_row(r) for name, r in results.items()}
    last = commitments[-1]
    entry: dict[str, Any] = {
        "time": ledger.iso(now),
        "record_run": last["time"],
        "state_matches_runner": publish.commitment(secret, state) == last["state"],
        "row_problems": publish.compare(root, secret),
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "state.json").write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
    daily = out / "daily"
    daily.mkdir(exist_ok=True)
    (daily / f"{last['time'][:10]}.json").write_text(json.dumps(state, indent=2, sort_keys=True))
    (out / "scoreboard.md").write_text(report.render(root, history, repo))
    (out / "backtest.md").write_text(report.render_backtest(root, history, repo))
    (out / "weekly.md").write_text(weekly.render(root, history, repo))
    ledger._append(out / "verify.jsonl", entry)
    return entry


def _lines(path: Path) -> list[str]:
    return [x for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def _git(*args: str, cwd: Path | None = None) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return out.stdout


def scratch_trail(work: Path, origin: str) -> Path:
    """A clone of the record branch under `work` (made once), reset to the remote's tip."""
    trail = work / "trail"
    if not (trail / ".git").exists():
        work.mkdir(parents=True, exist_ok=True)
        _git("clone", "-q", "--branch", TRAIL_BRANCH, origin, str(trail))
    _git("fetch", "-q", "origin", TRAIL_BRANCH, cwd=trail)
    _git("checkout", "-q", "--force", "-B", TRAIL_BRANCH, f"origin/{TRAIL_BRANCH}", cwd=trail)
    _git("clean", "-q", "-fdx", cwd=trail)  # the last rebuild's re-fetched rows (ours, scratch)
    return trail


def commit_ledger(out: Path, now: datetime) -> str:
    """Commit (only) the ledger folder in the private repo and try to push. Never stashes,
    rebases or touches anyone else's files: a refused push waits for the next run."""
    top = Path(_git("rev-parse", "--show-toplevel", cwd=out).strip())
    rel = out.resolve().relative_to(top.resolve()).as_posix()
    _git("add", "--", rel, cwd=top)
    if not _git("diff", "--cached", "--name-only", "--", rel, cwd=top).strip():
        return "nothing new"
    _git("commit", "-q", "-m", f"grimstrade private ledger {now:%Y-%m-%d}", "--", rel, cwd=top)
    pushed = subprocess.run(["git", "push", "-q"], cwd=top, capture_output=True, check=False)
    return "committed and pushed" if pushed.returncode == 0 else "committed, push refused"


def main(argv: list[str] | None = None, clock: Callable[[], datetime] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("job", choices=["intraday", "ledger"])
    p.add_argument("--commit", action="store_true", help="ledger: commit and push its folder")
    args = p.parse_args(argv)
    now = (clock or (lambda: datetime.now(UTC)))()
    cfg = settings()
    root = cache_root(cfg)
    if args.job == "intraday":
        entry = collect(root / "intraday-desktop", now, rescued=newest_rescue(root))
        print(json.dumps(entry, sort_keys=True))
        return
    secret = secrets_from(cfg)
    os.environ.update(secret)  # for marketdata.authorize / endpoints, this process only
    sys.stdout = publish.Scrubbed(sys.stdout)  # the journal: no prices
    origin = _git("remote", "get-url", "origin", cwd=LOCAL.parent).strip()
    trail = scratch_trail(root / "ledger-work", origin)
    out = private_dir(cfg) / "ledger"
    entry = rebuild(trail, secret[marketdata.SECRET], out, now, repo=LOCAL.parent)
    if args.commit and "status" not in entry:
        entry["commit"] = commit_ledger(out, now)
    print(json.dumps(entry, sort_keys=True))
    sys.stdout.flush()
    if entry.get("state_matches_runner") is False:
        sys.exit(1)


if __name__ == "__main__":
    main()
