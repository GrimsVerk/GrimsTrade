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
folder with a copy of the coin series (`crypto-1h/`, `funding/`, `open-interest/`) of the newest
GitHub cache entry rescued to `<cache root>/actions-cache-rescue/intraday-<run>-<attempt>/store`,
so they continue; never its ETF hours or revisions log (`seed`). Revisions of stored coin rows go
to the collector's own `coin-revisions.jsonl` there.

`python -m grimstrade.desktop ledger`: the private ledger. In private mode the public record has
no cash, units, equity or daily returns; the owner reads them here. Everything it keeps lives under
`<cache root>/private-ledger/` (`LEDGER_DIR`), never in any repository: nothing is committed or
pushed, and agents never read that folder (plain code only; docs/data-sources.md). The job reads
the record branch read-only, with no user git config, no credentials and no SSH (`_git`: anonymous
HTTPS for GitHub, a local path in tests), into a bare mirror `trail.git` there. Each run then
clones the branch tip into a new dated folder `runs/<run time>/` and re-fetches into it every
downloaded row the record used since the switch day (exactly the rows its digests list; with the
market-data key from the local key file). Those folders are never cleaned or deleted (owner data
rule 1: downloaded rows are never deleted, scratch included), so every rebuild's re-fetched rows
stay on disk, dated. It replays the ledger with the runner's own code and checks the result
against the runner's keyed state digest (`publish.commitment`): a match means the private ledger
is what the runner computed. It writes, next to `runs/`, the detailed state (`state.json`, from
which a close could be recalculated), `daily/`, the full scoreboard, backtests and weekly summary,
`verify.jsonl`, and `openings.jsonl`: every private decision record with its salt, the opening of
its public commitment (private-publish-2; `publish.opens`), appended once, never rewritten.
Missed days need no catch-up: every run rebuilds the whole ledger.

Settings come from the gitignored `local.toml` (`local.toml.example`): `[cache] root`,
`[marketdata] env_file` (the key file; `MARKETDATA_API_KEY=<key id>:<secret key>`, or the key id
and secret key on two lines whose names end in `_KEY_ID` and `_SECRET_KEY`) and
`[marketdata] config_file` (the endpoints as one JSON object, the value of the
`MARKETDATA_API_CONFIG` secret; a file in the private folder) and `[private] salt_file` (the salt
secret `PRIVATE_SALT_KEY`, mode 600, outside every repository; private-publish-3). No value is
ever printed.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import stat
import subprocess
import sys
import tomllib
from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from grimstrade import (
    data,
    intraday,
    ledger,
    marketdata,
    publish,
    rates,
    reconcile,
    report,
    sources,
    weekly,
)
from grimstrade.strategies import DISCRETE, LIVE

LOCAL = Path(__file__).resolve().parents[2] / "local.toml"
GAP = timedelta(hours=2)  # the collector runs hourly: a longer pause is a gap worth logging
TRAIL_BRANCH = ledger.RECORD_BRANCH
LEDGER_DIR = "private-ledger"  # <cache root>/<this>/: the private ledger; agents never read it


def settings(path: Path = LOCAL) -> dict[str, Any]:
    with path.open("rb") as f:
        cfg: dict[str, Any] = tomllib.load(f)
    return cfg


def _path(value: str, base: Path) -> Path:
    p = Path(os.path.expanduser(value))
    return p if p.is_absolute() else base / p


def cache_root(cfg: Mapping[str, Any], base: Path = LOCAL.parent) -> Path:
    return _path(str(cfg["cache"]["root"]), base)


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
    return {marketdata.SECRET: key, marketdata.CONFIG: config,
            publish.SALT_SECRET: salt_from(cfg, base)}  # fmt: skip


def salt_from(cfg: Mapping[str, Any], base: Path = LOCAL.parent) -> str:
    """The salt secret PRIVATE_SALT_KEY from the file `[private] salt_file` names (outside every
    repository, mode 600; the owner writes it with the one command in docs/data-sources.md, "The
    switch"). Raises ValueError, naming no value, when the setting or the file is missing, the
    file is readable by others, or the value is malformed."""
    name = cfg.get("private", {}).get("salt_file")
    if not name:
        raise ValueError("local.toml [private] salt_file is missing")
    path = _path(str(name), base)
    if not path.is_file():
        raise ValueError("the salt file named in local.toml [private] salt_file is missing")
    if path.stat().st_mode & 0o077:
        raise ValueError("the salt file is readable by others: chmod 600 it")
    value = publish.salt_secret({publish.SALT_SECRET: path.read_text()})
    if value is None:
        raise ValueError("the salt file is empty")
    return value


# --- the hourly collector ---

RESCUED = "actions-cache-rescue"  # <cache root>/<this>/intraday-<run>-<attempt>/store
# The only files the seed copies: the coin series the collector continues (keyless exchanges).
SEEDED = (
    *(f"crypto-1h/{p}.csv" for p in intraday.CRYPTO),
    *(f"{kind}/{s}.csv" for kind in ("funding", "open-interest") for s in intraday.PERPS),
)
# The desktop collector's own revisions log: coin series only, never seeded. Not the runner's
# `intraday.REVISIONS`, whose GitHub-era copy also holds ETF-hour lines (P0) and stays in the
# rescues.
COIN_REVISIONS = "coin-revisions.jsonl"


