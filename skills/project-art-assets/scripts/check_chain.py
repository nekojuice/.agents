"""Check that an idle loop and its events chain seamlessly, from the decoded files alone.

Chaining model: the idle plays on loop; an event plays once and hands back to the idle. So
- the idle's wrap (last frame -> frame 0) must be no bigger a change than its ordinary frame steps,
- every event must start on idle frame 0,
- every event's last frame must lead into idle frame 0: it either equals the idle's last frame (lead-in, the
  next frame shown is idle frame 0) or equals idle frame 0 itself (closing frame); --join picks the model,
- no frame may touch the canvas edge (a clipped figure), and
- the largest step between neighbouring frames shows whether motion is smooth (reported, not judged).

Works on any animated WebP or GIF (no access to the renderer is needed). Frames merged by the encoder are
expanded back to the constant frame interval (--fps, else the shortest frame duration in the file).

Differences are the mean absolute difference of premultiplied RGBA on a 0-255 scale, so colour hidden
under full transparency does not count. A decoded file cannot show the renderer's "frame after the last",
so the idle wrap is judged as the excess of the wrap step over the largest ordinary step
(idle_loop_wrap_diff; 0 means the wrap is as smooth as the loop itself). Lossy encoding also drifts the
same pose by a few levels between clips; an event join therefore passes when its mean difference is under
--seam OR no pixel differs by more than --codec-noise levels (a real pose or position mismatch moves edges,
which differ by far more). Use --codec-noise 0 for the strict mean-only rule on lossless files.

Usage:
  python -I check_chain.py --idle IDLE.webp --event NAME=EVENT.webp [--event ...] --out render-evidence.json
  python -I check_chain.py --idle IDLE.webp --out render-evidence.json --seam 0.05 --edge 6 --join either

Exit 0 when every judged measure passes, 1 otherwise.
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import assetlib as al  # noqa: E402

JOINS = ("either", "lead-in", "closing")


def scan(path, fps=None, edge=6, edge_alpha=0):
    """Stream one clip: first, second-to-last and last premultiplied frames, frame count, max step, edge state."""
    first = prev = None
    n, step_max, clear = 0, 0.0, True
    for a in al.iter_frames(path, fps):
        if clear and not al.edge_clear(a, edge, edge_alpha):
            clear = False
        p = al.premultiply(a)
        if first is None:
            first = p
        else:
            step_max = max(step_max, al.diff(prev, p))
        prev = p
        n += 1
    durs, size, loop = al.frame_durations(path)
    ms = n * 1000.0 / fps if fps else sum(durs)
    return {"first": first, "last": prev, "frames": n, "step_max": step_max, "edge_clear": clear,
            "size": list(size), "loop": loop, "ms": ms}


def max_abs(a, b):
    return int(np.abs(a - b).max()) if a.shape == b.shape else 255


def same(mean_d, peak, seam, codec_noise):
    """A join is seamless when the mean difference is under `seam`, or when no pixel differs by more than
    `codec_noise` levels (lossy-encoding drift spread over the frame, not a pose or position change)."""
    return mean_d < seam or (codec_noise > 0 and peak <= codec_noise)


def check(idle_path, events, fps=None, seam=0.05, edge=6, edge_alpha=0, join="either", codec_noise=32):
    """Evidence dict for one idle and its events ({name: path}). Key names follow the render evidence."""
    idle = scan(idle_path, fps, edge, edge_alpha)
    wrap = al.diff(idle["last"], idle["first"])
    wrap_excess = max(0.0, wrap - idle["step_max"])
    ev = {
        "idle_file": str(idle_path), "fps": fps, "size": idle["size"],
        "idle_frames": idle["frames"], "idle_s": round(idle["ms"] / 1000, 3),
        "idle_loop_wrap_diff": round(wrap_excess, 4),
        "idle_wrap_step_diff": round(wrap, 4),
        "idle_step_max_diff": round(max(idle["step_max"], wrap), 3),
        "idle_edge_clear": idle["edge_clear"],
        "thresholds": {"seam": seam, "codec_noise": codec_noise, "edge_px": edge, "edge_alpha": edge_alpha, "join": join},
        "events": {}, "failures": [],
    }
    if wrap_excess >= seam:
        ev["failures"].append(f"idle: wrap step exceeds the largest ordinary step by {wrap_excess:.4f}")
    if not idle["edge_clear"]:
        ev["failures"].append(f"idle: visible pixels within {edge} px of the edge")
    for name, path in events.items():
        e = scan(path, fps, edge, edge_alpha)
        if e["size"] != idle["size"]:
            ev["failures"].append(f"{name}: size {e['size']} differs from the idle {idle['size']}")
            ev["events"][name] = {"file": str(path), "size": e["size"]}
            continue
        first_d, first_p = al.diff(e["first"], idle["first"]), max_abs(e["first"], idle["first"])
        to_last, last_p = al.diff(e["last"], idle["last"]), max_abs(e["last"], idle["last"])
        to_first, close_p = al.diff(e["last"], idle["first"]), max_abs(e["last"], idle["first"])
        if join == "lead-in" or (join == "either" and to_last <= to_first):
            end, end_p, model = to_last, last_p, "lead-in"
        else:
            end, end_p, model = to_first, close_p, "closing"
        first_ok, end_ok = same(first_d, first_p, seam, codec_noise), same(end, end_p, seam, codec_noise)
        rec = {
            "file": str(path), "seconds": round(e["ms"] / 1000, 3), "frames": e["frames"],
            "first_to_idle_first_diff": round(first_d, 4),
            "first_max_abs": first_p,
            "first_equals_idle_first": first_ok,
            "last_to_idle_first_diff": round(end, 4),
            "last_max_abs": end_p,
            "last_leads_into_idle_first": end_ok,
            "join_model": model,
            "last_vs_idle_last_diff": round(to_last, 4),
            "last_vs_idle_first_diff": round(to_first, 4),
            "step_max_diff": round(e["step_max"], 3),
            "edge_clear": e["edge_clear"],
        }
        ev["events"][name] = rec
        if not first_ok:
            ev["failures"].append(f"{name}: first frame differs from idle frame 0 (mean {first_d:.4f}, peak {first_p})")
        if not end_ok:
            ev["failures"].append(f"{name}: last frame does not lead into idle frame 0 ({model}: mean {end:.4f}, peak {end_p})")
        if not e["edge_clear"]:
            ev["failures"].append(f"{name}: visible pixels within {edge} px of the edge")
    ev["pass"] = not ev["failures"]
    return ev


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--idle", required=True, help="idle loop (animated WebP or GIF)")
    ap.add_argument("--event", action="append", default=[], metavar="NAME=FILE", help="event clip, repeatable")
    ap.add_argument("--out", help="write the evidence JSON here (default: print only)")
    ap.add_argument("--fps", type=float, help="frame rate used to expand merged frames (default: shortest frame)")
    ap.add_argument("--seam", type=float, default=0.05, help="max difference for a seamless join (default 0.05)")
    ap.add_argument("--codec-noise", type=int, default=32,
                    help="a join also passes when no pixel differs by more than this many levels (lossy drift; 0 = strict mean only, default 32)")
    ap.add_argument("--edge", type=int, default=6, help="edge band in px that must stay transparent (default 6, 0 = off)")
    ap.add_argument("--edge-alpha", type=int, default=0, help="alpha above this counts as visible in the edge band (default 0)")
    ap.add_argument("--join", choices=JOINS, default="either",
                    help="how an event ends: lead-in (= idle last frame), closing (= idle frame 0), either (default)")
    args = ap.parse_args()

    events = {}
    for item in args.event:
        if "=" not in item:
            ap.error(f"--event needs NAME=FILE: {item}")
        k, v = item.split("=", 1)
        events[k] = v
    for p in [args.idle, *events.values()]:
        if not Path(p).exists():
            sys.exit(f"missing file: {p}")
    ev = check(args.idle, events, args.fps, args.seam, args.edge, args.edge_alpha, args.join, args.codec_noise)
    text = json.dumps(ev, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n")
    print(text)
    print("PASS" if ev["pass"] else "FAIL", file=sys.stderr)
    return 0 if ev["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
