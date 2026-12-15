"""register-redact-2: stage 2 of `ledger.REDACTED_KEYS` (hashes only, `grimstrade.redactions`).

Stage 2 lists every research key whose text matches a name of the private registry's guard,
matched case-insensitively, one entry per register row (a key on duplicate rows repeats). The
record replaces them in the same migration as stages 0 and 1; the append-only check accepts the
stages only in full and in order. Every text below is made up."""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from grimstrade import ledger, redactions, register

ROW = "| 2026-12-01 10:00 | made-up idea | rule from made-up source qqq | note | - | - | - | - | - | - | - |"  # noqa: E501
EARLY = (
    "| 2026-12-01 09:00 | made-up idea | early rule from qqq | note | - | - | - | - | - | - | - |"  # noqa: E501
)


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def entries(line: str, occurrences: int, stage: int) -> list[ledger.Redaction]:
    """One list entry per occurrence of `line` in the register, as a lane computes them."""
    out = []
    for occ in range(1, occurrences + 1):
        t = register.parse(line, occ)
        assert t is not None
        key = sha(ledger.register_key_variant(t.line, t.variant))
        rid = ledger.OPAQUE_PREFIX + key[:12]
        cells = [t.time, t.idea, rid, t.kind, t.period, t.start, t.end, "-", "-", "-", "-"]
        new = register.Try(
            t.id, "| " + " | ".join(cells) + " |", t.time, t.idea, rid, t.kind, t.period,
            t.start, t.end, t.sharpe,
        )  # fmt: skip
        out.append(ledger.Redaction(key, t.id, sha(new.to_json()), stage))
    return out


@pytest.fixture
def use(monkeypatch: pytest.MonkeyPatch):  # type: ignore[no-untyped-def]
    def apply(listed: list[ledger.Redaction]) -> None:
        monkeypatch.setattr(ledger, "REDACTED_KEYS", tuple(listed))
        monkeypatch.setattr(ledger, "_LISTED", {r.key: r for r in listed})
        monkeypatch.setattr(ledger, "STAGES", tuple(sorted({0} | {r.stage for r in listed})))
        monkeypatch.setattr(register, "REDACTIONS", {r.row: r for r in listed})

    return apply


def test_stage_2_is_shipped_in_order_and_holds_hashes_only() -> None:
    assert ledger.STAGES == (0, 1, 2, 3, 4)  # 3: register-redact-3; 4: append-redact-4
    two = [r for r in ledger.REDACTED_KEYS if r.stage == 2]
    assert len(two) == len(redactions.STAGE_2) == 65
    assert len({r.key for r in two}) == 63
    assert {r.key for r in two}.isdisjoint({r.key for r in ledger.REDACTED_KEYS if r.stage < 2})
    for key, row, redacted in redactions.STAGE_2:
        assert len(key) == len(redacted) == 64 and set(key + redacted) <= set("0123456789abcdef")
        assert register.REDACTIONS[row].key == key


def test_duplicate_rows_of_one_key_share_its_id_and_add_no_key(use) -> None:  # type: ignore[no-untyped-def]
    listed = entries(ROW, 3, 2)
    use(listed)
    tries = [register.parse(ROW, occ) for occ in (1, 2, 3)]
    done = [register.redact(t) for t in tries if t is not None]
    assert {t.variant for t in done} == {listed[0].id}
    assert [t.id for t in done] == [r.row for r in listed]  # ids kept, in order
    assert all(ROW.split("|")[3].strip() not in t.line for t in done)
    key = ledger.register_key_variant(ROW, register.cells(ROW)[2])
    assert ledger.opaque_variant(key) == listed[0].id
    assert ledger.opaque_variant(key, 1) == key  # stage 1 alone leaves it


@pytest.fixture
def staged(tmp_path: Path, use) -> Path:  # type: ignore[no-untyped-def]
    """A record with a stage-1 key, two stage-2 keys and a plain one."""
    one = entries(EARLY, 1, 1)
    two = entries(ROW, 2, 2) + entries(ROW.replace("rule from", "other rule from"), 1, 2)
    use(one + two)
    root = tmp_path / "trail"
    (root / "ledger").mkdir(parents=True)
    git(root, "init", "-q", "-b", "paper-trail")
    keys = [ledger.register_key_variant(x, register.cells(x)[2]) for x in (EARLY, ROW)]
    keys.append(ledger.register_key_variant(ROW, "other " + register.cells(ROW)[2]))
    lines = [{"idea": "made-up idea", "variant": k, "sharpe": None, "seen": "s"} for k in keys]
    lines.append({"idea": "made-up idea", "variant": "plain", "sharpe": None, "seen": "s"})
    text = "".join(json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n" for e in lines)
    (root / ledger.RESEARCH_FLOOR).write_text(text)
    (root / ledger.TRIES).write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "day 1")
    return root


def test_full_stages_in_order_pass_one_by_one_or_at_once(staged: Path) -> None:
    path = staged / ledger.RESEARCH_FLOOR
    original = path.read_bytes()
    assert ledger.opaque_floor(original)[1] == 3
    for k in (1, 2):
        path.write_bytes(ledger.opaque_floor(path.read_bytes(), k)[0])
        git(staged, "commit", "-qam", f"stage {k}")
    assert ledger.check_append_only(path) == 3
    assert path.read_bytes() == ledger.opaque_floor(original)[0]
    assert ledger.opaque_floor(path.read_bytes())[1] == 0  # twice is once
    git(staged, "reset", "-q", "--hard", "HEAD~2")
    path.write_bytes(ledger.opaque_floor(original)[0])  # stages 0..2 at once
    git(staged, "commit", "-qam", "all stages")
    assert ledger.check_append_only(path) == 2


def _swap(b: bytes, old: str, new: str, count: int = -1) -> bytes:
    return b.replace(json.dumps(old).encode(), json.dumps(new).encode(), count)


def _variants(b: bytes) -> list[str]:
    return [json.loads(x)["variant"] for x in b.decode().splitlines()]


@pytest.mark.parametrize(
    "case",
    ["out of order", "partial", "extra key", "other field", "other file"],
)
def test_anything_but_full_stages_in_order_is_refused(staged: Path, case: str) -> None:
    path = staged / ledger.RESEARCH_FLOOR
    data = path.read_bytes()
    first, second, third, plain = _variants(data)
    full2 = ledger.opaque_floor(data, 2)[0]
    if case == "out of order":  # stage 2 without stage 1
        new = _swap(_swap(data, second, ledger.opaque_variant(second) or ""), third,
                    ledger.opaque_variant(third) or "")  # fmt: skip
    elif case == "partial":  # stage 2 with one of its two keys
        new = _swap(ledger.opaque_floor(data, 1)[0], second, ledger.opaque_variant(second) or "")
    elif case == "extra key":  # a key not listed, given an id by the same rule
        new = _swap(full2, plain, ledger.OPAQUE_PREFIX + sha(plain)[:12])
    elif case == "other field":
        new = full2.replace(b'"seen":"s"', b'"seen":"t"', 1)
    else:  # the same redaction in another record file
        other = staged / ledger.TRIES
        other.write_bytes(full2)
        with pytest.raises(ledger.LedgerTampered):
            ledger.check_append_only(other)
        return
    assert new != data
    path.write_bytes(new)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)
    git(staged, "commit", "-qam", case)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)
