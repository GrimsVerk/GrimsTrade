"""review-444: the desktop ledger job's journal gets no price on either stream.

The job scrubbed stdout only; a failed source (`sources.fetch_from` prints "nonsense bar ...
o=<open> h=<high> ...") and a traceback go to stderr, which systemd keeps in the user journal
too. Synthetic numbers and a fake key only.
"""

import json
import sys
from pathlib import Path
from typing import Any

import pytest
from test_private_record import CONFIG, SECRET

from grimstrade import desktop, marketdata, publish


def test_the_desktop_ledger_job_scrubs_stderr_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(marketdata.SECRET, "unset")  # main() writes both; restored after
    monkeypatch.setenv(marketdata.CONFIG, "unset")
    monkeypatch.setattr(sys, "stdout", sys.stdout)
    monkeypatch.setattr(sys, "stderr", sys.stderr)
    monkeypatch.setattr(desktop, "settings", lambda: {"cache": {"root": str(tmp_path)}})
    monkeypatch.setattr(desktop, "secrets_from", lambda cfg: {
        marketdata.SECRET: SECRET, marketdata.CONFIG: json.dumps(CONFIG),
        publish.SALT_SECRET: "ab" * 32})  # fmt: skip
    monkeypatch.setattr(desktop, "_git", lambda *a, **k: "origin")
    monkeypatch.setattr(desktop, "record_checkout", lambda work, origin, now: tmp_path / "run")

    def rebuild(*a: Any, **k: Any) -> dict[str, Any]:
        print("TLT: p2 failed: nonsense bar 2026-11-03: o=442.61 h=400.11", file=sys.stderr)
        print("SPY close 443.32")
        return {"state_matches_runner": True}

    monkeypatch.setattr(desktop, "rebuild", rebuild)
    desktop.main(["ledger"])
    sys.stderr.flush()
    out, err = capsys.readouterr()
    assert "nonsense bar 2026-11-03" in err and "SPY close" in out
    assert "442.61" not in err and "400.11" not in err and "443.32" not in out
