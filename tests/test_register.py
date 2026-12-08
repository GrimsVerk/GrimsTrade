"""The project-wide tries register (`grimstrade.register`): every try on every pushed branch,
counted once, kept when its branch goes, and the bar a new pick must clear."""

import json
import math
import subprocess
from pathlib import Path
from statistics import NormalDist

import pytest

from grimstrade import ledger, register, stats

HEAD = (
    "# Tries\n\n- `kind`: `variant`, `baseline`, ...\n\n"
    "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return |\n"
    "|---|---|---|---|---|---|---|---:|---:|\n"
)
A = "| 2026-11-13 01:00 | trend | tsmom12 | baseline | train | 1994-02-01 | 2025-11-09 | 1.05 | 9 |"
B = "| 2026-11-13 02:00 | trend | tsmom6 | variant | train | 1994-02-01 | 2025-11-09 | 0.95 | 8 |"
C = "| 2026-11-14 01:00 | carry | band | variant | train | 2021-02-20 | 2025-11-09 | 0.79 | 3 |"
D = "| 2026-11-14 02:00 | carry | band | variant | heldout | 2025-01-01 | 2025-11-09 | -0.65 | 1 |"
E = "| 2026-11-15 01:00 | planted | signal | control | train | 1994-02-01 | 2025-11-09 | 2.0 | 1 |"
F = "| 2026-11-15 02:00 | screen | forecast | screen | train | 2000-01-01 | 2020-12-31 | - | - |"
G = "| 2026-11-15 03:00 | broken |"
PLANTED = "| 2026-11-16 01:00 | planted | x | variant | train | 2000-01-01 | 2020-12-31 | 5.0 | 1 |"
LOCAL = "| 2026-11-16 02:00 | local | y | variant | train | 2000-01-01 | 2020-12-31 | 0.1 | 1 |"


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def push(repo: Path, branch: str, files: dict[str, str], remote: bool = True) -> None:
    """Commit `files` on top of main and file the commit as origin's `branch` (as a fetch
    would), or as a local branch only."""
    git(repo, "checkout", "-q", "--detach", "main")
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", branch)
    git(repo, "update-ref", f"refs/{'remotes/origin' if remote else 'heads'}/{branch}", "HEAD")
    git(repo, "checkout", "-q", "main")


