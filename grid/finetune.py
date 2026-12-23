"""Chronos-3 trained further on the stations' own past, walk-forward. Needs torch and a graphics card.

    python grid/samples.py --dev                                       # first, in the usual environment
    python grid/finetune.py --out c3s-ft [--steps 0 --only KEY ...]    # where chronos-forecasting 3.0 is

Every `--every` days the training goes on from the last weights, with outcomes published before the first
issue time that the new weights serve. Days before the first refit are served by the untouched model. The
forecasts are saved like those of `zeroshot.py`. `--steps 0` trains nothing: that must reproduce the
zero-shot forecasts and checks this file.
"""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

import numpy as np
import torch
from chronos import BaseChronosPipeline

DATA = Path(os.environ["GRID_DATA"])
CTX, PATCH, HOR = 5760, 16, 304
KEEP = [0.005, 0.01, 0.02, *[round(0.05 * i, 2) for i in range(1, 20)], 0.98, 0.99, 0.995]
DAY = 86_400_000_000_000
REVISION = "970fce788f2d59b637d65c748afc6e6ee580a14c"  # amazon/chronos-3-small, 18 December 2026


def usable(at: np.ndarray, now: int) -> np.ndarray:
    """Outcomes that may be learned from at the moment `now`: published before it."""
    return np.isfinite(at) & (at < now)


def inputs(x: np.ndarray, dev: str) -> dict:
    """(tasks, rows, steps) to the network's inputs; the rows of a task see each other."""
    n, r, _ = x.shape
    v = torch.from_numpy(x.reshape(n * r, -1)).to(dev)
    return {
        "context": v[:, :CTX],
        "future_covariates": v[:, CTX:],
        "group_ids": torch.arange(n, device=dev).repeat_interleave(r),
        "num_output_patches": HOR // PATCH,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--only", nargs="*")
    p.add_argument("--every", type=int, default=28)
    p.add_argument("--first", type=int, default=400, help="steps at the first refit")
    p.add_argument("--steps", type=int, default=200, help="steps at each later refit")
    p.add_argument("--lr", type=float, default=1e-5)
    p.add_argument("--batch", type=int, default=8, help="station-days per step")
    p.add_argument("--micro", type=int, default=2, help="station-days in memory at once; same gradient")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--device", default="cuda", help="cpu only to test this file")
    a = p.parse_args()
    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    if a.batch % a.micro:
        raise SystemExit("--batch must be a multiple of --micro")
    dev = a.device
    files = sorted((DATA / "samples").glob("*/*.npz"))
    names = [f"{f.parent.name}/{f.stem}" for f in files]
    if a.only:
        files, names = zip(*[(f, n) for f, n in zip(files, names, strict=True) if n in a.only], strict=True)
    S = [dict(np.load(f)) for f in files]
    model = BaseChronosPipeline.from_pretrained(
        "amazon/chronos-3-small", revision=REVISION, device_map=dev, dtype=torch.float32
    ).model
    lv = model.quantiles.detach().cpu().numpy()
    keep = np.array([int(np.argmin(np.abs(lv - k))) for k in KEEP])
    pool = np.array([(s, i) for s, d in enumerate(S) for i in range(len(d["issues"]))])
    iss = np.array([S[s]["issues"][i] for s, i in pool])
    served = np.array([S[s]["served"][i] for s, i in pool])
    got: dict = {}

    @torch.no_grad()
    def serve(rows: np.ndarray) -> None:
        model.eval()
        for c in range(0, len(rows), 16):
            b = pool[rows[c : c + 16]]
            q = model(**inputs(np.stack([S[s]["x"][i] for s, i in b]), dev)).quantile_preds[::4]
            q = q[:, keep, 72 : 72 + 96].float().cpu().numpy()  # day D only
            for (s, i), v in zip(b, q, strict=True):
                got[s, i] = v

    first = iss[served].min()
    start = first + 21 * DAY
    serve(np.flatnonzero(served & (iss < start)))
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=0.01)
    fits = 0
    while start <= iss.max():
        t0, tot = time.time(), []
        n = (a.first if fits == 0 else a.steps) if a.steps else 0
        ok = np.flatnonzero(iss < start)
        known = [usable(S[s]["at"][i], start)[:168].mean() for s, i in pool[ok]]
        ok = ok[np.array(known) > 0.5]
        model.train()
        for step in range(n):
            b = pool[rng.choice(ok, a.batch)]
            x = np.stack([S[s]["x"][i] for s, i in b])
            y = np.full((a.batch, 4, HOR), np.nan, "f4")
            for j, (s, i) in enumerate(b):
                y[j, 0] = np.where(usable(S[s]["at"][i], start), S[s]["y"][i], np.nan)
            y[:, :, 192:] = np.nan  # up to two days ahead: the day that counts and what leads to it
            for g in opt.param_groups:
                g["lr"] = a.lr * min(1, (step + 1) / 40) * (1 - 0.9 * step / n)
            opt.zero_grad(set_to_none=True)
            part = []
            for c in range(0, a.batch, a.micro):  # the loss is an average over rows, so the parts add up
                goal = torch.from_numpy(y[c : c + a.micro].reshape(-1, HOR)).to(dev)
                with torch.autocast(dev, dtype=torch.bfloat16):
                    loss = model(**inputs(x[c : c + a.micro], dev), future_target=goal).loss
                (loss * a.micro / a.batch).backward()
                part.append(loss.item())
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            tot.append(float(np.mean(part)))
        serve(np.flatnonzero(served & (iss >= start) & (iss < start + a.every * DAY)))
        half = len(tot) // 2
        day = np.datetime64(int(start), "ns").astype("datetime64[D]")
        print(
            f"{day}: {len(ok)} samples, {n} steps, loss "
            f"{np.mean(tot[:half] or [0]):.4f} then {np.mean(tot[half:] or [0]):.4f}, "
            f"{time.time() - t0:.0f} s",
            flush=True,
        )
        start += a.every * DAY
        fits += 1
    for s, name in enumerate(names):
        f = DATA / "zeroshot" / a.out / f"{name}.npz"
        f.parent.mkdir(parents=True, exist_ok=True)
        i = np.flatnonzero(S[s]["served"])
        np.savez(f, issues=S[s]["issues"][i], q=lv[keep], y=np.stack([got[s, j] for j in i]))
    used = torch.cuda.max_memory_allocated() // 2**20 if dev == "cuda" else 0
    print("saved", len(names), "stations; card memory", used, "MiB")


if __name__ == "__main__":
    main()
