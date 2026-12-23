import numpy as np, pandas as pd
from gridlib import *
from stack import *
from train import WIDE
import glob, sys

name = sys.argv[1]
for f in sorted((DATA / "zeroshot" / name).glob("*/*.npz")):
    k = f"{f.parent.name}/{f.stem}"
    d = pd.read_parquet(CACHE / "table" / f"{k}.parquet")
    q = zeroshot_on(d.index, name, k)
    m = d.scored.to_numpy() & np.isfinite(q).all(1)
    y = d.y.to_numpy()[m]
    q = q[m]
    ix = d.index[m]
    R = np.quantile(y, 0.99) - np.quantile(y, 0.01)
    w = np.clip(abs(y) / np.quantile(abs(y), 0.99), 0.1, 1)
    c = wcrps_rows(y, q) / R * w / w.mean()
    s = pd.Series(c, ix)
    day = s.groupby(ix.date).mean().sort_values(ascending=False)
    res = pd.Series(y - q[:, 3], ix) / R
    print(
        k[:44].ljust(45),
        "%.4f" % c.mean(),
        "top5%% days share %.2f" % (day.head(len(day) // 20).sum() / day.sum()),
        "bias %.3f" % res.mean(),
        "dayac1 %.2f" % res.groupby(ix.date).mean().autocorr(1),
        "sameslot lag2 %.2f" % res.corr(res.shift(192)),
        "cov90 %.2f" % ((y >= q[:, 0]) & (y <= q[:, 6])).mean(),
        str(day.index[0]),
        str(day.index[1]),
    )
