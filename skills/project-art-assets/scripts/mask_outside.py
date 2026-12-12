"""Make everything outside a frame shape transparent, or verify that it already is.

The frame shape is a circle (default: the largest circle centred in the image) or a mask PNG (white or opaque
= inside). Works on still PNGs and on animated WebP / GIF, frame by frame.

apply:  alpha outside the shape becomes 0; the circle edge is anti-aliased (4x4 supersampled coverage).
verify: every checked frame must have alpha 0 everywhere farther than --tolerance px outside the shape.
        Reports per file the number of visible outside pixels and their bounding box.

Usage:
  python -I mask_outside.py apply IN.webp OUT.webp [--circle CX,CY,R] [--quality 90]
  python -I mask_outside.py apply IN.png OUT.png --mask FRAME_MASK.png
  python -I mask_outside.py verify FILE [FILE ...] [--circle CX,CY,R] [--frames first|all] [--tolerance 1]

Exit 0 when every file verifies (or the apply succeeded), 1 otherwise.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageSequence



def circle_params(spec, size):
    w, h = size
    if not spec:
        return w / 2.0, h / 2.0, min(w, h) / 2.0
    cx, cy, r = (float(v) for v in spec.split(","))
    return cx, cy, r


def circle_coverage(size, cx, cy, r, ss=4):
    """Share of each pixel inside the circle, 0..1, by ss x ss supersampling."""
    w, h = size
    off = (np.arange(ss) + 0.5) / ss
    ys = (np.arange(h)[:, None] + off[None, :]).reshape(-1)
    xs = (np.arange(w)[:, None] + off[None, :]).reshape(-1)
    inside = ((xs[None, :] - cx) ** 2 + (ys[:, None] - cy) ** 2) <= r * r
    return inside.reshape(h, ss, w, ss).mean(axis=(1, 3))


def mask_coverage(path, size):
    m = Image.open(path)
    if m.size != tuple(size):
        raise SystemExit(f"mask size {m.size} != image size {tuple(size)}")
    a = np.asarray(m.convert("RGBA")).astype(np.float32)
    cov = a[..., 3] / 255.0 if (a[..., 3] < 255).any() else a[..., :3].mean(axis=2) / 255.0
    return np.clip(cov, 0.0, 1.0)


def outside_region(size, args):
    """Boolean map of pixels that must be fully transparent (outside the shape by more than --tolerance)."""
    w, h = size
    if args.mask:
        inside = mask_coverage(args.mask, size) > 0
        t = int(round(args.tolerance))
        if t > 0:
            inside = np.asarray(Image.fromarray(inside.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * t + 1))) > 0
        return ~inside
    cx, cy, r = circle_params(args.circle, size)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2)
    return d > r + args.tolerance


def coverage(size, args):
    if args.mask:
        return mask_coverage(args.mask, size)
    return circle_coverage(size, *circle_params(args.circle, size))


def cmd_apply(args):
    src = Image.open(args.input)
    n = getattr(src, "n_frames", 1)
    frames, durs = [], []
    for f in ImageSequence.Iterator(src):
        frames.append(f.convert("RGBA").copy())
        durs.append(f.info.get("duration", 33))
    cov = coverage(frames[0].size, args)
    out = []
    for f in frames:
        a = np.asarray(f).copy()  # copy: asarray of a Pillow image is read-only
        a[..., 3] = np.round(a[..., 3] * cov).astype(np.uint8)
        a[a[..., 3] == 0, :3] = 0
        out.append(Image.fromarray(a, "RGBA"))
    dst = Path(args.output)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if n > 1:
        opts = {"lossless": True} if args.lossless else {"quality": args.quality, "alpha_quality": 100}
        out[0].save(dst, save_all=True, append_images=out[1:], duration=durs, loop=src.info.get("loop", 0), method=4, **opts)
    else:
        out[0].save(dst)
    print(json.dumps({"output": str(dst), "frames": len(out), "size": list(out[0].size)}))
    return 0


def cmd_verify(args):
    ok = True
    for p in args.files:
        im = Image.open(p)
        region = outside_region(im.size, args)
        bad_frames, bad_px, box = 0, 0, None
        for i, f in enumerate(ImageSequence.Iterator(im)):
            if args.frames == "first" and i > 0:
                break
            a = np.asarray(f.convert("RGBA"))[..., 3]
            hit = region & (a > 0)
            if hit.any():
                bad_frames += 1
                bad_px = max(bad_px, int(hit.sum()))
                ys, xs = np.nonzero(hit)
                b = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
                box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
        res = {"file": str(p), "size": list(im.size), "outside_clear": bad_frames == 0}
        if bad_frames:
            res.update({"frames_with_outside_pixels": bad_frames, "max_outside_pixels": bad_px, "outside_box": box})
            ok = False
        print(json.dumps(res))
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("apply", "verify"):
        s = sub.add_parser(name)
        if name == "apply":
            s.add_argument("input")
            s.add_argument("output")
            s.add_argument("--quality", type=int, default=90, help="lossy WebP quality for animations (default 90)")
            s.add_argument("--lossless", action="store_true", help="write animations losslessly")
        else:
            s.add_argument("files", nargs="+")
            s.add_argument("--frames", choices=("first", "all"), default="all", help="frames to check (default all)")
        s.add_argument("--circle", metavar="CX,CY,R", help="circle in px (default: largest centred circle)")
        s.add_argument("--mask", help="mask PNG, same size: opaque or white = inside")
        s.add_argument("--tolerance", type=float, default=1.0, help="px outside the shape still allowed for the anti-aliased edge (default 1)")
    args = ap.parse_args()
    if getattr(args, "mask", None) and args.circle:
        ap.error("use --circle or --mask, not both")
    return cmd_apply(args) if args.cmd == "apply" else cmd_verify(args)


if __name__ == "__main__":
    sys.exit(main())
