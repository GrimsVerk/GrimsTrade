"""Lane p8-slip-2: which cached files does building W56's dose inputs open?

W56's branch of `panelcycle1.load_gates` builds its dose from `houseval1.load_releases()` (the
Dallas Fed IHPD releases) and its outcome panel from `hhcredit1.load_rets(0)` (French files). This
script runs exactly those two loaders under an audit hook and prints, for every cached file
opened, its sha256, its path under the cache root and `snaps.p8_origin` of that path. No
statistic is computed. Cached files are untrusted downloads: run with `python -I`.

    uv run python -I research/lib/p8slip2_audit.py
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1 as hc
    import houseval1 as hv
    import snaps

    opened: list[str] = []

    def hook(event: str, args: tuple[Any, ...]) -> None:
        if event == "open" and isinstance(args[0], (str, Path)):
            opened.append(str(args[0]))

    root = hc.cache()
    sys.addaudithook(hook)
    hv.load_releases()
    hc.load_rets(0)
    files = sorted({p for p in opened if p.startswith(str(root))})
    lines = []
    for p in files:
        rel = Path(p).relative_to(root)
        lines.append(f"{hashlib.sha256(Path(p).read_bytes()).hexdigest()}  {rel}")
        print(f"{lines[-1]}  p8_origin={snaps.p8_origin(rel)}")
    ihpd = sorted(x for x in lines if "house-value-1/raw/" in x)
    agg = hashlib.sha256("".join(x + "\n" for x in ihpd).encode()).hexdigest()
    print(f"{len(files)} files; IHPD releases {len(ihpd)}, aggregate sha256 {agg}")


if __name__ == "__main__":
    main()