def tries_md(*rows: str) -> dict[str, str]:
    return {"research/tries.md": HEAD + "".join(r + "\n" for r in rows)}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    push(tmp_path, "main", tries_md(A, B))
    push(tmp_path, "carry-2", tries_md(A, B, C, C, D))  # C logged twice: an exact duplicate
    push(tmp_path, "screen-1", tries_md(A, C, E, F, G))  # shares A and one C through history
    trail = {"ledger/tries.jsonl": '{"name":"a"}\n{"name":"b"}\n\n{"name":"c"}\n'}
    push(tmp_path, "paper-trail", {**trail, **tries_md(PLANTED)})
    push(tmp_path, "local-1", tries_md(LOCAL), remote=False)  # not pushed: not in the register
    git(tmp_path, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    return tmp_path


def test_every_pushed_try_is_counted_once(repo: Path) -> None:
    s = register.regenerate(repo)
    # The register holds A, B, C twice, D, E, F. Not G (no Sharpe column), the record's or the
    # unpushed one. C's second copy is identical in every cell: kept, but counted once.
    lines = (repo / register.REGISTER).read_text().splitlines()
    assert len(lines) == 7
    ids = [ln.split('"id":"')[1].split('"')[0] for ln in lines]
    assert sum(i.endswith("-2") for i in ids) == 1  # C's second occurrence
    assert s.tries == 6
    assert s.duplicates == 1
    assert s.families == 4
    assert s.selectable == 3  # A, B, C: variants or baselines on train data
    assert s.without_sharpe == 1
    assert s.live == 3
    assert s.n == 6
    assert s.branches == 3
    bar = (repo / register.BAR).read_text()
    assert "| **N for a new pick** (selectable + search at stated N + live) | **6** |" in bar
    assert "duplicates counted once) | **6** |" in bar
    assert (
        "| Exact duplicate rows ignored (identical in every cell; kept in the register) | 1 |"
        in bar
    )


def test_regenerating_is_stable(repo: Path) -> None:
    register.regenerate(repo)
    first = (repo / register.REGISTER).read_bytes(), (repo / register.BAR).read_bytes()
    register.regenerate(repo)
    assert ((repo / register.REGISTER).read_bytes(), (repo / register.BAR).read_bytes()) == first


def test_a_deleted_branch_keeps_its_tries(repo: Path) -> None:
    register.regenerate(repo)
    git(repo, "update-ref", "-d", "refs/remotes/origin/carry-2")
    s = register.regenerate(repo)
    assert s.tries == 6 and s.selectable == 3  # D and the second C live only in the register
    # The register committed on a branch counts too, even with no copy on disk.
    push(repo, "register-1", {str(register.REGISTER): (repo / register.REGISTER).read_text()})
    assert not (repo / register.REGISTER).exists()  # committed there, gone from main's tree
    assert register.regenerate(repo).tries == 6
    assert len((repo / register.REGISTER).read_text().splitlines()) == 7


def test_a_hand_edited_register_line_is_refused(repo: Path) -> None:
    register.regenerate(repo)
    path = repo / register.REGISTER
    path.write_text(path.read_text().replace('"sharpe":0.79', '"sharpe":1.79', 1))
    with pytest.raises(register.RegisterError, match="does not match"):
        register.regenerate(repo)
    path.write_text("not json\n")
    with pytest.raises(register.RegisterError, match="not a register line"):
        register.regenerate(repo)


def test_the_scoreboard_counts_the_register(repo: Path) -> None:
    register.regenerate(repo)
    for branch in ("carry-2", "screen-1"):
        git(repo, "update-ref", "-d", f"refs/remotes/origin/{branch}")
    # Distinct (idea, variant): trend tsmom12 and tsmom6, carry band, planted signal, screen
    # forecast from the register on disk, plus the unpushed local branch's row.
    assert ledger.research_tries(repo) == 6
    assert sorted(ledger.research_sharpes(repo)) == [0.1, 0.79, 0.95]


def test_the_bar_matches_dsr_1() -> None:
    """dsr-1 (research/dsr-1.md): 947 selectable tries; as 96 independent ones (rho 0.9) a new
    rule needs z >= 4.2, +0.27 Sharpe close to `tsmom12` and +0.50 far; all independent
    +0.32 / +0.59."""
    s = register.Summary(7, 1, [], 0, 936, 11, "-", 1, None, None, [])
    assert s.n == 947
    by = {b.label: b for b in s.bar()}
    assert by["rho 0.9"].n == pytest.approx(95.6)
    assert by["rho 0.9"].z_dsr == pytest.approx(4.2, abs=0.05)
    assert by["rho 0.9"].z_dsr * register.SE_CLOSE == pytest.approx(0.27, abs=0.005)
    assert by["rho 0.9"].z_dsr * register.SE_FAR == pytest.approx(0.50, abs=0.005)
    assert by["independent"].z_dsr * register.SE_CLOSE == pytest.approx(0.32, abs=0.005)
    assert by["independent"].z_dsr * register.SE_FAR == pytest.approx(0.59, abs=0.005)
    assert by["independent"].p_bonferroni == pytest.approx(0.05 / 947)
    assert NormalDist().cdf(by["independent"].z_bonferroni) == pytest.approx(1 - 0.05 / 947)
    # The same E[max Z] as the scoreboard's deflated Sharpe.
    assert register.max_z(100) == pytest.approx(stats.expected_max_sharpe(100, 1.0))


def test_the_sharpe_needed_against_zero_passes_exactly() -> None:
    days, v, n = 3_653, 0.1, 50.0
    need = register.sharpe_needed(n, v, days) / math.sqrt(365)
    sr0 = math.sqrt(v / 365) * register.max_z(n)
    psr = stats.probabilistic_sharpe(stats.Moments(days, need, 0.0, 3.0), sr0)
    assert psr == pytest.approx(0.95, abs=1e-6)


TRIALS = {
    "main_window": "2012-2025",
    "shape": {
        "skew_median": -0.1,
        "skew_p10": -1.0,
        "excess_kurtosis_median": 9.0,
        "excess_kurtosis_p90": 17.0,
    },
    "windows": {
        "1994-2025": {"series": 4, "rho_mean": 0.7, "onc_k": 2},
        "2012-2025": {
            "from": "2012-01-06",
            "to": "2025-11-07",
            "weeks": 722,
            "series": 10,
            "rho_mean": 0.5,
            "rho_median": 0.6,
            "participation_ratio": 2.3,
            "onc_k": 4,
            "onc_k_at_cap": False,
            "cluster_sharpe_var": 0.04,
        },
    },
}


def measure(repo: Path, ids: list[str]) -> None:
    lines = [{"id": i, "kind": "baseline", "weeks": 1657} for i in ids]
    lines.append({"id": "live:x", "kind": "live", "weeks": 1657})
    (repo / register.MOMENTS).write_text("".join(json.dumps(x) + "\n" for x in lines))
    (repo / register.TRIALS).write_text(json.dumps(TRIALS))


def test_the_measured_trial_count_sets_the_bar(repo: Path) -> None:
    s = register.regenerate(repo)
    assert s.measured is None  # without the generated files: assumed rhos, as before
    assert [b.label for b in s.bar()] == ["independent", "rho 0.5", "rho 0.9"]
    ids = [json.loads(ln)["id"] for ln in (repo / register.REGISTER).read_text().splitlines()]
    measure(repo, ids[:2])
    s = register.regenerate(repo)
    assert s.measured is not None
    assert (s.measured.rows, s.measured.live, s.measured.check) == (2, 1, ("1994-2025", 4, 0.7, 2))
    by = {b.label: b.n for b in s.bar()}
    assert by["independent"] == 6
    assert by["measured rho 0.50 (A.3)"] == pytest.approx(0.5 + 0.5 * 6)
    assert by["ONC 4 clusters in 10, scaled to N"] == pytest.approx(4 * 6 / 10)
    assert by["ONC 4 clusters, sample only"] == 4
    head = s.headline()  # the more cautious of A.3 and ONC scaled
    assert head.n == pytest.approx(3.5) and head.label.startswith("measured rho")
    bar = (repo / register.BAR).read_text()
    assert "**The bar for a new pick: N = 3.5 effectively independent trials" in bar
    assert "## The bar per record length" in bar
    assert "| 32 | 1,670 |" in bar
    assert "committed in" not in bar  # no returns store yet
    # register-6: the count is shown as a range with the bar at its cautious end, and the
    # clusters' variance is marked as resting on as many numbers as there are clusters.
    assert "The measured count is a range, not one number: 2.4 (ONC 4 clusters" in bar
    assert "to 3.5 (measured rho 0.50 (A.3)) effectively independent trials" in bar
    assert "the variance of 4 numbers, so rough" in bar


def test_bar_md_counts_the_committed_returns(repo: Path) -> None:
    from grimstrade import returnstore

    register.regenerate(repo)
    ids = [json.loads(ln)["id"] for ln in (repo / register.REGISTER).read_text().splitlines()]
    measure(repo, ids[:2])
    weeks = ["2012-01-06", "2012-01-13"]
    rows = [
        returnstore.Row.of("curve", idea, "v", "2012-01-02", 0.5, weeks, [0.01, -0.02])
        for idea in ("trend", "trend", "carry")
    ]
    rows[1] = returnstore.Row.of("curve", "trend", "w", "2012-01-02", 0.5, weeks, [0.0, 0.0])
    returnstore.write(repo / register.STORE, rows)
    s = register.regenerate(repo)
    assert s.measured is not None and s.measured.stored is not None
    assert s.measured.stored[:2] == (3, 2)
    bar = (repo / register.BAR).read_text()
    assert "committed in `research/register/returns/` (3 series, 2 family files" in bar


def test_a_moments_line_for_an_unknown_try_is_refused(repo: Path) -> None:
    register.regenerate(repo)
    measure(repo, ["0000000000000000-1"])
    with pytest.raises(register.RegisterError, match="not in the register"):
        register.regenerate(repo)


def test_fat_tails_and_short_records_raise_the_sharpe_needed() -> None:
    weeks, v, n, per_year = 522, 0.1, 400.0, 365.25 / 7
    normal = register.sharpe_needed(n, v, weeks, per_year)
    fat = register.sharpe_needed(n, v, weeks, per_year, skew=-1.0, excess_kurtosis=17.0)
    assert fat > normal
    assert register.sharpe_needed(n, v, 2 * weeks, per_year) < normal
    sr = fat / math.sqrt(per_year)
    sr0 = math.sqrt(max(v / per_year, 1 / weeks)) * register.max_z(n)
    psr = stats.probabilistic_sharpe(stats.Moments(weeks, sr, -1.0, 20.0), sr0)
    assert psr == pytest.approx(0.95, abs=1e-6)


def test_shapes_logged_on_any_branch_join_their_register_rows(repo: Path) -> None:
    from grimstrade import tryshape

    shape = tryshape.Shape(1657, -0.1, 9.0, 1.0)
    other = tryshape.Shape(250, 0.2, 3.0, 0.8)
    stray = A.replace("tsmom12", "never-in-tries-md")
    push(
        repo,
        "shape-1",
        {
            **tries_md(A, B, C, C),
            str(register.SHAPES): "".join(
                tryshape.to_line(r, s) + "\n" for r, s in ((B, shape), (C, other), (stray, shape))
            ),
        },
    )
    s = register.regenerate(repo)
    tries = register.read_register((repo / register.REGISTER).read_text(), "x")
    got = register.logged_shapes(repo, tries)
    by_line = {t.id: t.line for t in tries}
    assert sorted(by_line[i] for i in got) == [B, C, C]  # both occurrences of a re-run
    assert {got[i] for i in got if by_line[i] == B} == {shape}
    assert s.logged == (2, 2)  # B and C; C's exact duplicate is not counted
    assert "| Tries whose shape the harness logged" in (repo / register.BAR).read_text()


def test_a_broken_shape_line_is_refused(repo: Path) -> None:
    push(repo, "shape-2", {**tries_md(A), str(register.SHAPES): '{"row": 1}\n'})
    with pytest.raises(register.RegisterError, match="not a shape line"):
        register.regenerate(repo)


def test_the_family_capped_sample_sets_the_bar_and_the_uncapped_one_is_shown(
    repo: Path,
) -> None:
    register.regenerate(repo)
    ids = [json.loads(ln)["id"] for ln in (repo / register.REGISTER).read_text().splitlines()]
    measure(repo, ids[:2])
    main: dict[str, object] = json.loads(json.dumps(TRIALS))["windows"]["2012-2025"]
    capped_main = {**main, "series": 6, "rho_mean": 0.2, "onc_k": 3}
    trials = {
        **TRIALS,
        "family_cap": {
            "cap": 10,
            "families": 3,
            "windows": {"2012-2025": capped_main, "1994-2025": {"series": 3, "rho_mean": 0.6}},
        },
    }
    (repo / register.TRIALS).write_text(json.dumps(trials))
    s = register.regenerate(repo)
    assert s.measured is not None and s.measured.uncapped == (10, 0.5)
    by = {b.label: b.n for b in s.bar()}
    assert by["measured rho 0.20 (A.3, at most 10 per family)"] == pytest.approx(0.2 + 0.8 * 6)
    assert by["ONC 3 clusters in 6, scaled to N"] == pytest.approx(3 * 6 / 6)
    assert by["uncapped sample of 10: rho 0.50 (A.3, register-2)"] == pytest.approx(3.5)
    assert s.headline().n == pytest.approx(0.2 + 0.8 * 6)  # the comparison row never sets it
    assert "at most 10 per family (3 families" in (repo / register.BAR).read_text()


# --- eng-register-n: search rows at their stated N, exact duplicates once ---

S1 = (
    "| 2026-12-08 01:14 | bar-a | post-publication search, N = 208 predictors (counts as 208 "
    "tries, proposal): bar cleared by 0 | search | train | 1974-01-01 | 2025-10-31 "
    "| - | - | - | - |"
)
S2 = (
    "| 2026-12-08 05:25 | bar-b | family Value: N = 1,009 series (counts as 1,009 tries, "
    "proposal); counts at z 1.645/3.18 0/0 | search | train | 1985-01-01 | 2025-10-31 "
    "| - | - | - | - |"
)
NOTE = "| 2026-12-08 00:47 | gate | count note (not a try) | note | train | - | - | - | - | - | - |"


def _try(line: str, k: int = 1) -> register.Try:
    t = register.parse(line, k)
    assert t is not None
    return t


def test_a_search_row_counts_at_its_stated_n(repo: Path) -> None:
    push(repo, "search-1", tries_md(A, S1, S2))
    s = register.regenerate(repo)
    assert (s.search_rows, s.search_n) == (2, 208 + 1009)
    assert s.n == 3 + 208 + 1009 + 3  # selectable A, B, C + the searches + live
    bar = (repo / register.BAR).read_text()
    assert "| Search rows (`search`), counted at their stated N | 2 rows, N 1,217 |" in bar
    assert f"| **N for a new pick** (selectable + search at stated N + live) | **{s.n:,}** |" in bar


@pytest.mark.parametrize(
    "variant",
    [
        "a search of many rules",  # no N at all
        "N = 40 rules",  # N, but not in the convention's phrase
        "counts as 0 tries",  # N < 1
        "counts as 9 tries, then counts as 7 tries",  # two N
    ],
)
def test_a_search_row_without_one_stated_n_stops_the_register(repo: Path, variant: str) -> None:
    bad = S1.replace(S1.split(" | ")[2], variant)
    assert register.cells(bad)[2] == variant
    with pytest.raises(register.RegisterError, match="counts as <N> tries"):
        register.search_n(_try(bad))
    push(repo, "search-2", tries_md(A, bad))
    with pytest.raises(register.RegisterError, match="counts as <N> tries"):
        register.regenerate(repo)


def test_exact_duplicates_count_once_and_are_reported() -> None:
    spaced = NOTE.replace(" | note | ", " |  note  | ")  # another line, the same cells
    near = B.replace("| 8 |", "| 9 |")  # one cell differs: a re-run with other numbers
    tries = [_try(B), _try(B, 2), _try(B, 3), _try(NOTE), _try(spaced), _try(near), _try(S1)]
    tries += [_try(S1, 2)]  # a duplicated search row counts its N once
    kept, dropped = register.distinct(tries)
    assert sorted(t.line for t in kept) == sorted([B, NOTE, near, S1])
    assert [t.id for t in dropped if t.line == B] == [_try(B, 2).id, _try(B, 3).id]
    s = register.summarize(tries, live=None, branches=1)
    assert (s.tries, s.duplicates, s.selectable, s.search_n) == (4, 4, 2, 208)
    assert s.n == 2 + 208
    assert dict(s.by_kind) == {"variant": 2, "note": 1, "search": 1}


def test_a_moments_line_of_an_ignored_duplicate_is_valid_but_not_counted(repo: Path) -> None:
    register.regenerate(repo)
    tries = register.read_register((repo / register.REGISTER).read_text(), "x")
    dup = [t.id for t in tries if t.id.endswith("-2")]
    assert len(dup) == 1  # C's second copy
    first = dup[0].replace("-2", "-1")
    measure(repo, [first, dup[0]])
    s = register.regenerate(repo)
    assert s.measured is not None and (s.measured.rows, s.measured.selectable) == (1, 1)


def test_the_real_ledger_search_rows_parse_and_n_is_the_lead_s_count() -> None:
    """Every `search` row on this checkout's `research/tries.md` states one N; and the register's
    counts on the committed register file (recount-1, `research/gate-null.md`)."""
    root = Path(__file__).resolve().parents[1]
    lines = [ln.strip() for ln in (root / register.TRIES_MD).read_text().splitlines()]
    rows = [t for ln in lines if ln.startswith("| 20") and (t := register.parse(ln, 1))]
    searches = {t.line: register.search_n(t) for t in rows if t.kind == register.SEARCH}
    assert len(searches) >= 6
    osap = [n for line, n in searches.items() if "| osap-bar-1 |" in line]
    aqr = [n for line, n in searches.items() if "| aqr-century-bar-1 |" in line]
    assert osap == [208] and sorted(aqr) == [6, 7, 9, 9, 9]
    committed = root / register.REGISTER
    tries = register.read_register(committed.read_text(), str(committed))
    s = register.summarize(tries, live=12, branches=1)
    assert s.search_n >= 248
    assert s.duplicates >= 42  # 36 baseline re-runs and the three W105 notes twice each
