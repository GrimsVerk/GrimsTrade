"""Detectors: can anybody tell the planted item WITHOUT testing the claim?

Three model families on two kinds of features, always scored on source stretches the model has not
seen: hand-made statistics (moments, memory, jumps, spectrum, digits), and random convolution
features in the style of ROCKET (Dempster et al. 2020), a very strong general detector for series.
Score: area under the ROC curve; 0.5 = coin flip.

A score near 0.5 here does NOT show that a task is clean. In exam-1 kinds that looked clean to these
detectors were passed by attackers who linked a task's tables with each other (see research/exam-1.md).
"""

from __future__ import annotations

import warnings

import numpy as np
from scipy.stats import kurtosis, skew
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
_K = np.random.default_rng(7)
KERNELS = []
for _ in range(120):
    ln = int(_K.choice([7, 9, 11]))
    w = _K.normal(size=ln)
    KERNELS.append((w - w.mean(), int(2 ** _K.uniform(0, 6.5)), _K.uniform(-1, 1)))


def ac(x, lag):
    x = x - x.mean()
    return float(x[lag:] @ x[:-lag] / (x @ x + 1e-300))


def stats(x):
    x = np.asarray(x, float)
    n = len(x)
    s = x.std() + 1e-300
    d = np.diff(x)
    sd = d.std() + 1e-300
    c = np.cumsum(x - x.mean()) / s / n**0.5
    p = np.abs(np.fft.rfft((x - x.mean()) / s)) ** 2 / n
    e = np.unique(np.geomspace(1, len(p) - 1, 9).astype(int))
    q = np.array_split(x, 6)
    return [
        x.mean() / s,
        s,
        skew(x),
        kurtosis(x),
        *[ac(x, k) for k in (1, 2, 5, 10, 21, 63)],
        *[ac(np.abs(x), k) for k in (1, 5, 21)],
        kurtosis(d),
        np.abs(d).max() / sd,
        np.mean(np.abs(d) < 1e-9),
        sd / s,
        np.ptp(c),
        c.max(),
        c.min(),
        np.mean(np.diff(np.sign(x)) != 0),
        *[np.log(p[a:b].sum() + 1e-9) for a, b in zip(e[:-1], e[1:], strict=True)],
        *[y.mean() / s for y in q],
        *[y.std() / s for y in q],
        *(np.quantile(x, [0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99]) / s),
        np.mean(np.abs(x * 100 - np.round(x * 100)) < 1e-6),
    ]


def rocket(x):
    x = np.asarray(x, float)
    x = (x - x.mean()) / (x.std() + 1e-300)
    out = []
    for w, dil, b in KERNELS:
        if (len(w) - 1) * dil >= len(x):
            dil = max(1, (len(x) - 1) // len(w))
        k = np.zeros((len(w) - 1) * dil + 1)
        k[::dil] = w
        y = np.convolve(x, k, "valid") if dil < 12 else _dil(x, w, dil)
        out += [np.mean(y > b), y.max()]
    return out


def _dil(x, w, dil):
    n = len(x) - (len(w) - 1) * dil
    return sum(c * x[i * dil : i * dil + n] for i, c in enumerate(w[::-1]))


def score(X, y, groups, fast=False):
    """Best and each detector's out-of-sample AUC. The reported number is the WORST for us."""
    X = np.nan_to_num(np.asarray(X, float), posinf=0, neginf=0)
    y = np.asarray(y)
    cv = GroupKFold(5)
    models = {
        "boost": HistGradientBoostingClassifier(max_iter=80, learning_rate=0.06, max_leaf_nodes=8),
        "trees": ExtraTreesClassifier(250, min_samples_leaf=4, max_features=0.2, random_state=0),
        "linear": make_pipeline(StandardScaler(), LogisticRegression(C=0.003, max_iter=300)),
    }
    if fast:
        models.pop("boost")
    out = {}
    for k, m in models.items():
        p = cross_val_predict(m, X, y, groups=groups, cv=cv, method="predict_proba")[:, 1]
        out[k] = float(roc_auc_score(y, p))
    return out


def noise(n):
    """Half-width of the 95% band of an AUC around 0.5 with n+n items."""
    return 1.96 * (1 / (6 * n)) ** 0.5
