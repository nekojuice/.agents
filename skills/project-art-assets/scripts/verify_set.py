"""Verify an asset set against its manifest (templates/manifest.schema.json).

Checks, per unit and variant:
- the manifest names every set variant for every unit, and no others;
- every listed file exists and opens; animation sets have an idle; still sets have a still or static;
- clips have the set size (or the unit's own size); statics and stills have static_size when the manifest
  gives one, else the same size;
- statics and stills have an alpha channel (turn off with --no-alpha);
- with "framing" in the manifest: the body's lowest point and bottom-band centre of each static / still sit
  within --framing-tol px of baseline_y / center_x;
- frame counts and lengths match the manifest when it lists them;
- each idle and its events pass check_chain.py (seam, start, end, edge) with the given thresholds.

Usage:
  python -I verify_set.py MANIFEST.json [--report REPORT.md] [--evidence-dir DIR]
  python -I verify_set.py MANIFEST.json --units a,b --seam 0.05 --edge 6 --join either

Prints a markdown report ending in "Result: PASS" or "Result: FAIL" with one reason per line.
Exit 0 on PASS, 1 on FAIL.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetlib as al  # noqa: E402
import check_chain  # noqa: E402


def check_image(path, size, need_alpha, framing, tol, tag, errs):
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:  # noqa: BLE001
        errs.append(f"{tag}: cannot open {path.name}: {e}")
        return
    if size and tuple(im.size) != tuple(size):
        errs.append(f"{tag}: {path.name} size {list(im.size)} != {list(size)}")
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    if need_alpha and not has_alpha:
        errs.append(f"{tag}: {path.name} has no alpha channel (mode {im.mode})")
    if framing and has_alpha:
        a = np.asarray(im.convert("RGBA"))[..., 3]
        try:
            yb, cx, _ = al.measure(a)
        except ValueError:
            errs.append(f"{tag}: {path.name} is empty")
            return
        if abs(yb - framing["baseline_y"]) > tol or abs(cx - framing["center_x"]) > tol:
            errs.append(f"{tag}: {path.name} anchor bottom {yb} centre {cx:.1f}, expected "
                        f"{framing['baseline_y']} / {framing['center_x']} +/- {tol}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", help="asset-set manifest.json")
    ap.add_argument("--units", help="comma-separated unit ids to check (default: all)")
    ap.add_argument("--report", help="also write the markdown report here")
    ap.add_argument("--evidence-dir", help="write <unit>/<variant>/render-evidence.json here for every animation")
    ap.add_argument("--seam", type=float, default=0.05, help="check_chain seam threshold (default 0.05)")
    ap.add_argument("--codec-noise", type=int, default=32, help="check_chain lossy-drift peak tolerance (default 32, 0 = strict)")
    ap.add_argument("--edge", type=int, default=6, help="check_chain edge band in px (default 6, 0 = off)")
    ap.add_argument("--join", choices=check_chain.JOINS, default="either", help="how events end (default either)")
    ap.add_argument("--framing-tol", type=float, default=2.0, help="framing tolerance in px (default 2)")
    ap.add_argument("--no-alpha", action="store_true", help="do not require an alpha channel on statics / stills")
    args = ap.parse_args()

    man = al.Manifest(args.manifest)
    errs, lines = [], []
    for k in ("set", "kind", "variants", "units"):
        if k not in man.data:
            errs.append(f"manifest: no '{k}'")
    variants = man.variants
    fps = man.fps()
    framing = man.get("framing")
    units = man.units
    ids = [u.get("id") for u in units]
    if len(set(ids)) != len(ids):
        errs.append("manifest: duplicate unit ids")
    if args.units:
        want = args.units.split(",")
        missing = [w for w in want if w not in ids]
        errs += [f"unit {w}: not in manifest" for w in missing]
        units = [u for u in units if u["id"] in want]
    n_clips = n_files = 0
    for u in units:
        uid = u["id"]
        size = man.size_of(u)
        still_size = u.get("static_size") or man.get("static_size") or size
        uv = u.get("variants", {})
        for v in variants:
            if v not in uv:
                errs.append(f"{uid}: no '{v}' variant")
        for v in uv:
            if v not in variants:
                errs.append(f"{uid}: variant '{v}' is not in the set variants {variants}")
        for v, e in uv.items():
            tag = f"{uid}/{v}"
            for f in ("static", "still"):
                if e.get(f):
                    p = man.file(e[f])
                    n_files += 1
                    if not p.exists():
                        errs.append(f"{tag}: missing {f} {e[f]}")
                    else:
                        check_image(p, still_size, not args.no_alpha, framing, args.framing_tol, tag, errs)
            if man.kind == "still":
                if not (e.get("still") or e.get("static")):
                    errs.append(f"{tag}: no still or static listed")
                continue
            if not e.get("idle"):
                errs.append(f"{tag}: no idle listed")
                continue
            clips = al.clips_of(e)
            paths = {name: man.file(spec["file"]) for name, spec in clips}
            gone = [f"{tag}/{n}: missing {p}" for n, p in paths.items() if not p.exists()]
            if gone:
                errs += gone
                continue
            n_clips += len(clips)
            n_files += len(clips)
            ev = check_chain.check(paths["idle"], {n: p for n, p in paths.items() if n != "idle"}, fps,
                                   args.seam, args.edge, 0, args.join, args.codec_noise)
            errs += [f"{tag}: {x}" for x in ev["failures"]]
            if size and list(ev["size"]) != list(size):
                errs.append(f"{tag}: clip size {ev['size']} != {list(size)}")
            for name, spec in clips:
                got = ev if name == "idle" else ev["events"].get(name, {})
                frames = got.get("idle_frames" if name == "idle" else "frames")
                if spec.get("frames") is not None and frames is not None and frames != spec["frames"]:
                    errs.append(f"{tag}/{name}: {frames} frames, manifest says {spec['frames']}")
                secs = got.get("idle_s" if name == "idle" else "seconds")
                if spec.get("seconds") is not None and secs is not None and fps and abs(secs - spec["seconds"]) > 1.0 / fps + 1e-6:
                    errs.append(f"{tag}/{name}: {secs} s, manifest says {spec['seconds']} s")
            if args.evidence_dir:
                d = Path(args.evidence_dir) / uid / v
                d.mkdir(parents=True, exist_ok=True)
                (d / "render-evidence.json").write_text(json.dumps(ev, indent=2) + "\n")
            evs = ", ".join(f"{k} end {x.get('last_to_idle_first_diff')}" for k, x in ev["events"].items()) or "no events"
            lines.append(f"- {tag}: idle wrap {ev['idle_loop_wrap_diff']}, {evs} — {'pass' if ev['pass'] else 'FAIL'}")
        if man.kind == "still":
            lines.append(f"- {uid}: checked")
    report = [f"# verify_set: {man.get('set', '?')}", "",
              f"Manifest: `{man.path}`", f"Units: {len(units)}, variants: {', '.join(variants)}, files: {n_files}, clips: {n_clips}",
              "", *lines, "", "## Result: " + ("PASS" if not errs else "FAIL"), *[f"- {x}" for x in errs]]
    text = "\n".join(report) + "\n"
    print(text)
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text)
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
