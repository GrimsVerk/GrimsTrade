"""Offline tests of insider-tell-1's SEC fetch (research/lib/insidertell1_fetch.py): the contact
comes only from `<private_dir>/contact.toml`, fails clearly when missing, and never appears in
anything printed, logged or stored. A dummy contact is used; no network."""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import insidertell1_fetch as f  # type: ignore[import-not-found]  # noqa: E402

DUMMY = "dummy-contact@example.invalid"


def _config(tmp: Path, private: str | None = "priv", contact: str | None = DUMMY) -> Path:
    cfg = tmp / "repo" / "local.toml"
    cfg.parent.mkdir(parents=True)
    lines = [] if private is None else [f'private_dir = "../{private}"']
    cfg.write_text("\n".join([*lines, "[cache]", 'root = "x"', ""]))
    if private is not None:
        (tmp / private).mkdir()
        if contact is not None:
            (tmp / private / "contact.toml").write_text(f'contact_email = "{contact}"\n')
    return cfg


def test_quarters_span() -> None:
    qs = f.quarters()
    assert qs[0] == "2006q1" and qs[-1] == "2025q3" and len(qs) == 79


def test_reads_contact_from_private_dir_relative_to_local_toml(tmp_path: Path) -> None:
    assert f.read_contact(_config(tmp_path)) == DUMMY


@pytest.mark.parametrize(
    ("private", "contact", "needle"),
    [(None, None, "private_dir"), ("priv", None, "contact.toml"), ("priv", "", "contact_email")],
)
def test_missing_file_or_key_fails_clearly(
    tmp_path: Path, private: str | None, contact: str | None, needle: str
) -> None:
    with pytest.raises(SystemExit) as e:
        f.read_contact(_config(tmp_path, private, contact))
    assert needle in str(e.value)


def test_wrong_key_fails_without_echoing_the_file(tmp_path: Path) -> None:
    cfg = _config(tmp_path, contact=None)
    (tmp_path / "priv" / "contact.toml").write_text(f'email = "{DUMMY}"\n')
    with pytest.raises(SystemExit) as e:
        f.read_contact(cfg)
    assert "contact_email" in str(e.value) and DUMMY not in str(e.value)


def test_contact_goes_only_into_the_header_never_into_output_or_cache(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    seen: list[dict[str, str]] = []

    def get(url: str, hdr: dict[str, str]) -> bytes:
        seen.append(hdr)
        logging.getLogger("test").info("GET %s", url)
        return b"PK\x03\x04zip"

    root = tmp_path / "cache"
    contact = f.read_contact(_config(tmp_path))
    n = f.fetch_all(root, contact, ["2006q1", "2006q2"], get=get, sleep=lambda s: None)
    assert n == 14 and len(seen) == 2
    assert DUMMY in seen[0]["User-Agent"]  # the header carries it (SEC's policy)
    out = capsys.readouterr()
    stored = "".join(p.read_bytes().decode("latin-1") for p in root.rglob("*") if p.is_file())
    for text in (out.out, out.err, caplog.text, stored):
        assert DUMMY not in text
    man = [json.loads(x) for x in (root / "manifest.jsonl").read_text().splitlines()]
    assert {m["path"] for m in man} == {f"{f.DIR}/{q}_form345.zip" for q in ("2006q1", "2006q2")}
    # a second call skips cached files and requests nothing
    assert f.fetch_all(root, contact, ["2006q1"], get=get, sleep=lambda s: None) == 0
    assert len(seen) == 2


def test_download_error_does_not_echo_headers(tmp_path: Path) -> None:
    def get(url: str, hdr: dict[str, str]) -> bytes:
        raise RuntimeError(f"failed with {hdr}")

    with pytest.raises(SystemExit) as e:
        f.fetch_all(tmp_path, DUMMY, ["2006q1"], get=get, sleep=lambda s: None)
    assert DUMMY not in str(e.value) and "RuntimeError" in str(e.value)
