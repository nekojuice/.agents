"""Cut the drawings off a hand-drawn sheet, remove the paper and place each one on a common canvas.

Steps:
1. Detect: ink and colour pixels are marked on a grid downscaled by --factor, dilated --dilate cells so the
   strokes of one drawing join, and labelled as connected blobs. Small blobs that lie mostly inside a
   drawing's box (loose strokes, marks of that figure) are merged back into it by position; small blobs
   beside a drawing (label text, specks) are reported as loose and not cut.
2. Cut: each cell is cropped with --pad px of paper around it (raw crop kept).
3. Clean: the outline is sealed with a max filter of --seal px (per-cell override with --seal-override),
   the paper is flood-filled from the border, the body interior (largest enclosed region) stays opaque,
   other enclosed paper becomes transparent, the outer anti-aliased fringe gets its alpha recovered from
   white, and fragments touching the crop edge (neighbouring cells, label text) are dropped.
4. Place: the body's lowest point goes to --baseline and the middle of its bottom 25 % to --center-x on a
   --canvas sized transparent canvas, at the sheet's native scale (no resampling).

Nothing is drawn or recoloured: pixels inside the outline stay exactly as drawn.

Usage:
  python -I cut_cells.py SHEET.png --out DIR --canvas W[xH] [--baseline Y] [--seal 6]
  python -I cut_cells.py SHEET.png --out DIR --detect-only
  python -I cut_cells.py SHEET.png --out DIR --canvas W[xH] --cells cells-map.json

--cells takes {"<name>": [blob index, ...]} using the indexes printed by --detect-only, for sheets where the
automatic merge needs a manual correction. Outputs: DIR/blobs.json, DIR/cells/<name>.png (raw crops),
DIR/clean/<name>.png (placed, transparent outside), DIR/cells/cells.json (crop boxes, anchors, offsets).
"""
import argparse
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetlib as al  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------
# Detection
# ---------------------------------------------------------------------------------------------------------------


