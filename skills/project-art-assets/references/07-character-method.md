# 07 — Character animation method

Use this chapter when the unit is a **character assembled from separately drawn parts** — body, appendages (ears, tails, leaves, antennae), paws, arms, faces, blink faces, symbols — and each unit needs an idle loop plus one-shot events, often in both a line version and a colour version with identical motion. The host animates only by moving, turning, scaling, fading and swapping parts; nothing is redrawn per frame, which is what keeps the versions identical.

When the unit is a single merged illustration (no parts library, elements baked into one picture), use [06](06-scene-method.md) instead.

The rules every animation obeys are in [05](05-animation-design.md). Reusable techniques that run on this rig: [07a](07a-character-techniques.md). The techniques built in a project, with the values it settled on, are in that project's `.art/techniques/character.md` ([12](12-project-knowledge-base.md)).

Conventions: angles in degrees, positive = counter-clockwise on screen; times in seconds from the start of the clip; `q` is a fraction. The parts canvas, the contact point and the output size come from `.art/PROJECT.md`.

## 1. Rig structure

Every part sits in its final position on the shared parts canvas, so stacking needs no offsets. One rig per unit and version; one parameter dict per frame.

**Draw order and the matrix each layer uses** (`F` = figure matrix, `A` = arm matrix):

```
body                         F
appendage_left, _right       F · Rot(clamp(side_angle, ±limit), appendage_pivot)
appendage_root_patch         F
front[face]                  F
flex_arm                     A = F · Rot(arm, shoulder_pivot)
arm_root_patch               F
symbols[name][i]             (A if the symbol belongs to the arm else F) · local(d_i)
extra_sprites                (A or F) · local(d)
```

