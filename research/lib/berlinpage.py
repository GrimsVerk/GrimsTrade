"""Berlin price lists: cut a scanned newspaper page into sharp, numbered strips.

    python research/lib/berlinpage.py cut PAGE.jpg OUTDIR [--columns N] [--lines 36] [--pitch 30]
    python research/lib/berlinpage.py line PAGE.jpg OUTDIR/strips.json OUT.png 141 208

Steps: even out the paper's shade, straighten the page, find the printed columns, find every
printed line in each column, then write strips of N lines. Each strip shows the line numbers
in its margin, so two separate readings of a page can be lined up exactly and a skipped line
is seen at once. `strips.json` keeps where every line sits on the scan, for zooming in on one
disputed row (`line`). Needs numpy, scipy and Pillow. No network.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage, signal

Image.MAX_IMAGE_PIXELS = 400_000_000
Gray = NDArray[np.float32]  # 0 = ink, 1 = paper


@dataclass(frozen=True)
class Strip:
    name: str
    column: int
    first: int  # printed line numbers, counted down the whole page, column after column
    last: int
    box: tuple[int, int, int, int]  # on the straightened page: left, top, right, bottom
    lines: tuple[int, ...]  # y of each line's middle on the straightened page
    size: tuple[int, int]  # of the strip image
    slope: float = 0.0  # fall of this column's lines, taken out before cutting

    @property
    def tokens(self) -> int:
        return image_tokens(*self.size)


def image_tokens(w: int, h: int) -> int:
    """The published rule of thumb for what an image costs to read: width x height / 750."""
    return round(w * h / 750)


def load(path: Path) -> Gray:
    im = Image.open(path)
    return np.asarray(im.convert("L"), dtype=np.float32) / 255.0


def flatten(g: Gray, cell: int = 48) -> Gray:
    """Divide by the paper's own brightness (90th percentile of blocks), so stains even out."""
    h, w = g.shape
    ny, nx = max(1, h // cell), max(1, w // cell)
    cut = g[: ny * cell, : nx * cell] if h >= cell and w >= cell else g
    if cut.shape != (ny * cell, nx * cell):
        return g
    blocks = cut.reshape(ny, cell, nx, cell).swapaxes(1, 2).reshape(ny, nx, -1)
    paper = ndimage.median_filter(np.percentile(blocks, 90, axis=2), size=5)
    big = ndimage.zoom(paper, (h / ny, w / nx), order=1, grid_mode=True, mode="nearest")
    return np.clip(g / np.maximum(big[:h, :w], 0.15), 0, 1).astype(np.float32)


def ink(g: Gray) -> NDArray[np.bool_]:
    """Dark pixels, by Otsu's threshold kept in a sane range."""
    hist, edges = np.histogram(g, bins=128, range=(0, 1))
    p = hist / hist.sum()
    w = np.cumsum(p)
    m = np.cumsum(p * (edges[:-1] + edges[1:]) / 2)
    between = (m[-1] * w - m) ** 2 / np.maximum(w * (1 - w), 1e-9)
    t = float(np.clip(edges[1:][int(np.argmax(between))], 0.35, 0.8))
    return g < t


def skew(g: Gray, limit: float = 2.0) -> float:
    """Angle in degrees that makes the printed lines level: sharpest row profile wins."""
    step = max(1, max(g.shape) // 1400)
    small = ink(g)[::step, ::step].astype(np.float32)

    def sharp(angle: float) -> float:
        r = ndimage.rotate(small, angle, reshape=False, order=1)
        prof = r[:, r.shape[1] // 10 : -r.shape[1] // 10].sum(axis=1)
        return float(np.square(np.diff(prof)).sum())

    best = max(np.arange(-limit, limit + 0.01, 0.25), key=sharp)
    return float(max(np.arange(best - 0.2, best + 0.21, 0.05), key=sharp))


def rotate(g: Gray, angle: float) -> Gray:
    if abs(angle) < 0.03:
        return g
    out: Gray = ndimage.rotate(g, angle, reshape=False, order=1, cval=1.0)
    return out


def paper_only(g: Gray) -> Gray:
    """Blank out the black film border: keep the biggest bright area, as a box."""
    f = max(1, max(g.shape) // 500)
    small = ndimage.uniform_filter(g[::f, ::f], 5)
    lab, n = ndimage.label(small > 0.55 * np.percentile(small, 90))
    if n == 0:
        return g
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    on = lab == int(np.argmax(sizes))
    ys = np.flatnonzero(on.mean(axis=1) > 0.5 * on.mean(axis=1).max()) * f
    xs = np.flatnonzero(on.mean(axis=0) > 0.5 * on.mean(axis=0).max()) * f
    out = np.full_like(g, float(np.percentile(small, 90)))
    box = np.s_[ys[0] : ys[-1] + f, xs[0] : xs[-1] + f]
    out[box] = g[box]
    return out


def text_block(k: NDArray[np.bool_]) -> tuple[int, int, int, int]:
    """Box round the print: from the first to the last stretch that holds a fair share of ink."""

    def span(prof: NDArray[np.float64]) -> tuple[int, int]:
        s = ndimage.uniform_filter1d(prof, max(5, len(prof) // 35), mode="constant")
        on = np.flatnonzero(s > 0.25 * np.percentile(s, 75))
        return (int(on[0]), int(on[-1]) + 1) if len(on) else (0, len(prof))

    t, b = span(k.mean(axis=1))
    le, r = span(k[t:b].mean(axis=0))
    return le, t, r, b


def find_rules(k: NDArray[np.bool_], least: float = 0.45) -> list[int]:
    """x of the long upright rules between columns. Each short piece of a rule is found on its
    own, so a rule that bends or breaks is still seen; `least` = share of the height covered."""
    h, w = k.shape
    piece = max(15, h // 60)
    # Allow a lean: smear ink sideways a little before looking for upright runs.
    fat = ndimage.binary_dilation(k, np.ones((1, 3), bool))
    upright = ndimage.binary_opening(fat, np.ones((piece, 1), bool))
    near = max(2, w // 500)
    seen = ndimage.binary_dilation(upright, np.ones((1, 2 * near + 1), bool)).mean(axis=0)
    peaks, _ = signal.find_peaks(seen, height=least, distance=max(5, w // 40), plateau_size=1)
    return [int(p) for p in peaks]


def find_columns(k: NDArray[np.bool_], want: int | None = None) -> list[tuple[int, int]]:
    """Printed columns as (left, right). Upright rules first; with `want`, the evenly spaced
    set of cuts that best follows rules or empty gutters."""
    h, w = k.shape
    if want:
        # Cost of a cut at x: ink there, less a bonus for a rule. Near-even widths.
        prof = ndimage.uniform_filter1d(k.mean(axis=0), max(3, w // 400))
        near = np.zeros(w)
        for x in find_rules(k, 0.3):
            near[max(0, x - 3) : x + 4] = 1
        cost = prof / max(float(prof.mean()), 1e-9) - 3 * near
        step, cuts = w / want, [0]
        for i in range(1, want):
            c, d = int(i * step), int(step * 0.18)
            lo, hi = max(cuts[-1] + int(step * 0.6), c - d), c + d
            cuts.append(lo + int(np.argmin(cost[lo:hi])))
        cuts.append(w)
    else:
        cuts = [0, *[x for x in find_rules(k) if w * 0.04 < x < w * 0.96], w]
    return [(a, b) for a, b in zip(cuts, cuts[1:], strict=False) if b - a > w * 0.06]


def shear(g: Gray, slope: float, middle: float | None = None) -> Gray:
    """Slide each pixel column up or down so lines that fall by `slope` come out level. A page
    bends on film, so each printed column needs its own small correction."""
    if abs(slope) < 0.0005:
        return g
    w = g.shape[1]
    mid = w / 2 if middle is None else middle
    out = np.empty_like(g)
    for x in range(w):
        out[:, x] = np.roll(g[:, x], -round(slope * (x - mid)))
    return out


def upright(page: Gray, lean: float, middle: float) -> Gray:
    """Take out a sideways lean, so a printed column does not wander out of its strip."""
    out: Gray = np.ascontiguousarray(shear(page.T, lean, middle).T)
    return out


def column_slope(k: NDArray[np.bool_], limit: float = 0.03) -> float:
    """Slope that makes this column's row profile sharpest."""
    n = 12
    bands = [k[:, int(i * k.shape[1] / n) : int((i + 1) * k.shape[1] / n)] for i in range(n)]
    profs = [ndimage.gaussian_filter1d(b.mean(axis=1).astype(float), 1.5) for b in bands]
    mids = [(i + 0.5) / n * k.shape[1] - k.shape[1] / 2 for i in range(n)]

    def sharp(sl: float) -> float:
        tot = sum(np.roll(p, -round(sl * m)) for p, m in zip(profs, mids, strict=True))
        return float(np.square(np.diff(tot)).sum())

    return float(max(np.arange(-limit, limit + 1e-9, 0.001), key=lambda s: (sharp(s), -abs(s))))


def line_pitch(prof: NDArray[np.float64], lo: int = 10, hi: int = 120) -> int:
    """Distance between printed lines, from how the row profile repeats."""
    x = prof - ndimage.uniform_filter1d(prof, 4 * hi)
    ac = signal.correlate(x, x, mode="full", method="fft")[len(x) - 1 :]
    hi = min(hi, len(ac) - 2)
    peaks, _ = signal.find_peaks(ac[lo:hi])
    if not len(peaks):
        return lo + int(np.argmax(ac[lo:hi]))
    best = peaks[np.argmax(ac[lo:hi][peaks])]
    # The first repeat nearly as strong as the best one is the true pitch, not its double.
    first = next(p for p in peaks if ac[lo + p] > 0.6 * ac[lo + best])
    return lo + int(first)


def find_lines(k: NDArray[np.bool_], pitch: int | None = None) -> tuple[list[int], int]:
    """y of the middle of every printed line in one column, and the pitch used."""
    w = k.shape[1]
    body = k[:, int(w * 0.03) : int(w * 0.97)]
    prof = body.mean(axis=1).astype(np.float64)
    prof = np.where(prof > 0.7, 0.0, prof)  # level rules
    p = pitch or line_pitch(prof)
    s = ndimage.gaussian_filter1d(prof, p / 6)
    floor = 0.18 * float(np.percentile(s, 90))
    peaks, _ = signal.find_peaks(s, distance=max(3, round(p * 0.62)), height=floor)
    return [int(y) for y in peaks], p


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype("DejaVuSansMono-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


MARGIN = 58


def draw_strip(
    column: Gray, box: tuple[int, int, int, int], ys: Sequence[int], first: int, scale: float
) -> Image.Image:
    """One strip, enlarged, with every line's number in red in the margin."""
    x0, y0, x1, y1 = box
    cut = np.clip(column[y0:y1], 0, 1)
    im = Image.fromarray((cut * 255).astype(np.uint8))
    size = (max(1, round((x1 - x0) * scale)), max(1, round((y1 - y0) * scale)))
    im = im.resize(size, Image.Resampling.LANCZOS)
    out = Image.new("RGB", (size[0] + MARGIN, size[1]), "white")
    out.paste(im.convert("RGB"), (MARGIN, 0))
    d = ImageDraw.Draw(out)
    font = _font(17)
    for i, y in enumerate(ys):
        yy = round((y - y0) * scale)
        d.text((4, yy - 10), str(first + i), fill=(200, 0, 0), font=font)
        d.line((MARGIN - 8, yy, MARGIN - 1, yy), fill=(200, 0, 0))
    return out


def prepare(path: Path) -> tuple[Gray, float]:
    g = flatten(paper_only(load(path)))
    a = skew(g)
    return rotate(g, a), a


def cut(
    path: Path,
    out: Path,
    columns: int | None = None,
    per_strip: int = 36,
    pitch_px: int = 30,
    offset: int = 0,
    tag: str = "",
    region: tuple[float, float, float, float] | None = None,
) -> list[Strip]:
    """Write the strips and strips.json. `offset` shifts where strips begin (second reading),
    while the line numbers stay the same. `region` = left, top, right, bottom as shares of the
    page, when the list fills only part of it."""
    out.mkdir(parents=True, exist_ok=True)
    page, angle = prepare(path)
    k = ink(page)
    if region:
        h, w = k.shape
        le, top = round(region[0] * w), round(region[1] * h)
        ri, bot = round(region[2] * w), round(region[3] * h)
    else:
        le, top, ri, bot = text_block(k)
    lean, middle = column_slope(k[top:bot, le:ri].T), (top + bot) / 2
    page = upright(page, lean, middle)
    kk = ink(page)[top:bot, le:ri]
    strips: list[Strip] = []
    number = 1
    pitches = []
    for c, (a, b) in enumerate(find_columns(kk, columns), 1):
        slope = column_slope(kk[:, a:b])
        ys, p = find_lines(shear(kk[:, a:b].astype(np.float32), slope) > 0.5)
        pitches.append(p)
        if not ys:
            continue
        x0, x1 = max(0, le + a - p // 2), min(page.shape[1], le + b + p // 2)
        straight = shear(page[:, x0:x1], slope)
        starts = [0, *range(offset or per_strip, len(ys), per_strip)]
        for s, i in enumerate(starts, 1):
            j = min(len(ys), starts[s] if s < len(starts) else len(ys))
            part = [y + top for y in ys[i:j]]
            pad = round(p * 0.95)
            box = (
                x0,
                max(0, part[0] - pad),
                x1,
                min(page.shape[0], part[-1] + pad),
            )
            im = draw_strip(straight, box, part, number + i, pitch_px / p)
            name = f"{tag}c{c}s{s}.png"
            im.save(out / name)
            strips.append(
                Strip(name, c, number + i, number + j - 1, box, tuple(part), im.size, slope)
            )
        number += len(ys)
    meta = {
        "page": path.name,
        "angle": angle,
        "text": [le, top, ri, bot],
        "lean": [lean, middle],
        "pitches": pitches,
        "tokens": sum(s.tokens for s in strips),
        "strips": [asdict(s) for s in strips],
    }
    (out / f"{tag}strips.json").write_text(json.dumps(meta, indent=1))
    return strips


def dispute_sheet(
    path: Path,
    meta: Path,
    lines: Sequence[int],
    height: int = 60,
    part: tuple[float, float] = (0.0, 1.0),
    across: int = 1,
) -> Image.Image:
    """Disputed lines in one picture: one image to read instead of many.

    ``part`` keeps only a stretch of the column's width, such as the dividends, and
    ``across`` sets several of them side by side."""
    page, _ = prepare(path)
    known = json.loads(meta.read_text())
    page = upright(page, *known["lean"])
    parts = []
    for s in known["strips"]:
        ys = s["lines"]
        p = float(np.median(np.diff(ys))) if len(ys) > 1 else 30.0
        x0, x1 = s["box"][0], s["box"][2]
        straight = shear(page[:, x0:x1], s["slope"])
        left, right = (round(f * (x1 - x0)) for f in part)
        for n in lines:
            if s["first"] <= n <= s["last"]:
                y = ys[n - s["first"]]
                box = (x0 + left, max(0, round(y - p)), x0 + right, min(len(page), round(y + p)))
                parts.append(draw_strip(straight[:, left:right], box, [y], n, height / p))
    if not parts:
        raise KeyError(list(lines))
    rows = -(-len(parts) // across)
    wide, high = max(i.width for i in parts) + 6, max(i.height for i in parts) + 6
    out = Image.new("RGB", (across * wide, rows * high), "red")
    for k, im in enumerate(parts):
        out.paste(im, (k // rows * wide, k % rows * high))
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cut")
    c.add_argument("page", type=Path)
    c.add_argument("out", type=Path)
    c.add_argument("--columns", type=int)
    c.add_argument("--lines", type=int, default=36)
    c.add_argument("--pitch", type=int, default=30)
    c.add_argument("--offset", type=int, default=0)
    c.add_argument("--tag", default="")
    c.add_argument("--region", type=float, nargs=4, metavar=("L", "T", "R", "B"))
    z = sub.add_parser("line")
    z.add_argument("page", type=Path)
    z.add_argument("meta", type=Path)
    z.add_argument("out", type=Path)
    z.add_argument("lines", type=int, nargs="+")
    z.add_argument("--height", type=int, default=60)
    z.add_argument("--part", type=float, nargs=2, default=(0.0, 1.0), metavar=("L", "R"))
    z.add_argument("--across", type=int, default=1)
    a = ap.parse_args(argv)
    if a.cmd == "cut":
        ss = cut(
            a.page,
            a.out,
            a.columns,
            a.lines,
            a.pitch,
            a.offset,
            a.tag,
            tuple(a.region) if a.region else None,
        )
        for s in ss:
            print(s.name, f"lines {s.first}-{s.last}", s.size, s.tokens)
        print("strips", len(ss), "tokens", sum(s.tokens for s in ss))
    else:
        part = (a.part[0], a.part[1])
        dispute_sheet(a.page, a.meta, a.lines, a.height, part, a.across).save(a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