def newest_rescue(root: Path) -> Path | None:
    """The store of the newest GitHub cache entry rescued to `root` (by run number), or None.
    An entry or store that is a symbolic link is never taken (its rows could be anything)."""
    found = []
    for d in (root / RESCUED).glob("intraday-*-*"):
        parts = d.name.split("-")
        store = d / "store"
        if d.is_symlink() or store.is_symlink() or not store.is_dir():
            continue
        if parts[1].isdigit() and parts[2].isdigit():
            found.append(((int(parts[1]), int(parts[2])), store))
    return max(found)[1] if found else None


_CLOEXEC = getattr(os, "O_CLOEXEC", 0)
_DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | _CLOEXEC  # a folder, never through a link
_NEW = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | _CLOEXEC  # a new file, no overwrite


def _copy_one(src_root: int, dst_root: Callable[[], int], rel: str) -> bool:
    """Copy `rel` (`<folder>/<name>`) from the open rescued store `src_root` into the store opened
    by `dst_root`, each step relative to an open folder with O_NOFOLLOW (a link swapped in at any
    step makes the open fail; no check-then-use race). The source must be a regular file with one
    hard link (`fstat` of the open file); the destination is created new (O_EXCL), never written
    through a link and never overwritten. False if anything does not hold."""
    folder, name = rel.split("/")
    fds: list[int] = []
    try:
        fds.append(os.open(folder, _DIR, dir_fd=src_root))
        src = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | _CLOEXEC, dir_fd=fds[-1])
        fds.append(src)
        st = os.fstat(src)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            return False
        root = dst_root()
        with contextlib.suppress(FileExistsError):
            os.mkdir(folder, 0o755, dir_fd=root)
        fds.append(os.open(folder, _DIR, dir_fd=root))
        dst = os.open(name, _NEW, 0o600, dir_fd=fds[-1])
        fds.append(dst)
        while chunk := os.read(src, 1 << 20):
            view = memoryview(chunk)
            while view:
                view = view[os.write(dst, view) :]
        os.fchmod(dst, stat.S_IMODE(st.st_mode))
        os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))
        return True
    except OSError:
        return False
    finally:
        for fd in reversed(fds):
            os.close(fd)


def seed(base: Path, rescued: Path | None) -> str | None:
    """Before the first run: copy (never move) the coin series (`SEEDED`: `crypto-1h/`, `funding/`,
    `open-interest/`) of the newest rescued GitHub store into `base`, so each continues where the
    GitHub collection stopped. Nothing else: not the ETF hours (`etf-1h/`, held P0 rows from the
    old price host, which may never feed the RL work this store is for and, once copied, could
    never be deleted) and not the runner's `revisions.jsonl` (its ETF-hour lines; the collector
    keeps its own `COIN_REVISIONS`). Only into a `base` with no CSV file under it. Nothing is
    seeded when `base`, the rescued store, or a target folder or file in `base` is a symbolic
    link. Each file is copied by `_copy_one`: opened once, through no link, a regular file with
    one hard link, written to a new file only. Returns the rescued entry's name if anything was
    copied."""
    if rescued is None or rescued.is_symlink() or base.is_symlink():
        return None
    if base.exists() and any(base.rglob("*.csv")):
        return None
    dirs = {Path(rel).parent for rel in SEEDED}
    if any((base / d).is_symlink() for d in dirs) or any((base / r).is_symlink() for r in SEEDED):
        return None
    try:
        src_root = os.open(rescued, _DIR)
    except OSError:
        return None
    opened: list[int] = []

    def dst_root() -> int:  # `base` is made and opened only when there is a file to copy
        if not opened:
            base.mkdir(parents=True, exist_ok=True)
            opened.append(os.open(base, _DIR))
        return opened[0]

    try:
        copied = [rel for rel in SEEDED if _copy_one(src_root, dst_root, rel)]
    finally:
        for fd in (src_root, *opened):
            os.close(fd)
    return rescued.parent.name if copied else None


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
        results = intraday.collect(base, now, get, etf_hours=False, revisions=COIN_REVISIONS)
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
    *,
    salt: str,
) -> dict[str, Any]:
    """Rebuild the private ledger from the record checkout `root` (its HEAD: one daily run's
    commit) into `out`. Returns the line appended to `out/verify.jsonl`. `secret`: the
    market-data key (re-fetching); `salt`: the salt secret (every keyed digest, commitment and
    salt; private-publish-3)."""
    from grimstrade import run_daily  # the runner's own state rows

    commitments = [json.loads(x) for x in _lines(root / publish.STATE_DIGESTS)]
    if not commitments:
        return {"time": ledger.iso(now), "status": "public mode: the record has no private part"}
    out.mkdir(parents=True, exist_ok=True)
    restore(root, secret, get, now)
    history = data.load_all(root)
    # The private decision records: those the private ledger already holds (checked against
    # their commitments), the rest rebuilt and checked the same way; each new one, with its
    # salt, is added to `openings.jsonl` there, so a later code change cannot lose it.
    openings = out / "openings.jsonl"
    known = {x["commitment"]: x["record"] for x in map(json.loads, _lines(openings))}
    opened, unopened = publish.reopen(root, salt, history, LIVE, DISCRETE, known)
    for c, rec in opened.items():
        if c not in known:
            salt_hex = publish.decision_salt(salt, rec["strategy"], rec["time"]).hex()
            ledger._append(openings, {"commitment": c, "salt": salt_hex, "record": rec})
    results = report.live_results(root, history)
    state = {name: run_daily.state_row(r) for name, r in results.items()}
    last = commitments[-1]
    entry: dict[str, Any] = {
        "time": ledger.iso(now),
        "record_run": last["time"],
        "state_matches_runner": publish.commitment(salt, state) == last["state"],
        "row_problems": publish.compare(root, salt),
        "unopened": unopened,
        # The detail the public problem lines leave out (private-publish-3): the record checks.
        "reconcile": reconcile.check_state(root, results, state=state),
    }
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


