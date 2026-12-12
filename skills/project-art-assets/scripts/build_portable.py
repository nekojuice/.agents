"""Build one self-contained HTML preview of an asset set, for sharing (no external files or links).

Every clip is re-encoded (width --size px, every --fps-step-th frame kept with durations merged so clip
lengths do not change, WebP --quality) and embedded as base64. Units without an idle show their still or
static, embedded as PNG at --size. The page has:
- a variant switch, only when the set has more than one variant;
- a background switch: light, dark, white, checker;
- manual mode (the idle loops, event buttons play an event once and return to the idle) and auto-chain mode
  (each unit plays its idle 1-3 times, then a random event); a fresh blob URL per play restarts the clip;
- a notes section generated from the manifest: spec table, chaining rule, notes.

Usage:
  python -I build_portable.py MANIFEST.json --out PREVIEW.html [--size 300] [--fps-step 2] [--quality 65]
  python -I build_portable.py MANIFEST.json --out PREVIEW.html --title "Set preview" --lossless unit/variant/event

--lossless takes unit/variant/clip ids whose lossy re-encode would break the join with idle frame 0.
"""
import argparse
import base64
import html
import io
import json
import sys
from pathlib import Path

from PIL import Image

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assetlib as al  # noqa: E402

DEFAULT_RULE = ("Each unit has one seamless idle loop and zero or more events. An event starts on idle frame 0 and "
                "its last frame leads into idle frame 0, so clips can be chained in any order. Play the idle on loop; "
                "play an event once, then go back to the idle.")


def scaled(img, size):
    h = max(1, round(img.height * size / img.width))
    return img.resize((size, h), Image.Resampling.LANCZOS)


def reencode(path, size, step, quality, lossless):
    frames, durs = al.load_frames(path, step=step)
    frames = [scaled(f, size) for f in frames]
    buf = io.BytesIO()
    opts = {"lossless": True} if lossless else {"quality": quality, "alpha_quality": 90}
    frames[0].save(buf, "WEBP", save_all=True, append_images=frames[1:], duration=durs, loop=0, method=4,
                   background=(0, 0, 0, 0), **opts)
    return base64.b64encode(buf.getvalue()).decode(), sum(durs)


def still(path, size):
    buf = io.BytesIO()
    scaled(Image.open(path).convert("RGBA"), size).save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def notes_html(man, n_units, n_idle, n_events, args):
    e = html.escape
    rows = [("Set", man.get("set", "")), ("Kind", man.kind), ("Format", man.get("format", ""))]
    if man.get("size"):
        rows.append(("Size", " × ".join(str(v) for v in man["size"]) + " px"))
    if man.get("static_size"):
        rows.append(("Still size", " × ".join(str(v) for v in man["static_size"]) + " px"))
    if man.get("fps"):
        rows.append(("Frame rate", f"{man['fps']} fps"))
    fr = man.get("framing")
    if fr:
        rows.append(("Framing", f"body bottom at y = {fr.get('baseline_y')}, centre x = {fr.get('center_x')}"))
    rows.append(("Variants", ", ".join(man.variants)))
    count = f"{n_units} units"
    if n_idle:
        count += f"; {n_idle} idle loops and {n_events} events"
    rows.append(("Count", count))
    sizes = {tuple(u["size"]) for u in man.units if u.get("size")}
    if sizes:
        rows.append(("Own sizes", "; ".join(f"{u['id']}: {' × '.join(map(str, u['size']))}" for u in man.units if u.get("size"))))
    out = ["<h2>Specification</h2>", "<table><tr><th>Item</th><th>Value</th></tr>"]
    out += [f"<tr><td>{e(k)}</td><td>{e(str(v))}</td></tr>" for k, v in rows]
    out.append("</table>")
    if man.kind == "animation":
        out += ["<h2>Chaining rule</h2>", f"<p>{e(man.get('chaining_rule') or DEFAULT_RULE)}</p>"]
    notes = list(man.get("notes") or [])
    if man.get("description"):
        notes.insert(0, man["description"])
    if notes:
        out += ["<h2>Notes</h2>", "<ul>"] + [f"<li>{e(n)}</li>" for n in notes] + ["</ul>"]
    out.append(f"<p class=\"note\">Preview copy: clips re-encoded at {args.size} px wide, every {args.fps_step} frame(s) kept, "
               f"WebP quality {args.quality}. Delivery files are listed in the set's manifest.</p>")
    return "\n".join(out)


