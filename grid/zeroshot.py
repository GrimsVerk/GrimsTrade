"""Chronos-3 forecasts issued at 06:00 only, saved at 25 levels, resumable per target.

    python grid/zeroshot.py --size small --cov base --out c3s-base [--only KEY] [--limit N] [--engine ov]

`--cov` picks what the model sees beside the load. `base` is the published setting (radiation, wind
at 80 m, temperature) and reproduces the benchmark's own runner; the others are ours.
Everything it feeds is filtered on `available_at <= issue time`.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from openstef_core.datasets import VersionedTimeSeriesDataset

from gridlib import DATA, dev_keys, key, provider

STEP = pd.Timedelta("15min")
KEEP = [0.005, 0.01, 0.02, *[round(0.05 * i, 2) for i in range(1, 20)], 0.98, 0.99, 0.995]
BASE = ["shortwave_radiation", "wind_speed_80m", "temperature_2m"]


class Engine:
    """ONNX Runtime (as published) or OpenVINO (faster on this processor), same graph."""

    def __init__(self, size: str, kind: str) -> None:
        folder = DATA / "models" / f"chronos-3-{size}"
        path = folder / f"chronos-3-{size}.onnx"
        self.meta = json.loads(path.with_suffix(".metadata.json").read_text())
        self.kind = kind
        if kind == "ort":
            import onnxruntime as ort

            so = ort.SessionOptions()
            so.intra_op_num_threads = 1
            self.s = ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])
            self.names = [i.name for i in self.s.get_inputs()]
        else:
            # Fixed input sizes: twice as fast here, and the free-size graph comes out empty.
            import openvino as ov

            self.core, self.path, self.compiled = ov.Core(), str(path), {}
            self.cfg = {
                "INFERENCE_NUM_THREADS": 1,
                "NUM_STREAMS": 1,
                "INFERENCE_PRECISION_HINT": "f32" if kind == "ov32" else "bf16",
            }

    def run(self, inputs: dict[str, np.ndarray]) -> np.ndarray:
        if self.kind == "ort":
            feed = {k: v for k, v in inputs.items() if k in self.names}
            return self.s.run([self.meta["output_name"]], feed)[0]
        shape = tuple(sorted((k, v.shape) for k, v in inputs.items()))
        if shape not in self.compiled:
            model = self.core.read_model(self.path)
            model.reshape({k: list(v) for k, v in shape})
            self.compiled[shape] = self.core.compile_model(model, "CPU", self.cfg)
        return np.array(self.compiled[shape](inputs)[self.meta["output_name"]])


def calendar_rows(idx: pd.DatetimeIndex) -> np.ndarray:
    loc = idx.tz_convert("Europe/Amsterdam")
    weekend = (loc.day_of_week >= 5).astype("f4")
    import holidays

    hol = holidays.country_holidays("NL", years=[2023, 2024, 2025])
    free = np.array([d in hol for d in loc.date], dtype="f4")
    return np.stack([np.maximum(weekend, free), free])


def build(t, issues, cov, ctx, hor, tp, group_loads):
    """Yield (issue, rows) with rows = target first, then covariates, over context + horizon."""
    load = tp.get_measurements_for_target(t)
    pred = tp.get_predictors_for_target(t)
    ds = VersionedTimeSeriesDataset.concat([load, pred], mode="outer")
    names = list(BASE)
    if cov != "base":
        extra = {
            "wx": ["wind_speed_10m", "cloud_cover", "relative_humidity_2m", "surface_pressure"],
            "price": ["EPEX_NL"],
        }
        for part in cov.split("+"):
            names += [c for c in extra.get(part, []) if c in ds.feature_names]
    for iss in issues:
        lo, hi = iss - ctx * STEP, iss + hor * STEP
        w = (
            ds.filter_by_range(start=max(lo, iss - pd.Timedelta(days=60)), end=hi)
            .filter_by_available_before(iss)
            .select_version()
            .data
        )
        grid = pd.date_range(lo, periods=ctx + hor, freq=STEP)
        m = w[["load", *names]].reindex(grid).to_numpy("f4").T
        if np.isfinite(m[0, :ctx]).sum() == 0:
            continue
        rows = [m]
        if "cal" in cov.split("+"):
            rows.append(calendar_rows(grid))
        if "nb" in cov.split("+"):  # the other stations of the group: average shape, past only
            rows.append(group_loads(t, iss, grid))
        yield iss, np.concatenate(rows).astype("f4")


def pack(mats: list[np.ndarray], ctx: int, text_dim: int | None):
    group = np.concatenate([[i] * len(m) for i, m in enumerate(mats)]).astype("i8")
    first = np.cumsum([0, *[len(m) for m in mats[:-1]]])
    v = np.concatenate(mats)
    mask = np.isfinite(v).astype("f4")
    v = np.nan_to_num(v)
    v[first, ctx:] = 0
    mask[first, ctx:] = 0
    d = {
        "context": v[:, :ctx],
        "attention_mask": mask[:, :ctx],
        "group_ids": group,
        "future_covariates": v[:, ctx:],
        "future_covariates_mask": mask[:, ctx:],
    }
    if text_dim:
        d["text_embeds"] = np.zeros((len(v), 1, text_dim), "f4")
        d["text_mask"] = np.zeros((len(v), 1), "f4")
    return d, first


def group_loader(tp):
    cache: dict = {}

    def f(t, iss, grid):
        if not cache:
            for o in tp.get_targets():
                d = tp.get_measurements_for_target(o).data_parts[0].data
                cache.setdefault(o.group_name, {})[o.name] = d
        out = []
        for name, d in cache[t.group_name].items():
            if name == t.name:
                continue
            s = d.loc[(d.index >= grid[0]) & (d["available_at"] <= iss), "load"]
            s = s[~s.index.duplicated()].reindex(grid)
            out.append(((s - s.mean()) / (s.std() + 1e-9)).to_numpy("f4"))
        with np.errstate(all="ignore"):
            return np.nanmean(np.stack(out), axis=0)[None]

    return f


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--size", default="small")
    p.add_argument("--cov", default="base")
    p.add_argument("--out", required=True)
    p.add_argument("--engine", default="ov32")
    p.add_argument("--days", type=int, default=3, help="horizon in days (published: 3)")
    p.add_argument("--context", type=int, default=0)
    p.add_argument("--batch", type=int, default=4)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--flip", action="store_true", help="forecast minus the load instead")
    p.add_argument("--only", nargs="*")
    p.add_argument("--dev", action="store_true")
    p.add_argument("--part", default="0/1")
    p.add_argument("--minutes", type=float, default=11, help="start no new station after this")
    a = p.parse_args()
    tp = provider()
    ts = tp.get_targets()
    if a.dev:
        dk = dev_keys(ts)
        ts = [t for t in ts if key(t) in dk]
    if a.only:
        ts = [t for t in ts if any(o in key(t) for o in a.only)]
    i, n = map(int, a.part.split("/"))
    e = Engine(a.size, a.engine)
    lv = np.array(e.meta["native_quantiles"])
    keep = np.array([int(np.argmin(np.abs(lv - k))) for k in KEEP])
    patch = e.meta["output_patch_size"]
    ctx = a.context or min(e.meta["context_length"], 60 * 96)
    ctx -= ctx % patch
    hor = (a.days * 96 // patch + 1) * patch
    gl = group_loader(tp)
    out = DATA / "zeroshot" / a.out
    begin = time.time()
    if a.dev:  # two stations of every group first, so early scores cover all groups
        seen: dict[str, int] = {}
        order = []
        for t in ts:
            seen[t.group_name] = seen.get(t.group_name, 0) + 1
            order.append((seen[t.group_name] > 2, len(order)))
        ts = [ts[j] for _, j in sorted(order)]
    ts = ts[i::n]
    for t in ts:
        f = out / t.group_name / f"{t.name}.npz"
        if f.exists():
            continue
        if time.time() - begin > a.minutes * 60:
            raise SystemExit(75)  # not finished: the queue puts the job back
        t0 = time.time()
        first = pd.Timestamp(t.benchmark_start).ceil("D") - pd.Timedelta(hours=18)
        issues = pd.date_range(first, pd.Timestamp(t.benchmark_end), freq="24h")
        issues = issues[issues >= pd.Timestamp(t.benchmark_start)]
        if a.limit:
            issues = issues[60 : 60 + a.limit]
        done_iss, preds, buf, biss = [], [], [], []

        def flush(buf=buf, biss=biss, preds=preds, done_iss=done_iss):
            if not buf:
                return
            d, first_row = pack(buf, ctx, e.meta.get("text_embed_dim"))
            y = e.run(d)[first_row]  # (batch, native quantiles, horizon)
            preds.append(y[:, keep, 72 : 72 + 96].astype("f4"))  # day D only: 18 h to 42 h ahead
            done_iss.extend(biss)
            buf.clear()
            biss.clear()

        for iss, m in build(t, issues, a.cov, ctx, hor, tp, gl):
            if a.flip:
                m[0] *= -1
            buf.append(m)
            biss.append(iss)
            if len(buf) == a.batch:
                flush()
        flush()
        y = np.concatenate(preds)
        if a.flip:
            y = -y[:, ::-1]
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp.npz")
        np.savez(
            tmp,
            issues=np.array([x.value for x in done_iss]),
            q=lv[keep],
            y=y,
        )
        Path(tmp).rename(f)
        dt = time.time() - t0
        print(f"{key(t)}: {len(y)} days, {dt:.0f} s, {dt / len(y):.2f} s/day", flush=True)


if __name__ == "__main__":
    main()