- **Paired appendages** drawn as one part are split at the centre line into a left and a right sprite, each turning around its own pivot from the parts manifest (the middle of the part's root). The rotation limit is measured ([04](04-layers-and-parts.md)).
- **Front group** is pre-composited once per face into one rigid layer: colour accents → paws → static arms (arms that lie inside the body and never rotate) → face fill → face ink. A blink is then a swap of one whole front layer.
- **Symbols** are split into connected components (alpha above a low floor, small specks dropped, sorted left to right), so each mark animates on its own. Symbols drawn on a flexing arm ride the arm matrix.
- **Extra sprites** reuse an existing symbol sprite with an offset — a second mark, a falling drop — so events add marks without new drawing.

**Figure transform**, applied to points right to left:

```
F(p) = T(dx, dy)
     · Rot(lean, contact)
     · T(-R · rad(roll), 0) · Rot(roll, roll_centre)
     · Scale((1 - k·q)·grow, (1 + q)·grow, contact)
```

1. **Squash and stretch about the contact point:** `sy = 1 + q`, `sx = 1 − k·q`, times a uniform `grow`. A counter factor `k` below exact area preservation (start at 0.6) widens the body on a squash without looking flattened.
2. **Roll** around the centre of the bottom curve (measured: centre and radius `R`), plus a horizontal shift of `−R·θ`, so the contact point rolls instead of sliding. Only for a round bottom; for another bottom shape, measure the contact curve's radius first, or use lean instead.
3. **Lean** about the contact point: the body tips over its base instead of rolling.
4. **Translation** last, so hops and shakes do not disturb the pivots above.

**Local sprite parameters** `d = {dx, dy, r, s, a}`: scale `s` and rotate `r` about the sprite centre, then offset by `(dx, dy)`, drawn at alpha `a`.

**Rendering:** pre-scale the sprites once to a work size above the output (for example 2× the output; high-quality filter, premultiplied alpha), draw them with a bicubic affine transform per frame, and box-downsample the frame to the output size. The extra resolution keeps thin ink stable under small rotations.

**Frame parameters** — every idle and event function returns one dict:

```
p = {roll, lean, q, grow, dx, dy, side_l, side_r, arm, face,
     sym:   {name: [d_0, d_1, ...]},
     extra: [(sprite, d, "body" | "arm"), ...]}
```

Absent keys mean rest (0, or 1 for `grow` and `s`). An event function starts from `idle(t)` and adds to it (§5).

## 2. Colour version from line parts

When the parts library holds line parts and one base-colour version of the filled parts, each unit's colour version is made from them at render time; the line version uses the line parts unchanged and skips every step below.

- **Recolour per channel against the base fill.** Each unit has a body colour sampled from its finished colour art (median of the body interior). Multiply each pixel by `target / base_fill` per channel, weighted by luminance: `w = clip((lum − L0) / L1, 0, 1)`; `out = px·(1 − w) + px·factor·w` (start at `L0 = 90`, `L1 = 80` on a 0–255 scale). Ink (dark) stays untouched, paper texture survives because it is a multiply, and the anti-aliased edge blends between them.
- **Face fill for holes enclosed by face ink.** Faces drawn as ink only would show the body colour through eye whites, teeth or fingers. Find regions enclosed by face ink (not connected to the canvas border), drop specks and the background, and sample the median colour of the finished colour art inside each (shrunk a little, opaque pixels only). A dark median becomes an off-white near the paper colour; a median within about 25 levels of the body colour is skipped; fill the region grown by 1 px.
- **Colour accents from saturated areas of the finished art.** Blush and coloured paws may exist in no part. Take pixels inside the body silhouette (shrunk) of the finished colour art that differ from the body colour by more than about 55 levels in some channel and have saturation (max − min) above about 60 (start values on a 0–255 scale), excluding the face fill and face ink (each grown a little). Keep the larger components, grow and clip them to the body, feather the edge, and draw them at about 90 % alpha as the bottom of the front group.
- **Symbols:** use a symbol's colour file when one exists, otherwise its line file in both versions.

The finished colour art is only a colour source; geometry always comes from the parts, so motion stays identical across versions. Record the thresholds the project settled on in `.art/PROJECT.md` when used across sets, or in the rig section of the character catalogue when shared by one set ([12](12-project-knowledge-base.md)).

## 3. Helpers

Two small functions carry almost every technique.

```
ss(x)  = x²(3 − 2x)                 for x clamped to [0, 1]
kf(t, [(t0, v0), (t1, v1), ...])    smoothstep between keys, held flat outside
bump(t, t0, t1) = sin²(π (t − t0)/(t1 − t0))   inside (t0, t1), else 0
```

## 4. Joins and seams

- **Rotation limit for attached parts.** A filled part's root overlaps the body outline by a margin that covers the outline only within a small rotation range (measure it on a dark background); clamp the rig there and keep everyday motion well inside it.
- **Root patches.** Rotating a part leaves the inner edge of its root, or a light fringe, visible inside the body. Draw a patch of the body's own interior over the root: body pixels near the pivot, eroded from the outline, soft-edged, drawn after the part.
- **Symbols clear of the head.** Every added mark keeps negative space from the head and face through the full range of the idle and event motion; check the extreme lean, not only frame 0.
- **Dark backgrounds.** Seams and halos hide on light backgrounds. Inspect key frames at the smallest display sizes on light and dark, and zoom to full size before judging any seam.

## 5. Chaining

The model: one seamless idle loop per unit plus independent events; any event may follow any idle cycle and hands back to idle frame 0.

- **Length:** an event lasts a whole number of idle periods (1×, or 2× when the idle is short), so the idle phase at the end equals the phase at the start.
- **Zero at both ends:** every added effect uses an envelope or key list that is zero at the first and last frame (§3).
- **Add, do not replace:** the event function starts from `idle(t)` and adds offsets, or scales the idle by `(1 − envelope)`. Replacing idle values breaks continuity at the edges.
- **Force exact zero before the end:** exponential tails never reach zero by themselves. Multiply them by `1 − ss((t − t_a)/d)` ending well before the clip end.
- **Numeric checks, per clip and version** (written to a render evidence file; [08](08-verification.md)): idle wrap, event first frame equals idle frame 0, event last frame against idle frame 0, largest step between adjacent frames, edge clearance.
- **Contact sheets** for the cold read: fine time steps at small size for small marks, coarser steps at large size for body-pose events ([08](08-verification.md)).
- **Composer:** clips concatenate in any named order ("idle, idle, blink, idle, stomp") into one looping file; the manifest lists each clip's file, frames and seconds.

## 6. Rejected-approach types

These kinds of approach failed on the character path. Each project's own cases go to its `.art/rejected.md`; the scene path's types are in [06](06-scene-method.md#rejected-approach-types).

- **Another event made stronger.** An existing event pushed higher, deeper or faster and presented as a new one reads as the old event. A new event needs its own cause and rhythm, such as a lift and a drop that differ in speed, or a reaction on landing. This is the rule "a new cause, not a bigger idle" ([05](05-animation-design.md)) applied to events.
- **Events readable only past a part's limit.** A motion that cannot be read within a part's measured rotation limit, and shows the root seam past it. Drop the event, or keep the small motion as an accent inside another event; never raise the limit to make it read.
- **Continuous wobble with no stops.** Motion that never rests reads as no intent at all. Change the timing first (a still start, a short burst, a clear stop) before adding amplitude; this is "hold the key pose" ([05](05-animation-design.md)) applied to the whole clip.