def safe_json(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", help="asset-set manifest.json")
    ap.add_argument("--out", required=True, help="output HTML")
    ap.add_argument("--title", help="page title (default: the set name)")
    ap.add_argument("--size", type=int, default=300, help="width of the embedded clips in px (default 300)")
    ap.add_argument("--fps-step", type=int, default=2, help="keep every n-th frame (default 2)")
    ap.add_argument("--quality", type=int, default=65, help="WebP quality of the embedded clips (default 65)")
    ap.add_argument("--lossless", action="append", default=[], metavar="UNIT/VARIANT/CLIP", help="re-encode this clip losslessly, repeatable")
    ap.add_argument("--template", default=str(Path(__file__).resolve().parent / "portable_template.html"), help="HTML template")
    args = ap.parse_args()

    man = al.Manifest(args.manifest)
    variants = man.variants
    clips, units = {}, []
    n_idle = n_events = 0
    for u in man.units:
        d = {"id": u["id"], "label": u.get("label") or u["id"], "sub": "", "idle_ms": {}, "events": {}}
        if u.get("label"):
            d["sub"] = u["id"]
        if u.get("status"):
            d["sub"] = (d["sub"] + " · " if d["sub"] else "") + u["status"]
        for v in variants:
            e = u.get("variants", {}).get(v)
            if not e:
                continue
            if e.get("idle"):
                key = f"{u['id']}/{v}/idle"
                data, ms = reencode(man.file(e["idle"]["file"]), args.size, args.fps_step, args.quality, key in args.lossless)
                clips[key] = {"type": "image/webp", "data": data}
                d["idle_ms"][v] = ms
                n_idle += 1
                d["events"][v] = []
                for name, spec in (e.get("events") or {}).items():
                    key = f"{u['id']}/{v}/{name}"
                    data, ms = reencode(man.file(spec["file"]), args.size, args.fps_step, args.quality, key in args.lossless)
                    clips[key] = {"type": "image/webp", "data": data}
                    d["events"][v].append({"n": name, "ms": ms})
                    n_events += 1
            else:
                rel = e.get("still") or e.get("static")
                if rel:
                    clips[f"{u['id']}/{v}/still"] = {"type": "image/png", "data": still(man.file(rel), args.size)}
        units.append(d)
        print(u["id"], flush=True)
    animated = n_idle > 0
    title = args.title or f"{man.get('set', 'Asset set')} — preview"
    sub = f"{len(units)} units"
    if len(variants) > 1:
        sub += f" · {len(variants)} variants ({', '.join(variants)})"
    if animated:
        sub += " · each with an idle loop and one-shot events"
    sub += f" · preview copy at {args.size} px"
    vgroup = ""
    if len(variants) > 1:
        on = ' class="on"'
        vgroup = '<div class="group"><b>Variant</b>' + "".join(
            f'<button data-v="{html.escape(v)}"{on if i == 0 else ""}>{html.escape(v)}</button>'
            for i, v in enumerate(variants)) + "</div>"
    page = Path(args.template).read_text(encoding="utf-8")
    page = (page.replace("__TITLE__", html.escape(title)).replace("__SUBTITLE__", html.escape(sub))
            .replace("__VARIANT_GROUP__", vgroup)
            .replace("__NOTES__", notes_html(man, len(units), n_idle, n_events, args))
            .replace("__DATA__", safe_json({"variants": variants, "animated": animated, "units": units}))
            .replace("__CLIPS__", safe_json(clips)))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(page, encoding="utf-8")
    size = Path(args.out).stat().st_size
    print(json.dumps({"out": args.out, "clips": n_idle + n_events, "stills": len(clips) - n_idle - n_events,
                      "mb": round(size / 1e6, 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