def detect(im, factor=8, dilate=3, ink_lum=200, ink_sat=40):
    """Blobs of ink at 1/factor resolution; boxes are returned in full-resolution pixels."""
    W, H = im.size
    a = np.asarray(im.convert("RGBA")).astype(np.int16)
    rgb, alpha = a[..., :3], a[..., 3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    ink = (alpha > 0) & ((lum < ink_lum) | (sat > ink_sat))
    h, w = H // factor, W // factor
    small = ink[: h * factor, : w * factor].reshape(h, factor, w, factor).any(axis=(1, 3))
    d = small.copy()
    for _ in range(dilate):
        n = d.copy()
        n[1:] |= d[:-1]; n[:-1] |= d[1:]; n[:, 1:] |= d[:, :-1]; n[:, :-1] |= d[:, 1:]
        d = n
    lab = np.zeros((h, w), np.int32)
    blobs, cur = [], 0
    for y, x in zip(*np.nonzero(d)):
        if lab[y, x]:
            continue
        cur += 1
        q = deque([(y, x)]); lab[y, x] = cur
        y0 = y1 = y; x0 = x1 = x; cnt = 0
        while q:
            cy, cx = q.popleft(); cnt += 1
            y0, y1, x0, x1 = min(y0, cy), max(y1, cy), min(x0, cx), max(x1, cx)
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and d[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur; q.append((ny, nx))
        blobs.append({"x": int(x0 * factor), "y": int(y0 * factor), "w": int((x1 - x0 + 1) * factor),
                      "h": int((y1 - y0 + 1) * factor), "area_cells": int(cnt)})
    order = sorted(range(len(blobs)), key=lambda i: (blobs[i]["y"], blobs[i]["x"]))
    return [blobs[i] for i in order]


def overlap_share(small, big):
    """Share of the small box's area that lies inside the big box."""
    ix = min(small["x"] + small["w"], big["x"] + big["w"]) - max(small["x"], big["x"])
    iy = min(small["y"] + small["h"], big["y"] + big["h"]) - max(small["y"], big["y"])
    if ix <= 0 or iy <= 0:
        return 0.0
    return ix * iy / float(small["w"] * small["h"])


def group_blobs(blobs, merge_frac=0.2, merge_overlap=0.25, min_height_frac=0.5):
    """Group blobs into cells. Returns (cells, loose): lists of blob indexes.

    A drawing is a blob whose area is at least merge_frac x the median area of the larger half of all blobs
    and whose height is at least min_height_frac x the median drawing height. Any other blob is merged into
    the drawing whose box covers at least merge_overlap of it (a loose stroke or mark of that drawing);
    blobs that sit beside a drawing without overlapping it (label text, specks) stay loose and are not cut.
    """
    if not blobs:
        return [], []
    areas = sorted(b["area_cells"] for b in blobs)
    ref = float(np.median(areas[len(areas) // 2:]))
    big = [i for i, b in enumerate(blobs) if b["area_cells"] >= merge_frac * ref]
    hmed = float(np.median([blobs[i]["h"] for i in big]))
    big = [i for i in big if blobs[i]["h"] >= min_height_frac * hmed]
    groups = {i: [i] for i in big}
    loose = []
    for i, b in enumerate(blobs):
        if i in groups:
            continue
        j = max(big, key=lambda k: overlap_share(b, blobs[k]))
        if overlap_share(b, blobs[j]) >= merge_overlap:
            groups[j].append(i)
        else:
            loose.append(i)
    return [sorted(g) for g in groups.values()], loose


def union(blobs, idx):
    x0 = min(blobs[i]["x"] for i in idx); y0 = min(blobs[i]["y"] for i in idx)
    x1 = max(blobs[i]["x"] + blobs[i]["w"] for i in idx); y1 = max(blobs[i]["y"] + blobs[i]["h"] for i in idx)
    return x0, y0, x1, y1


def name_cells(blobs, groups):
    """Name cells r<row>c<col>: rows are runs of cells whose vertical spans overlap by at least half."""
    boxes = [(union(blobs, g), g) for g in groups]
    boxes.sort(key=lambda t: (t[0][1] + t[0][3]) / 2)
    rows = []
    for box, g in boxes:
        for row in rows:
            y0, y1 = row["span"]
            ov = min(y1, box[3]) - max(y0, box[1])
            if ov >= 0.5 * min(y1 - y0, box[3] - box[1]):
                row["items"].append((box, g)); row["span"] = (min(y0, box[1]), max(y1, box[3]))
                break
        else:
            rows.append({"span": (box[1], box[3]), "items": [(box, g)]})
    named = {}
    for r, row in enumerate(sorted(rows, key=lambda r: r["span"][0]), 1):
        for c, (box, g) in enumerate(sorted(row["items"], key=lambda t: t[0][0]), 1):
            named[f"r{r}c{c}"] = g
    return named


# ---------------------------------------------------------------------------------------------------------------
# Cleaning
# ---------------------------------------------------------------------------------------------------------------


def body_region(inside):
    """Largest connected part of `inside` (the body), found by flood-filling from probes along the lower half."""
    ys, xs = np.nonzero(inside)
    if not len(ys):
        return inside
    base = Image.fromarray(inside.astype(np.uint8) * 255)
    best, best_n = None, -1
    y0, y1 = ys.min(), ys.max()
    for f in (0.55, 0.65, 0.75, 0.85, 0.95):
        y = int(y0 + (y1 - y0) * f)
        row = xs[ys == y]
        if not len(row):
            continue
        x = int(np.median(row))
        if not inside[y, x]:
            continue
        img = base.copy()
        ImageDraw.floodfill(img, (x, y), 77)
        reg = np.asarray(img) == 77
        n = int(reg.sum())
        if n > best_n:
            best, best_n = reg, n
    return best if best is not None else inside


def drop_border_fragments(alpha):
    """Remove visible pieces that touch the crop edge: neighbouring cells or label text cut by the crop."""
    vis = (alpha > 0).astype(np.uint8) * 255
    img = Image.fromarray(vis).copy()  # copy before the in-place fill: fromarray can share a read-only buffer
    h, w = vis.shape
    border = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    for xy in border:
        if img.getpixel(xy) == 255:
            ImageDraw.floodfill(img, xy, 77)
    gone = np.asarray(img) == 77
    alpha = alpha.copy()
    alpha[gone] = 0
    return alpha


def clean(crop, seal=6, paper_lum=236, paper_sat=22):
    """Make the paper around a drawing transparent. Returns (RGBA image, inside mask)."""
    a = np.asarray(crop.convert("RGB")).astype(np.float32)
    lum = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    paper = (lum >= paper_lum) & (sat <= paper_sat)
    ink = ~paper
    sealed = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * seal + 1))) > 0
    h, w = lum.shape
    allowed = np.zeros((h + 2, w + 2), np.uint8)
    allowed[1:-1, 1:-1] = np.where(sealed, 0, 255)
    allowed[0, :] = allowed[-1, :] = allowed[:, 0] = allowed[:, -1] = 255
    img = Image.fromarray(allowed).copy()  # copy: fromarray may share a read-only buffer
    ImageDraw.floodfill(img, (0, 0), 128)
    outside0 = np.asarray(img)[1:-1, 1:-1] == 128
    # grow the outside back over the sealing band; band pixels get their alpha from the recovery below
    outside = np.asarray(Image.fromarray((outside0 * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * seal + 3))) > 0
    inside = ~outside
    # only the body's enclosed area stays opaque; other enclosed paper becomes transparent, colour fills stay
    body = body_region(inside)
    extra_paper = inside & ~body & paper
    inside = inside & ~extra_paper
    outside = outside | extra_paper
    # alpha recovery outside the body: observed = alpha * ink + (1 - alpha) * white
    ink_lum = np.percentile(lum[ink], 5) if ink.any() else 40.0
    alpha = np.clip((255.0 - lum) / max(255.0 - ink_lum, 1.0), 0.0, 1.0)
    rgb = a.copy()
    with np.errstate(divide="ignore", invalid="ignore"):
        unc = (a - (1.0 - alpha[..., None]) * 255.0) / np.where(alpha[..., None] > 0, alpha[..., None], 1.0)
    unc = np.clip(unc, 0, 255)
    rgb[outside] = unc[outside]
    out_alpha = np.where(inside, 255.0, alpha * 255.0)
    out_alpha[outside & paper & ~sealed] = 0.0
    out_alpha = drop_border_fragments(out_alpha)
    res = np.dstack([rgb, out_alpha]).round().astype(np.uint8)
    return Image.fromarray(res, "RGBA"), inside


def place(rgba, canvas, baseline, center_x):
    """Put the body's lowest point on `baseline` and its bottom-band centre on `center_x`."""
    yb, cx, _ = al.measure(np.asarray(rgba)[..., 3])
    out = Image.new("RGBA", canvas, (0, 0, 0, 0))
    ox, oy = round(center_x - cx), baseline - yb
    if ox >= 0 and oy >= 0:
        out.alpha_composite(rgba, (ox, oy))
    else:
        out.paste(rgba, (ox, oy), rgba)
    return out, yb, cx, (ox, oy)


# ---------------------------------------------------------------------------------------------------------------


def parse_size(s):
    p = [int(v) for v in s.replace("x", ",").split(",")]
    return (p[0], p[0]) if len(p) == 1 else (p[0], p[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", help="scanned or exported drawing sheet (PNG)")
    ap.add_argument("--out", required=True, help="output folder")
    ap.add_argument("--detect-only", action="store_true", help="write blobs.json and the proposed cells, cut nothing")
    ap.add_argument("--cells", help="JSON map {name: [blob index, ...]} that replaces the automatic grouping")
    ap.add_argument("--factor", type=int, default=8, help="downscale factor for detection (default 8)")
    ap.add_argument("--dilate", type=int, default=3, help="dilation steps on the downscaled grid (default 3)")
    ap.add_argument("--merge-frac", type=float, default=0.2, help="blobs smaller than this share of a typical drawing are merged (default 0.2)")
    ap.add_argument("--merge-overlap", type=float, default=0.25, help="share of a small blob that must lie inside a drawing's box to join it (default 0.25)")
    ap.add_argument("--min-height-frac", type=float, default=0.5, help="a drawing is at least this share of the typical drawing height (default 0.5)")
    ap.add_argument("--pad", type=int, default=40, help="paper kept around each crop, px (default 40)")
    ap.add_argument("--seal", type=int, default=6, help="radius in px that seals outline gaps before the fill (default 6)")
    ap.add_argument("--seal-override", action="append", default=[], metavar="NAME=PX", help="per-cell seal radius, repeatable")
    ap.add_argument("--paper-lum", type=int, default=236, help="a pixel at least this light ... (default 236)")
    ap.add_argument("--paper-sat", type=int, default=22, help="... and at most this saturated is paper (default 22)")
    ap.add_argument("--canvas", help="output canvas W or WxH, the working canvas in .art/PROJECT.md (required unless --detect-only)")
    ap.add_argument("--baseline", type=int, help="y of the body's lowest point on the canvas (default 92.5 %% of H)")
    ap.add_argument("--center-x", type=float, help="x of the body's bottom-band centre (default W / 2)")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    im = Image.open(args.sheet).convert("RGBA")
    blobs = detect(im, args.factor, args.dilate)
    if args.cells:
        cells = {k: list(v) for k, v in json.loads(Path(args.cells).read_text()).items()}
    else:
        groups, loose = group_blobs(blobs, args.merge_frac, args.merge_overlap, args.min_height_frac)
        cells = name_cells(blobs, groups)
        print("loose blobs (not cut):", loose)
    (out / "blobs.json").write_text(json.dumps({"sheet": list(im.size), "blobs": blobs, "cells": cells}, indent=1))
    for i, b in enumerate(blobs):
        print("blob", i, b)
    for k, g in cells.items():
        print("cell", k, g, union(blobs, g))
    if args.detect_only:
        return 0

    if not args.canvas:
        ap.error("--canvas is required to cut cells (use the working canvas in .art/PROJECT.md)")
    canvas = parse_size(args.canvas)
    baseline = args.baseline if args.baseline is not None else round(canvas[1] * 0.925)
    center_x = args.center_x if args.center_x is not None else canvas[0] / 2
    seal_over = {k: int(v) for k, v in (s.split("=", 1) for s in args.seal_override)}
    (out / "cells").mkdir(exist_ok=True)
    (out / "clean").mkdir(exist_ok=True)
    meta = {"pad": args.pad, "canvas": list(canvas), "baseline": baseline, "center_x": center_x, "scale": 1.0, "cells": {}}
    for name, idx in cells.items():
        x0, y0, x1, y1 = union(blobs, idx)
        box = (max(x0 - args.pad, 0), max(y0 - args.pad, 0), min(x1 + args.pad, im.width), min(y1 + args.pad, im.height))
        crop = im.crop(box)
        crop.save(out / "cells" / f"{name}.png")
        rgba, _ = clean(crop, seal_over.get(name, args.seal), args.paper_lum, args.paper_sat)
        try:
            placed, yb, cx, off = place(rgba, canvas, baseline, center_x)
        except ValueError as e:
            print(f"cell {name}: {e}", file=sys.stderr)
            continue
        placed.save(out / "clean" / f"{name}.png")
        meta["cells"][name] = {"blobs": idx, "crop_box": list(box), "bottom_y_in_crop": yb, "centre_x_in_crop": cx,
                               "offset": list(off), "seal": seal_over.get(name, args.seal)}
        print(name, box, "offset", *off)
    (out / "cells" / "cells.json").write_text(json.dumps(meta, indent=1))
    return 0 if meta["cells"] else 1


if __name__ == "__main__":
    sys.exit(main())
