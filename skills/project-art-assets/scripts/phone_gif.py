"""Build a GIF that a phone can show inline: chosen units in a grid, each playing idle -> event -> idle.

Each cell plays its idle (repeated to at least --min-idle seconds), then each event followed by the idle
again; cells that finish early keep looping their idle until the longest sequence ends. Transparent art is
composited on --bg (a GIF has no soft transparency). Every --step-th frame is kept (durations merged) to
keep the file small; --trim crops all units to the area their frames use (one scale for all), so the art
fills the cells.

Clips come from a manifest (--manifest with --units and --variant) or from the command line for one unit
(--idle and --event).

Usage:
  python -I phone_gif.py --manifest MANIFEST.json --units a,b --variant color --out OUT.gif [--cols 2]
  python -I phone_gif.py --idle IDLE.webp --event EVENT.webp --out OUT.gif --bg dark --cell 320
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetlib as al  # noqa: E402
import contact_sheet  # noqa: E402


def frames(path, step):
    fr, durs = al.load_frames(path, step=step)
    return fr, durs


def unit_sequence(label, idle_path, event_paths, step, min_idle_ms):
    idle, idur = frames(idle_path, step)
    seq, dur = list(idle), list(idur)
    while sum(dur) < min_idle_ms:
        seq += idle; dur += idur
    for p in event_paths:
        ef, ed = frames(p, step)
        seq += ef + idle; dur += ed + idur
    return {"label": label, "idle": idle, "seq": seq, "durs": dur}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True, help="output GIF")
    ap.add_argument("--manifest", help="asset-set manifest")
    ap.add_argument("--units", help="comma-separated unit ids (with --manifest)")
    ap.add_argument("--variant", help="variant to show (with --manifest; default the first)")
    ap.add_argument("--idle", help="idle clip (without --manifest)")
    ap.add_argument("--event", action="append", default=[], help="event clip, repeatable (without --manifest)")
    ap.add_argument("--cols", type=int, default=2, help="grid columns (default 2)")
    ap.add_argument("--cell", type=int, default=240, help="cell size in px (default 240)")
    ap.add_argument("--bg", default="light", help="light, dark, white, black or #rrggbb (default light)")
    ap.add_argument("--step", type=int, default=2, help="keep every n-th frame (default 2: 30 fps -> 15 fps)")
    ap.add_argument("--min-idle", type=float, default=1.0, help="play the idle at least this many seconds first (default 1)")
    ap.add_argument("--colors", type=int, default=96, help="GIF palette size (default 96)")
    ap.add_argument("--trim", action="store_true", help="crop to the area the frames use (same crop for all units)")
    ap.add_argument("--no-labels", action="store_true", help="leave out the unit labels")
    args = ap.parse_args()

    bg = al.parse_bg(args.bg)
    units = []
    if args.manifest:
        man = al.Manifest(args.manifest)
        variant = args.variant or man.variants[0]
        ids = args.units.split(",") if args.units else [u["id"] for u in man.units]
        for uid in ids:
            e = man.unit(uid).get("variants", {}).get(variant)
            if not e or not e.get("idle"):
                sys.exit(f"{uid}: no idle for variant {variant}")
            evs = [man.file(c["file"]) for _, c in al.clips_of(e)[1:]]
            units.append((uid, man.file(e["idle"]["file"]), evs))
    elif args.idle:
        units.append((Path(args.idle).stem, Path(args.idle), [Path(p) for p in args.event]))
    else:
        ap.error("give --manifest or --idle")
    for _, i, evs in units:
        for p in [i, *evs]:
            if not Path(p).exists():
                sys.exit(f"missing: {p}")

    seqs = [unit_sequence(u, i, evs, args.step, args.min_idle * 1000) for u, i, evs in units]
    if args.trim:
        box = contact_sheet.union_box([f for s in seqs for f in s["seq"]])
        if box:
            cache = {}
            for s in seqs:
                for key in ("seq", "idle"):
                    s[key] = [cache.setdefault(id(f), f.crop(box)) for f in s[key]]
    lab = 0 if args.no_labels else 20
    cols = min(args.cols, len(seqs))
    rows = (len(seqs) + cols - 1) // cols
    total = max(len(s["seq"]) for s in seqs)
    ref = max(seqs, key=lambda s: len(s["seq"]))
    fg = (221, 221, 221) if al.is_dark(bg) else (60, 60, 60)
    font = contact_sheet.font(13)
    out, durs = [], []
    for k in range(total):
        W = al.background((cols * args.cell, rows * (args.cell + lab)), bg).convert("RGB")
        d = ImageDraw.Draw(W)
        for n, s in enumerate(seqs):
            f = s["seq"][k] if k < len(s["seq"]) else s["idle"][(k - len(s["seq"])) % len(s["idle"])]
            x, y = (n % cols) * args.cell, (n // cols) * (args.cell + lab)
            c = al.background((args.cell, args.cell), bg)
            c.alpha_composite(al.fit(f, args.cell, args.cell))
            W.paste(c.convert("RGB"), (x, y))
            if lab:
                d.text((x + 8, y + args.cell + 2), s["label"], fill=fg, font=font)
        out.append(W.quantize(args.colors))
        durs.append(ref["durs"][k])
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out[0].save(args.out, save_all=True, append_images=out[1:], duration=durs, loop=0, optimize=True)
    size = Path(args.out).stat().st_size
    print(f"{args.out} frames {total} seconds {sum(durs) / 1000:.1f} size {size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
