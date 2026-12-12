"""Shared helpers for the project-art-assets scripts (not a command-line tool).

Covers: reading an asset-set manifest (templates/manifest.schema.json), walking its clips, decoding animated
WebP / GIF files into a constant frame rate, frame difference on premultiplied RGBA, background colours,
and measuring the body anchor (baseline and centre) of a transparent figure.

The other scripts add this folder to sys.path themselves, because `python -I` does not.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

# ---------------------------------------------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------------------------------------------


class Manifest:
    """An asset-set manifest with paths resolved against its folder (or its optional `root`)."""

    def __init__(self, path):
        self.path = Path(path).resolve()
        self.data = json.loads(self.path.read_text(encoding="utf-8"))
        root = self.data.get("root")
        self.root = (self.path.parent / root).resolve() if root else self.path.parent

    def __getitem__(self, key):
        return self.data[key]

    def get(self, key, default=None):
        return self.data.get(key, default)

    @property
    def kind(self):
        return self.data.get("kind", "animation")

    @property
    def variants(self):
        return list(self.data.get("variants") or ["default"])

    @property
    def units(self):
        return list(self.data.get("units", []))

    def unit(self, uid):
        for u in self.units:
            if u["id"] == uid:
                return u
        raise KeyError(f"unit not in manifest: {uid}")

    def file(self, rel):
        return self.root / rel

    def size_of(self, unit):
        return tuple(unit.get("size") or self.data.get("size") or ()) or None

    def fps(self):
        return self.data.get("fps")


def clips_of(entry):
    """Ordered (clip name, spec) pairs of one unit variant: the idle first, then each event."""
    out = []
    if entry.get("idle"):
        out.append(("idle", entry["idle"]))
    for name, spec in (entry.get("events") or {}).items():
        out.append((name, spec))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Animation decoding
# ---------------------------------------------------------------------------------------------------------------


def frame_durations(path):
    """Per-frame durations in ms, plus the file's size and loop count."""
    im = Image.open(path)
    durs = [f.info.get("duration", 0) or 0 for f in ImageSequence.Iterator(im)]
    return durs, im.size, im.info.get("loop")


def iter_frames(path, fps=None):
    """Yield RGBA uint8 arrays at a constant frame interval.

    Encoders merge identical neighbouring frames into one longer frame; each decoded frame is repeated
    round(duration / interval) times so frame counts and first / last frames match the source timeline.
    The interval is 1000 / fps when fps is given, else the shortest frame duration in the file.
    """
    durs, _, _ = frame_durations(path)
    if fps:
        base = 1000.0 / fps
    else:
        pos = [d for d in durs if d > 0]
        base = float(min(pos)) if pos else 1000.0 / 30
    im = Image.open(path)
    for i, f in enumerate(ImageSequence.Iterator(im)):
        a = np.asarray(f.convert("RGBA")).copy()
        k = max(1, round((durs[i] or base) / base))
        for _ in range(k):
            yield a


def load_frames(path, fps=None, step=1):
    """List of RGBA images with durations (ms), every `step`-th frame kept, durations merged so length is unchanged."""
    im = Image.open(path)
    frames, durs = [], []
    for i, f in enumerate(ImageSequence.Iterator(im)):
        d = f.info.get("duration", 0) or (round(1000 / fps) if fps else 33)
        if i % step and durs:
            durs[-1] += d
            continue
        frames.append(f.convert("RGBA").copy())
        durs.append(d)
    return frames, durs


def premultiply(a):
    """RGBA uint8 -> premultiplied RGBA int16, so colour hidden under alpha 0 does not count as a change."""
    a = a.astype(np.int32)
    out = a.copy()
    out[..., :3] = (a[..., :3] * a[..., 3:4] + 127) // 255
    return out.astype(np.int16)


def diff(a, b):
    """Mean absolute difference of two premultiplied RGBA frames (0..255 scale)."""
    if a.shape != b.shape:
        return float("inf")
    return float(np.abs(a - b).mean())


def edge_clear(a, margin, alpha_max=0):
    """True when no pixel within `margin` px of the frame edge has alpha above `alpha_max`."""
    if margin <= 0:
        return True
    al = a[..., 3]
    return not ((al[:margin] > alpha_max).any() or (al[-margin:] > alpha_max).any()
                or (al[:, :margin] > alpha_max).any() or (al[:, -margin:] > alpha_max).any())


# ---------------------------------------------------------------------------------------------------------------
# Backgrounds
# ---------------------------------------------------------------------------------------------------------------

NAMED_BG = {"light": "#f4f3ef", "dark": "#1c1c1e", "white": "#ffffff", "black": "#000000"}


def parse_bg(value):
    """'checker', a named colour (light, dark, white, black) or a hex colour -> ('checker', None) or ('solid', rgb)."""
    v = value.strip().lower()
    if v == "checker":
        return "checker", None
    v = NAMED_BG.get(v, v).lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        raise ValueError(f"not a colour: {value}")
    return "solid", tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def background(size, bg, square=10):
    """An opaque RGBA background image for the parsed `bg`."""
    kind, rgb = bg
    w, h = size
    if kind == "solid":
        return Image.new("RGBA", (w, h), rgb + (255,))
    img = Image.new("RGBA", (w, h), (245, 245, 245, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, h, square):
        for x in range(0, w, square):
            if (x // square + y // square) % 2:
                d.rectangle([x, y, x + square - 1, y + square - 1], fill=(205, 205, 205, 255))
    return img


def is_dark(bg):
    kind, rgb = bg
    return kind == "solid" and sum(rgb) / 3 < 128


def on_bg(img, bg):
    """Composite an RGBA image on the background; returns RGB."""
    base = background(img.size, bg)
    base.alpha_composite(img.convert("RGBA"))
    return base.convert("RGB")


def fit(img, w, h):
    """Resize to fit inside w x h keeping aspect, centred on a transparent w x h canvas."""
    s = min(w / img.width, h / img.height)
    t = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.Resampling.LANCZOS)
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return c


# ---------------------------------------------------------------------------------------------------------------
# Body anchor
# ---------------------------------------------------------------------------------------------------------------


def body_component(alpha, threshold=32):
    """Opaque region connected to the lowest opaque row: the body, without detached marks above it."""
    vis = (alpha > threshold).astype(np.uint8) * 255
    ys, xs = np.nonzero(vis)
    if not len(ys):
        return np.zeros(alpha.shape, bool)
    yb = ys.max()
    row = xs[ys == yb]
    img = Image.fromarray(vis).copy()  # copy: fromarray may share a read-only buffer
    ImageDraw.floodfill(img, (int(row[len(row) // 2]), int(yb)), 77)
    return np.asarray(img) == 77


def measure(alpha, band=0.25):
    """(baseline y, centre x, width) of the body: its lowest point and the middle of its bottom `band` share."""
    body = body_component(alpha)
    ys, xs = np.nonzero(body)
    if not len(ys):
        raise ValueError("no visible body")
    yb, yt = ys.max(), ys.min()
    part = body[int(yb - (yb - yt) * band): yb + 1]
    bx = np.nonzero(part.any(axis=0))[0]
    return int(yb), float((bx.min() + bx.max()) / 2.0), int(bx.max() - bx.min())


if __name__ == "__main__":
    print(__doc__)