# The record is read with no user or system git config (no identity, no URL rewrite to SSH, no
# credential helper), no prompt, and only the https and local transports.
_GIT_ENV = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_SSH_COMMAND": "false",
}
_GIT_SAFE = ("-c", "protocol.allow=never", "-c", "protocol.https.allow=always",
             "-c", "protocol.file.allow=always", "-c", "credential.helper=")  # fmt: skip


def _git(*args: str, cwd: Path | None = None) -> str:
    env = {**os.environ, **_GIT_ENV}
    cmd = ["git", *_GIT_SAFE, *args]
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True, env=env)
    return out.stdout


def public_url(remote: str) -> str:
    """The anonymous HTTPS address of a GitHub remote given in SSH form (a local path or an
    https address is kept): the record is public, so reading it needs no key and no login."""
    for prefix in ("git@github.com:", "ssh://git@github.com/"):
        if remote.startswith(prefix):
            return "https://github.com/" + remote.removeprefix(prefix)
    if remote.startswith(("ssh://", "git@")):
        raise ValueError("the record is read over https or from a local path, never over SSH")
    return remote


def record_checkout(work: Path, origin: str, now: datetime) -> Path:
    """A fresh clone of the record branch's tip in a new dated folder `work/runs/<now>/`, made
    from the bare mirror `work/trail.git` after a read-only fetch. Nothing under `work` is ever
    cleaned or deleted: each run's re-fetched rows stay in its own folder."""
    mirror = work / "trail.git"
    if not mirror.exists():
        work.mkdir(parents=True, exist_ok=True)
        _git("init", "-q", "--bare", str(mirror))
    spec = f"+refs/heads/{TRAIL_BRANCH}:refs/heads/{TRAIL_BRANCH}"
    _git("fetch", "-q", public_url(origin), spec, cwd=mirror)
    run = work / "runs" / now.strftime("%Y-%m-%dT%H%M%SZ")
    n = 1
    while run.exists():  # never reuse (and so never overwrite) an earlier run's folder
        run = run.with_name(f"{run.name.split('.')[0]}.{n}")
        n += 1
    run.parent.mkdir(parents=True, exist_ok=True)
    _git("clone", "-q", "--branch", TRAIL_BRANCH, str(mirror), str(run))
    return run


def main(argv: list[str] | None = None, clock: Callable[[], datetime] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("job", choices=["intraday", "ledger"])
    args = p.parse_args(argv)
    now = (clock or (lambda: datetime.now(UTC)))()
    cfg = settings()
    root = cache_root(cfg)
    if args.job == "intraday":
        entry = collect(root / "intraday-desktop", now, rescued=newest_rescue(root))
        print(json.dumps(entry, sort_keys=True))
        return
    secret = secrets_from(cfg)
    # For marketdata.authorize / endpoints, this process only (the salt stays out of the env).
    os.environ.update({k: v for k, v in secret.items() if k != publish.SALT_SECRET})
    sys.stdout = publish.Scrubbed(sys.stdout)  # the journal: no prices
    sys.stderr = publish.Scrubbed(sys.stderr)  # failures and tracebacks quote prices too
    origin = _git("remote", "get-url", "origin", cwd=LOCAL.parent).strip()
    out = root / LEDGER_DIR
    trail = record_checkout(out, origin, now)
    entry = rebuild(trail, secret[marketdata.SECRET], out, now, repo=LOCAL.parent,
                    salt=secret[publish.SALT_SECRET])  # fmt: skip
    print(json.dumps(entry, sort_keys=True))
    sys.stdout.flush()
    if entry.get("state_matches_runner") is False:
        sys.exit(1)


if __name__ == "__main__":
    main()
