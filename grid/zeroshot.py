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


HEAD = "/model/output_patch_embedding/hidden_layer/MatMul"


def with_hidden(path: Path) -> Path:
    """A copy of the network file that also returns the inner state before its last layer."""
    new = path.with_name(path.stem + "-hidden.onnx")
    if not new.exists():
        import onnx

        m = onnx.load(str(path))
        name = next(n.input[0] for n in m.graph.node if n.name == HEAD)
        m.graph.output.append(onnx.helper.make_tensor_value_info(name, onnx.TensorProto.FLOAT, None))
        tmp = new.with_name(f"tmp-{new.name}")
        onnx.save(m, str(tmp))
        tmp.rename(new)
    return new


def ir_file(core, path: str) -> str:
    """The same network in OpenVINO's own file format, which loads without copying the weights."""
    import openvino as ov

    ir = Path(path).with_suffix(".xml")
    if not ir.exists():
        tmp = ir.with_name(f"tmp-{ir.name}")
        ov.save_model(core.read_model(path), tmp, compress_to_fp16=False)
        tmp.with_suffix(".bin").rename(ir.with_suffix(".bin"))
        tmp.rename(ir)
    return str(ir)


def keep_full_precision(model, kind: str) -> None:
    """Allow half precision only in the encoder's large matrix products; keep the rest exact.

    Half precision everywhere costs 6% error; OpenVINO has no Python call for marking layers, so
    this uses its exported C++ function.
    """
    import ctypes
    import glob

    import openvino as ov

    lib = ctypes.CDLL(glob.glob(str(Path(ov.__file__).parent / "libs" / "libopenvino.so.*"))[0])
    f = lib["_ZN2ov18disable_conversionERKSt10shared_ptrINS_4NodeEERKNS_7element4TypeE"]
    f.restype, f.argtypes = None, [ctypes.c_void_p] * 2
    bf16 = ctypes.c_void_p.from_address(id(ov.Type.bf16) + 16).value
    half = [
        o.get_friendly_name() for o in model.get_ordered_ops()
        if o.get_type_name() == "MatMul" and "/encoder/block" in o.get_friendly_name()
    ]  # fmt: skip
    if kind == "mixmlp":
        half = [n for n in half if "attention" not in n]
    if kind == "mixatt":
        half = [n for n in half if "attention" in n]
    for o in model.get_ordered_ops():
        if o.get_type_name() not in ("Constant", "Parameter", "Result") and o.get_friendly_name() not in half:
            f(id(o) + 24, bf16)


class Engine:
    """The same network, run by ONNX Runtime or OpenVINO.

    asis   ONNX Runtime on the processor with the published file, untouched
    ort    the same, with the inner state as an extra output
    cuda   ONNX Runtime on an NVIDIA card, full precision
    ov32   OpenVINO on the processor, full precision
    mix    OpenVINO, large matrix products in half precision; only faster with AMX or AVX512-BF16
    """

    def __init__(self, size: str, kind: str, threads: int = 1) -> None:
        folder = DATA / "models" / f"chronos-3-{size}"
        path = folder / f"chronos-3-{size}.onnx"
        self.meta = json.loads(path.with_suffix(".metadata.json").read_text())
        self.kind = kind
        if kind in ("asis", "ort", "cuda"):
            import onnxruntime as ort

            so = ort.SessionOptions()
            so.intra_op_num_threads = threads
            where = ["CPUExecutionProvider"]
            if kind == "cuda":
                if hasattr(ort, "preload_dlls"):
                    ort.preload_dlls()
                where = [("CUDAExecutionProvider", {"arena_extend_strategy": "kSameAsRequested"}), *where]
            self.s = ort.InferenceSession(
                str(path if kind == "asis" else with_hidden(path)), so, providers=where
            )
            if kind == "cuda" and "CUDAExecutionProvider" not in self.s.get_providers():
                raise SystemExit("the card is not in use: ONNX Runtime fell back to the processor")
            self.names = [i.name for i in self.s.get_inputs()]
            self.want = [self.meta["output_name"]]
            self.want += [o.name for o in self.s.get_outputs() if o.name not in self.want]
        else:
            # Fixed input sizes: twice as fast here, and the free-size graph comes out empty.
            import openvino as ov

            self.core, self.path, self.compiled = ov.Core(), str(path), {}
            self.cfg = {
                "INFERENCE_NUM_THREADS": threads,
                "NUM_STREAMS": 1,
                "INFERENCE_PRECISION_HINT": "f32" if kind == "ov32" else "bf16",
            }

    def run(self, inputs: dict[str, np.ndarray]) -> np.ndarray:
        if self.kind in ("asis", "ort", "cuda"):
            feed = {k: v for k, v in inputs.items() if k in self.names}
            y, *inner = self.s.run(self.want, feed)
            if inner:
                self.hidden = inner[0]
            return y
        shape = tuple(sorted((k, v.shape) for k, v in inputs.items()))
        if shape not in self.compiled:
            model = self.core.read_model(ir_file(self.core, self.path))
            model.reshape({k: list(v) for k, v in shape})
            head = next(o for o in model.get_ordered_ops() if o.get_friendly_name() == HEAD)
            model.add_outputs(head.input(0).get_source_output())
            if self.kind.startswith("mix"):
                keep_full_precision(model, self.kind)
            self.compiled[shape] = self.core.compile_model(model, "CPU", self.cfg)
        r = self.compiled[shape](inputs)
        self.hidden = np.array(r[1])  # what the network knows about each future patch, before its last layer
        return np.array(r[0])


