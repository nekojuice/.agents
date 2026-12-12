"""Overview sheets for review: a grid of still images, or frame strips of animations.

stills: one tile per image, labelled with the file name (or unit/variant), in --cols columns.
frames: one row per clip, a frame every --step seconds, each cell labelled with its time; the row label
        names the clip. Rows longer than --max-cols wrap onto the next line.

Images come from the command line, or from a manifest with --manifest (stills: each unit's static or still;
frames: each unit's idle and events), filtered with --units and --variant.
Backgrounds: light, dark, white, black, checker or a hex colour (#rrggbb). Review transparent art on both a
dark and a light background, and on checker when you need to see what is transparent.

Usage:
  python -I contact_sheet.py stills OUT.png A.png B.png C.png [--cols 6] [--tile 256] [--bg dark]
  python -I contact_sheet.py stills OUT.png --manifest MANIFEST.json --variant color --bg checker
  python -I contact_sheet.py frames OUT.png IDLE.webp EVENT.webp [--step 0.5] [--cell 160] [--bg light]
  python -I contact_sheet.py frames OUT.png --manifest MANIFEST.json --units a,b --variant line --step 0.25 --trim
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetlib as al  # noqa: E402


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def union_box(images, margin=8):
    """Union of the visible boxes of images that share one size (plus margin), or None."""
    if not images or len({im.size for im in images}) != 1:
        return None
    box = None
    for im in {id(i): i for i in images}.values():
        b = im.getchannel("A").getbbox()
        if b:
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box is None:
        return None
    w, h = images[0].size
    return (max(box[0] - margin, 0), max(box[1] - margin, 0), min(box[2] + margin, w), min(box[3] + margin, h))


def trim_all(images, margin=8):
    """Crop images of one size to the union of their visible boxes, so the art fills the cells at one scale."""
    box = union_box(images, margin)
    return images if box is None else [im.crop(box) for im in images]


def manifest_items(args, mode):
    man = al.Manifest(args.manifest)
    units = man.units
    if args.units:
        want = args.units.split(",")
        units = [man.unit(w) for w in want]
    variants = [args.variant] if args.variant else man.variants
    items = []
    for u in units:
        for v in variants:
            e = u.get("variants", {}).get(v)
            if e is None:
                print(f"warning: {u['id']} has no variant {v}", file=sys.stderr)
                continue
            tag = u["id"] if len(man.variants) == 1 else f"{u['id']}/{v}"
            if mode == "stills":
                rel = e.get("still") or e.get("static")
                if rel:
                    items.append((tag, man.file(rel)))
            else:
                for name, spec in al.clips_of(e):
                    items.append((f"{tag} {name}", man.file(spec["file"])))
    return items, man.fps()


def stills(args, items, bg):
    cols, tile, lab = args.cols, args.tile, 22
    rows = (len(items) + cols - 1) // cols
    sheet = al.background((cols * tile, rows * (tile + lab)), bg).convert("RGB")
    d = ImageDraw.Draw(sheet)
    fg = (221, 221, 221) if al.is_dark(bg) else (34, 34, 34)
    f = font(13)
    imgs = [Image.open(p).convert("RGBA") for _, p in items]
    if args.trim:
        imgs = trim_all(imgs)
    for i, ((label, _), src) in enumerate(zip(items, imgs)):
        im = al.fit(src, tile, tile)
        x, y = (i % cols) * tile, (i // cols) * (tile + lab)
        cell = al.background((tile, tile), bg)
        cell.alpha_composite(im)
        sheet.paste(cell.convert("RGB"), (x, y))
        d.text((x + 6, y + tile + 4), label, fill=fg, font=f)
    return sheet


def frames(args, items, bg, fps):
    cell, lab, head = args.cell, 16, 22
    strips = []
    for label, path in items:
        rate = args.fps or fps
        fr = list(al.iter_frames(path, rate))
        pos = [x for x in al.frame_durations(path)[0] if x > 0]
        interval = 1.0 / rate if rate else (min(pos) if pos else 33) / 1000.0
        idx, t = [], 0.0
        while round(t / interval) < len(fr):
            idx.append(round(t / interval))
            t += args.step
        strips.append((label, [(i * interval, Image.fromarray(fr[i], "RGBA")) for i in idx]))
    if args.trim:
        flat = trim_all([im for _, s in strips for _, im in s])
        it = iter(flat)
        strips = [(label, [(t, next(it)) for t, _ in s]) for label, s in strips]
    cols = min(args.max_cols, max(len(s) for _, s in strips))
    lines = sum((len(s) + cols - 1) // cols for _, s in strips)
    W, H = cols * cell, len(strips) * head + lines * (cell + lab)
    sheet = al.background((W, H), bg).convert("RGB")
    d = ImageDraw.Draw(sheet)
    fg = (221, 221, 221) if al.is_dark(bg) else (34, 34, 34)
    f, fs = font(14), font(11)
    y = 0
    for label, cells in strips:
        d.text((6, y + 4), label, fill=fg, font=f)
        y += head
        for k, (t, im) in enumerate(cells):
            if k and k % cols == 0:
                y += cell + lab
            x = (k % cols) * cell
            c = al.background((cell, cell), bg)
            c.alpha_composite(al.fit(im, cell, cell))
            sheet.paste(c.convert("RGB"), (x, y))
            d.text((x + 4, y + cell + 2), f"{t:.2f}s", fill=fg, font=fs)
        y += cell + lab
    return sheet


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("stills", "frames"))
    ap.add_argument("out", help="output PNG")
    ap.add_argument("files", nargs="*", help="images (stills) or animations (frames)")
    ap.add_argument("--manifest", help="take the files from this manifest")
    ap.add_argument("--units", help="comma-separated unit ids (with --manifest)")
    ap.add_argument("--variant", help="one variant (with --manifest; default all)")
    ap.add_argument("--bg", default="light", help="light, dark, white, black, checker or #rrggbb (default light)")
    ap.add_argument("--cols", type=int, default=6, help="stills: columns (default 6)")
    ap.add_argument("--tile", type=int, default=256, help="stills: tile size in px (default 256)")
    ap.add_argument("--step", type=float, default=0.5, help="frames: seconds between sampled frames (default 0.5)")
    ap.add_argument("--cell", type=int, default=160, help="frames: cell size in px (default 160)")
    ap.add_argument("--max-cols", type=int, default=16, help="frames: wrap rows longer than this (default 16)")
    ap.add_argument("--trim", action="store_true", help="crop every image to the union of the visible areas first")
    ap.add_argument("--fps", type=float, help="frames: frame rate (default: manifest fps, else the file's shortest frame)")
    args = ap.parse_args()

    try:
        bg = al.parse_bg(args.bg)
    except ValueError as e:
        ap.error(str(e))
    fps = None
    if args.manifest:
        items, fps = manifest_items(args, args.mode)
    else:
        items = [(Path(f).stem, Path(f)) for f in args.files]
    if not items:
        ap.error("no images to show")
    missing = [str(p) for _, p in items if not Path(p).exists()]
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    sheet = stills(args, items, bg) if args.mode == "stills" else frames(args, items, bg, fps)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out)
    print(f"{args.out} {sheet.size[0]}x{sheet.size[1]} items {len(items)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
