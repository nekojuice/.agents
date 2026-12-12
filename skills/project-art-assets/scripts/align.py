"""Align a generated image to the input it was made from, so the two can be compared or swapped.

1. Clean: the generated image is flattened on white and its paper removed the same way as cut_cells.py.
2. Align: scaled so the width of the body's bottom 25 % matches the reference, then placed so the body's
   lowest point sits on the baseline and the middle of that bottom band on the centre line. Baseline and
   centre default to the reference's own measurements; set --baseline / --center-x to use fixed values.
3. Refine (optional, --refine): when a generated part changes the figure's outline (tall ears, a raised arm)
   the bottom band can mis-estimate the scale by a few percent. A search over scale (default 0.94-1.06) and
   offset (default +/-16 px) around the anchor picks the placement where the most reference ink is found
   within --tol px of the aligned ink (recall). Use --refine-ref to search against another image, for
   example the bare base body, and --refine-only when the input is already placed on the canvas.

Only background removal and resampling: nothing is drawn.

Usage:
  python -I align.py GENERATED.png REFERENCE.png --out ALIGNED.png [--overlay OVERLAY.png]
  python -I align.py GENERATED.png REFERENCE.png --out ALIGNED.png --refine --refine-ref BASE.png
  python -I align.py ALIGNED.png BASE.png --out REFINED.png --refine-only

Prints one JSON object: scale, bottom_y, centre_x, stroke recall / precision, edge margin and, when refined,
the chosen scale, dx, dy and recall.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetlib as al  # noqa: E402
import cut_cells  # noqa: E402


def ink_mask(img, alpha_min=128, lum_max=120):
    a = np.asarray(img.convert("RGBA")).astype(np.float32)
    return (a[..., 3] > alpha_min) & (a[..., :3].mean(axis=2) < lum_max)


def grow(mask, r):
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0


def clean_generated(img, seal):
    """Flatten on white, then remove the paper. Generated files may carry their own partial alpha."""
    img = img.convert("RGBA")
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    white.alpha_composite(img)
    rgba, _ = cut_cells.clean(white, seal)
    return rgba


def initial_align(gen, ref, baseline, center_x, seal):
    ryb, rcx, rw = al.measure(np.asarray(ref)[..., 3])
    baseline = ryb if baseline is None else baseline
    center_x = rcx if center_x is None else center_x
    g = clean_generated(gen, seal)
    _, _, gw = al.measure(np.asarray(g)[..., 3])
    s = rw / gw
    g2 = g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)
    gyb2, gcx2, _ = al.measure(np.asarray(g2)[..., 3])
    canvas = Image.new("RGBA", ref.size, (0, 0, 0, 0))
    canvas.paste(g2, (round(center_x - gcx2), baseline - gyb2), g2)
    return canvas, s, baseline, center_x


def place(im, s, dx, dy, size, ax, ay):
    """Scale `im` by s around the anchor (ax, ay), shift by (dx, dy), on a transparent canvas of `size`."""
    t = im.resize((round(im.width * s), round(im.height * s)), Image.BICUBIC)
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    c.paste(t, (round(ax - ax * s) + dx, round(ay - ay * s) + dy), t)
    return c


def refine(fig, base, ax, ay, smin, smax, sstep, shift, shift_step, tol):
    """Search scale and offset on a half-size grid for the largest share of base ink found near the figure's ink."""
    hw, hh = fig.width // 2, fig.height // 2
    b = ink_mask(base.resize((hw, hh), Image.NEAREST))
    small = fig.resize((hw, hh), Image.BICUBIC)
    half_shift, half_step = shift // 2, max(1, shift_step // 2)
    best = (-1.0, 1.0, 0, 0)
    for s in np.arange(smin, smax + sstep / 10, sstep):
        for dy in range(-half_shift, half_shift + 1, half_step):
            for dx in range(-half_shift, half_shift + 1, half_step):
                f = ink_mask(place(small, s, dx, dy, (hw, hh), ax / 2, ay / 2))
                k = float((b & grow(f, max(1, tol // 2))).sum() / max(b.sum(), 1))
                if k > best[0]:
                    best = (k, float(s), dx * 2, dy * 2)
    k, s, dx, dy = best
    return place(fig, s, dx, dy, fig.size, ax, ay), {"refine_recall_half_res": round(k, 4), "refine_scale": round(s, 3),
                                                     "refine_dx": dx, "refine_dy": dy}


def compare(ref, img, tol):
    ri, gi = ink_mask(ref), ink_mask(img)
    rd, gd = grow(ri, tol), grow(gi, tol)
    recall = float((ri & gd).sum() / max(ri.sum(), 1))      # reference strokes found in the aligned image
    precision = float((gi & rd).sum() / max(gi.sum(), 1))   # aligned strokes that sit on reference strokes
    return ri, gi, recall, precision


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generated", help="generated image (or an already placed image with --refine-only)")
    ap.add_argument("reference", help="the placed input the image was generated from (defines canvas and framing)")
    ap.add_argument("--out", required=True, help="aligned output PNG")
    ap.add_argument("--overlay", help="optional overlay PNG: red = reference only, blue = aligned only, black = both")
    ap.add_argument("--baseline", type=int, help="target y of the body's lowest point (default: measured on the reference)")
    ap.add_argument("--center-x", type=float, help="target x of the bottom-band centre (default: measured on the reference)")
    ap.add_argument("--seal", type=int, default=6, help="outline seal radius for the background removal (default 6)")
    ap.add_argument("--tol", type=int, default=8, help="stroke match tolerance in px (default 8)")
    ap.add_argument("--refine", action="store_true", help="search scale and offset after the first alignment")
    ap.add_argument("--refine-only", action="store_true", help="input is already placed: only run the refine search")
    ap.add_argument("--refine-ref", help="image whose ink the refine search should recover (default: the reference)")
    ap.add_argument("--scale-range", default="0.94,1.06", help="refine scale range MIN,MAX (default 0.94,1.06)")
    ap.add_argument("--scale-step", type=float, default=0.01, help="refine scale step (default 0.01)")
    ap.add_argument("--shift", type=int, default=16, help="refine offset range in px, +/- (default 16)")
    ap.add_argument("--shift-step", type=int, default=4, help="refine offset step in px (default 4)")
    args = ap.parse_args()

    ref = Image.open(args.reference).convert("RGBA")
    gen = Image.open(args.generated).convert("RGBA")
    result = {}
    if args.refine_only:
        if gen.size != ref.size:
            sys.exit(f"--refine-only needs the same canvas: {gen.size} vs {ref.size}")
        img = gen
        ryb, rcx, _ = al.measure(np.asarray(ref)[..., 3])
        baseline = ryb if args.baseline is None else args.baseline
        center_x = rcx if args.center_x is None else args.center_x
    else:
        img, s, baseline, center_x = initial_align(gen, ref, args.baseline, args.center_x, args.seal)
        result["scale"] = round(s, 4)
    if args.refine or args.refine_only:
        base = Image.open(args.refine_ref).convert("RGBA") if args.refine_ref else ref
        smin, smax = (float(v) for v in args.scale_range.split(","))
        img, info = refine(img, base, center_x, baseline, smin, smax, args.scale_step, args.shift, args.shift_step, args.tol)
        result.update(info)
    img.save(args.out)
    ri, gi, recall, precision = compare(ref, img, args.tol)
    if args.overlay:
        ov = np.full((ref.height, ref.width, 3), 255, np.uint8)
        ov[ri & ~gi] = (220, 40, 40)
        ov[gi & ~ri] = (40, 90, 230)
        ov[ri & gi] = (0, 0, 0)
        Image.fromarray(ov).save(args.overlay)
    alpha = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(alpha > 0)
    if not len(ys):
        print(json.dumps({"error": "aligned image is empty"}))
        return 1
    margin = int(min(xs.min(), ys.min(), img.width - 1 - xs.max(), img.height - 1 - ys.max()))
    yb, cx, _ = al.measure(alpha)
    result.update({"bottom_y": yb, "centre_x": round(cx, 1), "target": [round(center_x, 1), baseline],
                   "stroke_recall": round(recall, 3), "stroke_precision": round(precision, 3), "edge_margin": margin})
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