def calendar_rows(idx: pd.DatetimeIndex) -> np.ndarray:
    loc = idx.tz_convert("Europe/Amsterdam")
    weekend = (loc.day_of_week >= 5).astype("f4")
    import holidays

    hol = holidays.country_holidays("NL", years=[2023, 2024, 2025])
    free = np.array([d in hol for d in loc.date], dtype="f4")
    return np.stack([np.maximum(weekend, free), free])


def build(t, issues, cov, ctx, hor, tp, group_loads, days=3):
    """Yield (issue, rows) with rows = target first, then covariates, over context + horizon.

    With `cov` = base the rows equal the benchmark's own, value for value: covariates in the order of the
    dataset, and none beyond `days` although the network's window is a patch longer. With another order and
    a filled last patch, forecasts moved by 0.13% of the station's range on average (one feeder, tiny).
    """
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
    names.sort(key=ds.feature_names.index)
    for iss in issues:
        lo, hi = iss - ctx * STEP, iss + min(hor, days * 96) * STEP
        w = (
            ds.filter_by_range(start=max(lo, iss - max(ctx * STEP, pd.Timedelta(days=60))), end=hi)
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
            s = d.loc[(d.index >= grid[0]) & (d["available_at"] < iss), "load"]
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
    p.add_argument("--engine", default="mix")
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--days", type=int, default=3, help="horizon in days (published: 3)")
    p.add_argument("--context", type=int, default=0)
    p.add_argument("--batch", type=int, default=0)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--flip", action="store_true", help="forecast minus the load instead")
    p.add_argument("--only", nargs="*")
    p.add_argument("--dev", action="store_true")
    p.add_argument("--part", default="0/1")
    p.add_argument("--days-part", default="0/1", help="k/n: every n-th day from the k-th; saved as OUT.k")
    p.add_argument("--minutes", type=float, default=11, help="start no new station after this")
    a = p.parse_args()
    a.batch = a.batch or (16 if a.engine == "cuda" else 4 if a.size == "tiny" else 1)
    tp = provider()
    ts = tp.get_targets()
    if a.dev:
        dk = dev_keys(ts)
        ts = [t for t in ts if key(t) in dk]
    if a.only:
        ts = [t for t in ts if any(o in key(t) for o in a.only)]
    i, n = map(int, a.part.split("/"))
    e = Engine(a.size, a.engine, a.threads)
    lv = np.array(e.meta["native_quantiles"])
    keep = np.array([int(np.argmin(np.abs(lv - k))) for k in KEEP])
    patch = e.meta["output_patch_size"]
    ctx = a.context or min(e.meta["context_length"], 60 * 96)
    ctx -= ctx % patch
    hor = (a.days * 96 // patch + 1) * patch
    gl = group_loader(tp)
    out = DATA / "zeroshot" / (a.out + ("" if a.days_part == "0/1" else "." + a.days_part.split("/")[0]))
    begin = time.time()
    # development stations first, two of every group at the front, so early scores cover all groups
    dk = dev_keys(tp.get_targets())
    seen: dict[str, int] = {}
    order = []
    for j, t in enumerate(ts):
        seen[t.group_name] = seen.get(t.group_name, 0) + (key(t) in dk)
        order.append((key(t) not in dk, seen[t.group_name] > 2, j))
    ts = [ts[j] for *_, j in sorted(order)]
    ts = ts[i::n]
    for t in ts:
        f = out / t.group_name / f"{t.name}.npz"
        if f.exists():
            continue
        if time.time() - begin > a.minutes * 60:
            raise SystemExit(75)  # not finished: the queue puts the job back
        t0, c0 = time.time(), time.process_time()
        first = pd.Timestamp(t.benchmark_start).ceil("D") - pd.Timedelta(hours=18)
        issues = pd.date_range(first, pd.Timestamp(t.benchmark_end), freq="24h")
        issues = issues[issues >= pd.Timestamp(t.benchmark_start)]
        k, every = map(int, a.days_part.split("/"))
        issues = issues[k::every]
        if a.limit:
            issues = issues[60 : 60 + a.limit]
        done_iss, preds, hid, buf, biss = [], [], [], [], []

        def flush(buf=buf, biss=biss, preds=preds, done_iss=done_iss, hid=hid):
            if not buf:
                return
            # A short last batch is filled up with copies: compiling a second input size in one program
            # silently loses the full-precision marks of `mix` (6% error instead of 0.1%).
            real = len(buf)
            buf += [buf[-1]] * (a.batch - real)
            d, first_row = pack(buf, ctx, e.meta.get("text_embed_dim"))
            first_row = first_row[:real]
            y = e.run(d)[first_row]  # (batch, native quantiles, horizon)
            preds.append(y[:, keep, 72 : 72 + 96].astype("f4"))  # day D only: 18 h to 42 h ahead
            if hasattr(e, "hidden"):
                hid.append(e.hidden[first_row][:, 72 // patch : -(-(72 + 96) // patch)].astype("f2"))
            done_iss.extend(biss)
            buf.clear()
            biss.clear()

        for iss, m in build(t, issues, a.cov, ctx, hor, tp, gl, a.days):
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
            **({"h": np.concatenate(hid)} if hid else {}),
        )
        Path(tmp).rename(f)
        dt = time.time() - t0
        cpu = (time.process_time() - c0) / len(y)
        print(f"{key(t)}: {len(y)} days, {dt:.0f} s, {dt / len(y):.2f} s/day, cpu {cpu:.2f}", flush=True)


if __name__ == "__main__":
    main()
