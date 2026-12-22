# ruff: noqa
import sys

sys.path.insert(0, "code")
from ev import *


def neutral(D, W, pcs=0):
    """Least change (in risk units) that removes dollar and beta exposure over the listed contracts, then back to 1x."""
    w = D.slot(W)
    iv2 = np.where(D.ok, 1 / np.maximum(D.slot(D.vol), 0.002) ** 2, 0)
    bt = np.clip(D.slot(D.beta), 0, 3)
    a11 = iv2.sum(1)
    a12 = (iv2 * bt).sum(1)
    a22 = (iv2 * bt * bt).sum(1)
    y1 = w.sum(1)
    y2 = (w * bt).sum(1)
    det = np.maximum(a11 * a22 - a12**2, 1e-9)
    w = w - iv2 * (
        ((a22 * y1 - a12 * y2) / det)[:, None] + ((a11 * y2 - a12 * y1) / det)[:, None] * bt
    )
    return D.full((w / np.maximum(np.abs(w).sum(1, keepdims=True), 1e-9)).astype("f4"))


if __name__ == "__main__":
    D = Data()
    W = mix(D)
    rows = []
    for nm, X in (("mix", W), ("mix beta-hedged", neutral(D, W))):
        for p in ("fit21-22", "val23-24", "train"):
            rows.append(dict(sig=nm, per=p, **score(D, X, p)))
    register("mix beta-hedged", "risk", rows[-1], "train")
    show(rows)
