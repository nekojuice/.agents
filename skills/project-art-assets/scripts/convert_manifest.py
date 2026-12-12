"""Convert an older asset-set manifest into the shape of templates/manifest.schema.json.

Two older shapes are recognised:
- variant map: {"<units key>": {"<unit id>": {"<variant>": {"static", "idle": {file, frames, seconds},
  "events": {name: {...}}}}}, "variants": [...], "format": {...}}
- file list:   {"<units key>": [{"id", "label", "status", "files": {"static", "idle", "event" | "events"},
  "size"?}], "size", "fps", "format"}

The units key is found automatically (the first top-level value that is a list of objects with "id", or a
map of maps). Paths stay as they were; the output gets a "root" that points back to the old manifest's
folder, so the converted file can live anywhere (keep it out of the asset folder until it is adopted).

Usage:
  python -I convert_manifest.py OLD/manifest.json --out NEW.json [--set NAME] [--kind animation]
  python -I convert_manifest.py OLD/manifest.json --out NEW.json --event-name event --variant default
  python -I convert_manifest.py OLD/manifest.json --out NEW.json --framing 474,256
"""
import argparse
import json
import os
import sys
from pathlib import Path


def find_units(data):
    for k, v in data.items():
        if isinstance(v, list) and v and all(isinstance(x, dict) and "id" in x for x in v):
            return k, "list"
    for k, v in data.items():
        if isinstance(v, dict) and v and all(isinstance(x, dict) for x in v.values()) \
                and all(any(isinstance(y, dict) and ("idle" in y or "static" in y) for y in x.values()) for x in v.values()):
            return k, "map"
    raise SystemExit("no units found: expected a list of {id, files} or a map of {unit: {variant: {...}}}")


def clip(v):
    return {"file": v} if isinstance(v, str) else {k: v[k] for k in ("file", "frames", "seconds") if k in v}


def convert(data, set_name, kind, event_name, variant):
    key, shape = find_units(data)
    fmt = data.get("format")
    out = {"set": set_name or data.get("set") or key, "kind": kind,
           "format": fmt.get("type") if isinstance(fmt, dict) else (fmt or ""),
           "size": data.get("size") or (fmt.get("size") if isinstance(fmt, dict) else None)}
    fps = data.get("fps") or (fmt.get("fps") if isinstance(fmt, dict) else None)
    if fps:
        out["fps"] = fps
    rule = data.get("model") or data.get("animation_model") or data.get("chaining_rule")
    if rule:
        out["chaining_rule"] = rule
    if isinstance(fmt, dict) and fmt.get("canvas_note"):
        out["notes"] = [fmt["canvas_note"]]
    units = []
    if shape == "map":
        out["variants"] = list(data.get("variants") or [])
        for uid, vs in data[key].items():
            u = {"id": uid, "variants": {}}
            for vname, e in vs.items():
                if vname not in out["variants"]:
                    out["variants"].append(vname)
                ent = {}
                for f in ("static", "still"):
                    if e.get(f):
                        ent[f] = e[f]
                if e.get("idle"):
                    ent["idle"] = clip(e["idle"])
                if e.get("events"):
                    ent["events"] = {k: clip(c) for k, c in e["events"].items()}
                u["variants"][vname] = ent
            units.append(u)
    else:
        out["variants"] = [variant]
        for s in data[key]:
            files = s.get("files", {})
            ent = {}
            for f in ("static", "still"):
                if files.get(f):
                    ent[f] = files[f]
            if files.get("idle"):
                ent["idle"] = clip(files["idle"])
            evs = {}
            if files.get("event"):
                evs[event_name] = clip(files["event"])
            for k, c in (files.get("events") or {}).items():
                evs[k] = clip(c)
            if evs:
                ent["events"] = evs
            u = {"id": s["id"]}
            for f in ("label", "status", "size"):
                if s.get(f):
                    u[f] = s[f]
            u["variants"] = {variant: ent}
            units.append(u)
    out["units"] = units
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", help="older manifest.json")
    ap.add_argument("--out", required=True, help="converted manifest path")
    ap.add_argument("--set", help="set name (default: the old 'set' value or the units key)")
    ap.add_argument("--kind", choices=("still", "animation"), default="animation", help="set kind (default animation)")
    ap.add_argument("--event-name", default="event", help="name given to a single unnamed event (default 'event')")
    ap.add_argument("--variant", default="default", help="variant name for single-version sets (default 'default')")
    ap.add_argument("--static-size", metavar="W,H", help="add static_size when statics differ from the clip size")
    ap.add_argument("--framing", metavar="BASELINE_Y,CENTER_X", help="add framing (body baseline and centre) to the output")
    args = ap.parse_args()

    src = Path(args.manifest).resolve()
    data = json.loads(src.read_text(encoding="utf-8"))
    out = convert(data, args.set, args.kind, args.event_name, args.variant)
    dst = Path(args.out).resolve()
    if dst.parent == src.parent:
        sys.exit("refusing to write next to the source manifest; choose another folder")
    common = os.path.commonpath([src.parent, dst.parent])
    root = str(src.parent) if common == os.path.sep else os.path.relpath(src.parent, dst.parent)
    out = {"root": root, **out}
    if args.static_size:
        out["static_size"] = [int(v) for v in args.static_size.split(",")]
    if args.framing:
        y, x = (float(v) for v in args.framing.split(","))
        out["framing"] = {"baseline_y": round(y), "center_x": round(x)}
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n = sum(len(u["variants"]) for u in out["units"])
    print(json.dumps({"units": len(out["units"]), "unit_variants": n, "variants": out["variants"], "out": str(dst)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
