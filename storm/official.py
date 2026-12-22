"""The contest's own scoring code, loaded unchanged from a clone of github.com/synthdataco/synth-subnet (path in SYNTH_SUBNET)."""

import os, sys, types, importlib.util, hashlib
import numpy as np
from base import DATA, FMT

ROOT = os.environ.get("SYNTH_SUBNET", f"{DATA}/ext/synth-subnet")
FILES = ("synth/validator/crps_calculation.py", "synth/validator/competition_config.py")


def _load(rel):
    p = os.path.join(ROOT, rel)
    s = importlib.util.spec_from_file_location("synth_" + os.path.basename(p)[:-3], p)
    m = importlib.util.module_from_spec(s)
    sys.modules[s.name] = m
    s.loader.exec_module(m)
    return m


_c, _k = [_load(f) for f in FILES]
COMP = {"1h": _k.CRYPTO_1H, "24h": _k.CRYPTO_24H, "eq": _k.COM_EQU_24H}
SHA = {f: hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest()[:16] for f in FILES}


def score(paths, real, fmt):
    """(total, {part: score}). Refuses a real path with holes: the scorer skips them, which flatters any forecast."""
    real = np.asarray(real, float)
    if not np.isfinite(real).all():
        raise ValueError("missing price in the real path")
    c = COMP[fmt]
    p = np.asarray(paths, "f4").astype(float)  # the validator stores float32
    if p.shape != (1000, len(real)) or not np.isfinite(p).all() or (p <= 0).any():
        raise ValueError(f"bad paths {p.shape}")
    t, d = _c.calculate_total_score_for_miner(p, real, c.time_increment, c.scoring_intervals, c.vol_scoring_blocks)
    return t, {x["Interval"]: x["CRPS"] * x.get("Weight", 1.0) for x in d}
