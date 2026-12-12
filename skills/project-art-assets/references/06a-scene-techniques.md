# 06a — Scene techniques

This file holds scene-path techniques that are reusable across subjects and art styles; it supports the method in [06](06-scene-method.md) and the rules in [05](05-animation-design.md). Every value is a starting value: measure it on the project's own art and adjust. The techniques a project builds, and the values it settles on, go to that project's `.art/techniques/scene.md` ([12](12-project-knowledge-base.md)). Distances are given as a proportion of the illustration's width, and per-frame values assume 30 fps.

**Validated in** counts the projects that built and judged the technique. The skill's manager raises it when a project reports the technique validated ([12](12-project-knowledge-base.md#skill-techniques-and-project-techniques)).

## Quiet idles

### Light sweep

- **Use when** — Solid objects must not deform and a calm idle is wanted: a band of light passes once per loop.
- **How** — Move a soft band along a diagonal coordinate across the picture with smoothstep timing. Inside a mask of the lit surfaces only, lighten toward white or a warm tint. Outside the sweep window the idle is the untouched rest frame, so the loop closes exactly. The band reaches the masked objects one after another.
- **Parameters** — 8 s loop; sweep starts at 1.0 s and lasts 1.4–1.6 s. Band coordinate `0.45x + y` (x, y as fractions of the width), centre moving from about 0.19 to 1.19, half-width about 5 % of the width. Band profile `exp(−(u/0.09)²)`; strength `0.55·sin(πu)^0.5` or `0.55·sin(πu)`.
- **Fails when** — At small display sizes it is close to invisible or reads as a flash. It works as a quiet idle only and never carries an event.
- **Validated in** — 1 project

### Rising plume loop

- **Use when** — Steam or vapour over a hot subject, where the source already shows it or leaves room above the subject.
- **How** — Finite plumes, each born on the subject, rising, widening and fading, at staggered phases. Each plume's opacity is zero at birth and at death, so the loop closes without a fade. For drawn plumes, use the drawn curves as skeletons and deform them locally: a density wave travels up each curve and small puffs ride it at staggered phases. Never translate or fade the whole plume layer at once.
- **Parameters** — Procedural version: 3 plumes, `age = (t/4 + phase) mod 1` (4 s life, phases 0, 0.32, 0.67; 8 s idle); rise about 18 % of the width; width `0.39 % + 1.28 %·age`; opacity `0.22·sin²(π·age)`; drift −1.6 % / +1.9 % / −0.9 % plus `0.78 %·sin(2π·age)·age`; bend `0.88 %·sin(2π(age + phase))`; each plume drawn as 36 tapered dots (`sin(πu)^0.72`), blur `0.22 % + 0.56 %·age`. Spline version: 4 plumes over 8 s; density along the curve `0.72 + 0.23·sin(travelling phase)`; envelope `sin(πu)^1.55`; 7 puffs per plume at opacity `0.052·sin²`; three blur layers at about 1.7 %, 0.7 % and 0.4 % of the width. A liquid surface below can carry ripples as 4 arcs kept inside a ring.
- **Fails when** — White plumes nearly disappear on near-white backgrounds. A plume burst as the event is the idle made bigger; animating the surface pattern under the plumes reads as unnatural. Such a unit stays idle-only.
- **Validated in** — 1 project

### Travelling wave along a line-art plume

- **Use when** — A plume (smoke, vapour) is drawn as a single line in line art and must waver without being redrawn.
- **How** — Separate the ink from the flat ground by unmixing ([06](06-scene-method.md)). Displace the plume region horizontally by a sine whose phase advances with time, so the shape travels upward. Weight the displacement from zero at the plume's source, growing upward, and back to zero near the rim. Exclude everything that holds or surrounds the source.
- **Parameters** — `dx = A·sin(2π(y/λ + phase))`, A about 0.7 % of the width, λ about 14 % of the width; phase advances 2 cycles per 8 s loop. Weight ramps over about 22 % of the width above the base; zero within about 2 % of the rim.
- **Fails when** — At small display sizes the idle is almost invisible: only thin lines move, crowded at the rim. A larger plume as the event reads as the plume rising, not as the figure acting, and a hold on it reads as jittering lines.
- **Validated in** — 1 project

### Wind sway of dappled shadows

- **Use when** — A calm scene has drawn dappled shadows near its edge; wind should be felt, not seen.
- **How** — Warp only the shadow ring near the rim with low-frequency sine displacement fields whose time phases are whole multiples of the loop. Objects inside the ring get zero weight.
- **Parameters** — 8 s loop, `ph = 2πt/8`, x and y in % of the width: `dx = 0.81·sin(x/7.2 + 2ph) + 0.38·sin(y/5.3 − ph)`, `dy = 0.63·sin(y/6.6 + ph + 1) + 0.31·sin(x/4.7 + 3ph)` (displacements in % of the width).
- **Fails when** — If the edge shadows do not read as foliage shadows in the still art, the sway reads as a moving texture. Drifting warm light spots as an idle were invisible.
- **Validated in** — 1 project

## Turns and spins

### Full turn back to the rest pose

- **Use when** — Rotating parts have a meaningful rest pose, and the event must read as an action that ends on that pose.
- **How** — Each part makes exactly one full turn in its forward direction, one part leading and the other following, eased into the rest pose, then held. Take the part sprites from the original art, matted against the repaired background, and rotate them about the measured pivot. The shadow is the parts' alpha shifted and tinted; clip every layer to the alpha of the surface they sit on. This is the one-way form of a return ([05](05-animation-design.md)): unit-test that each part starts and ends at rest, turns exactly 360°, never runs backwards, keeps the leader ahead, stays under a per-frame angle limit, and has no overshoot at the stop.
- **Parameters** — Event 2.4 s: leading part turns 0.05–1.40 s, following part 0.25–1.65 s, smootherstep `u³(6u² − 15u + 10)`, hold about 0.75 s; measured peak 16.7° per frame against a limit of 25° per frame. Idle (with the event freezing it at phase 0): the parts open apart by `2.5°·(1 − cos(2πt/4))/2` each, 4 s period, 8 s file. Shadow offset about (0.94 %, 0.78 %) of the width, opacity 0.45.
- **Fails when** — Parts the art does not have (an extra part, speed rings, glows) read as broken art. An out-and-back version reads as a rewind, and tuning its depth or timing does not change that reading. The opening idle is near still at small display sizes. A contact sheet sampled every 0.1 s makes fast parts look scattered; check an every-frame sheet before changing anything.
- **Validated in** — 1 project

### Spin of a carrying surface with a friction stop

- **Use when** — A rotating surface carries many objects; its rim, any cloth and its shadow stay put.
- **How** — Unmix all items off the flat surface colour into one rotating layer and refill the surface flat. Speed ramps up, then constant deceleration brings the surface to rest exactly at 360°, with no bounce. Everything that overlaps the surface turns with it. Blur with a half-frame shutter (see "Shutter-averaged blur").
- **Parameters** — Event 3.0 s: start 0.2 s; speed ramps linearly over 0.3 s to 280°/s; deceleration time `2·(360° − θ_ramp)/280°/s` ≈ 2.27 s; at rest from about 2.77 s. A light sweep works as the idle.
- **Fails when** — An object at the edge that only partly belongs to the surface reads as glued to it when it turns and as odd when it stays; make everything on the surface share the motion. A full shutter over many similar objects blurs them into dots. An overshoot reads as a small rewind. A reviewer may report a bounce when the angle is monotonic; check the numbers before changing the motion.
- **Validated in** — 1 project

### Spin-up landing on the idle angle, with beat pulses

- **Use when** — A disc turns in the idle and the event needs energy without new elements.
- **How** — The idle turns at constant speed. The event adds a speed shape (rise, hold, long decay) normalised so the extra angle lands the end on the idle's start angle ([06](06-scene-method.md), continuous turn). Beats scale the whole disc with a fast swell and exponential release. Fixed reflections stay put as a light veil; rebuild the surface under them from the same radius 90° round.
- **Parameters** — Idle 45°/s (one turn per 8 s). Event 2.4 s, 4 extra turns, peak about 2.7 turns/s. Speed shape: 0 until 0.12 s; smoothstep to 1 by 0.40 s; 1 until 1.10 s; then `(1 − smoothstep((t − 1.1)/1.25))^1.4`. Beats at 0.04 / 0.60 / 1.10 s with +8.5 % / +4 % / +3.5 % scale, 0.07 s swell, release time constant 0.07 s. Reflection veil 55 % white.
- **Fails when** — Concentric patterns hide rotation; the turn reads only through a non-symmetric mark (about 11 % of the width across). Small beats do not read. Discrete motion-blur copies leave ghost marks during the slow-down.
- **Validated in** — 1 project

### Shutter-averaged blur

- **Use when** — A fast rotation would otherwise jump between frames or leave copies.
- **How** — Average several renders spread across the frame's shutter interval. Use a full-frame shutter for one symmetric object and a half-frame shutter for many similar objects, so each stays legible.
- **Parameters** — Full frame: average over `[angle(t), angle(t + one frame)]`, one sample per 0.6°, 1–64 samples. Half frame: the shutter starts halfway back to the previous frame's angle, one sample per 0.8°, 2–24 samples, off below 1° per frame.
- **Fails when** — A few discrete copies read as ghosting. A full shutter over many similar small objects turns them into dots.
- **Validated in** — 1 project

### Full turn of a sphere shown from one side

- **Use when** — A sphere with a surface pattern must turn fully, but the source shows only one face.
- **How** — Do not stretch or resample the visible face. Rebuild the sphere from a complete surface source (for a map, public-domain polygons) in orthographic projection, matching the source's camera, starting view and palette, including any rim highlight. Drop details too small to read at the display size. The event adds one turn with smootherstep, landing on idle frame 0.
- **Parameters** — Radius about 37.5 % of the width; camera latitude 22°; starting view taken from the source. Idle one turn per 16 s. Event 2.6 s; extra angle `360° − (360°/16 s)·2.6 s`, eased over 0.15–2.40 s.
- **Fails when** — An 8 s idle turn is too busy. Resampling the visible face with a small wobble gives no back side and no true turn. Check the rebuilt palette against the source in a static proof before animating.
- **Validated in** — 1 project

## Paths, lifts and side objects

### Orbit behind an occluding body

- **Use when** — A flying object travels around a body that hides it on the far side.
- **How** — Put the path on a tilted ellipse with a depth value. In front, the object scales up slightly; behind, the body's alpha hides it pixel by pixel so it slides behind the body's edge. Keep an even screen speed across the front by mapping time through `arccos`, so the projected speed is near constant. Draw the trail only on the front side, fading toward its tail and out at the end, outlined in the body's colour so it reads on pale areas.
- **Parameters** — Ellipse semi-axes about 41 % × 10.6 % of the width, tilt −7°, centre about 0.6 % below the body's centre. Fade in from 0.20 s; front crossing until 1.45 s; behind the edge by 1.75 s. Scale `0.75 + 0.35·depth`. Trail fades over 1.7–2.4 s.
- **Fails when** — Ease-in/out stalls the object at each edge for nearly a second and reads as stuck. Also check for: the object vanishing in one frame at the end, a stray dot at the start, a hooked trail end outside the body.
- **Validated in** — 1 project

### Lift shown by shadow offset

- **Use when** — Top-down or near top-down scenes where an object leaves the surface and moving the object itself would cost readability.
- **How** — Keep the object almost in place; push its shadow away from it, and soften and lighten the shadow as height grows. At rest use the original painted shadow; fade it out as the object lifts while the projected shadow fades in. A small scale-up adds "closer to the camera".
- **Parameters** — `lift` runs 0–1; `h` is the implied height in % of the width. Set A: real lift about 1.6 % of the width, implied height about 4.1 %; shadow offset `(0.63 % + 0.75h, 0.31 % + 0.55h)`; blur `0.25 % + 0.5 %·lift`; strength `0.9·min(1.6·lift, 1)`; painted shadow fades as `(1 − lift)^1.5`. Set B: shadow offset `(0.56 % + 0.2h, 0.44 % + 0.46h)`; blur `0.28 % + 0.1h`; density `0.25 − 0.029·min(h, 3.75)`; object scale `1 + 0.0048·h`.
- **Fails when** — A projected shadow that lands on a neighbouring pale area reads as a stain. A small lift may read as rocking on the base edge; the intent reads, the airborne sense stays weak.
- **Validated in** — 1 project

### Contrast map before choreography

- **Use when** — Before choreographing any move of a pale or dark subject over a patterned background ([05](05-animation-design.md), light and dark layout).
- **How** — For each candidate pose, mark where the subject's outline still contrasts with what is behind it. Choreograph only inside that area. Replace forbidden moves with a shadow offset (see "Lift shown by shadow offset") or with leans toward a contrasting background.
- **Parameters** — No numeric parameters. Typical outcome: a planned lift of 5.6–7.5 % of the width cut to about 1.6 %, and leans kept to the contrasting side (18°, then 11°).
- **Fails when** — Without the map, a subject that enters an area of its own tone loses its outline: it reads as deforming or dissolving, and its return reads as a jump back.
- **Validated in** — 1 project

### Staggered lift, aim and set-down of side objects

- **Use when** — Small objects beside a fixed subject can act (pick up, aim at the subject, set down) while the subject stays fixed and readable.
- **How** — Cut each object from the original and repair what it and its baked shadow covered. Each object follows a travel curve (rise, hold, return) with a lift arc on top: move outward first for clearance and lift the far end, then turn inward so the tip points at the subject. Show the lift of the far end as pitch foreshortening about the grip point. Stagger the objects: the first to leave returns last. A short glint crosses a reflective surface only near one angle. Check every frame: no overlap with the subject grown by about 0.6 % of the width, no overlap between the objects.
- **Parameters** — Event 2.4 s over an 8 s idle. Travel: smoothstep in, hold, smoothstep out — first object windows 0 / 0.70 / 1.57 / 2.40 s, second 0.26 / 1.00 / 1.35 / 2.22 s. Lift arc `sin(π·progress)`; early-out curve `1 − (1 − p)^n`, n = 2–4. Height `5.3 %·arc + 1.25 %·p` and `5 %·arc + 1.1 %·p` of the width; pitch 45–47.5°, giving a foreshortened length of about 68–71 % at the ready pose. Glint `max(0, 1 − ((angle − a₀)/4.5°)²)²`, a₀ the angle where the light catches; strength 0.88 on the way in, 0.27 on the way back.
- **Fails when** — A single small tap reads as weak. A ready pose whose forward axis does not point at the subject reads wrong; tall objects need the pitch projection to aim correctly. Pattern reuse in the repair stays visible at zoom.
- **Validated in** — 1 project

## Figures

### Camera-follow ground bob

- **Use when** — Figures run or walk in place and the ground has visible lines.
- **How** — First establish what each element is and what it moves with: the ground lines belong to the ground and do not scroll, the camera follows the figures, the shadows belong to the figures. The ground bobs slightly with the strides, lagging the figure. Project each shadow every frame from the figure's un-bobbed silhouette with an affine fitted to the source shadows, and darken the ground multiplicatively, so a ground line under a shadow gets darker too. Shadows stop at the rim.
- **Parameters** — 2.5 strides/s; an 8 s loop holds 20 strides (10 leg cycles); figures half a stride apart. Ground bob about 0.34 % of the width per stride, lag 0.15 stride. Body bob about 0.41 %. Shadow shade multiplier per channel (0.93, 0.81, 0.78), tuned to the ground colour. Fitted affines reached IoU 0.64–0.66 against the source shadows.
- **Fails when** — Ground lines misread as stripes get scrolled; moving the ground together with the shadows detaches the shadows from the figures. A faint double line can remain where ground lines were repaired.
- **Validated in** — 1 project

### Jointed limbs from generated parts

- **Use when** — The motion needs joints (arms and legs swinging), but the limbs overlap or carry outline strokes or glows, so they cannot be cut cleanly.
- **How** — Stop cutting. Ask the generator for each figure as separate parts (torso with head, near and far arm, near and far leg) registered to the source on a shared canvas, with shoulder, hip, elbow and knee coordinates. Assemble in draw order far leg, near leg, far arm, torso, near arm. Legs swing about the hip in antiphase; each arm swings opposite its same-side leg. Bend forearms as the arm comes forward and shins on the back swing. In the rest pose, each hand and foot at both ends of its swing must sit outside the torso silhouette; let the swing dwell at the ends and pass the torso quickly.
- **Parameters** — Leg swing 21°, arm swing 44°; elbow bend up to 24° (arm forward), knee bend up to 10° (leg back); arm curve `sign(cos)·|cos|^0.45`, legs plain `cos`; one leg cycle per two strides. Parts at 3× the source resolution.
- **Fails when** — Cut limbs rotated about joints tear at the hips, break at the shins and leave outline shards. In a top-down view a mid-swing hand over the torso reads as a smudge. Generated strokes come out thicker than the source's; compare line weight before assembling.
- **Validated in** — 1 project

### Soft local warp for overlapping flat figures

- **Use when** — Figures overlap in a flat illustration so nothing can be cut out, but a small motion with a cause (a nod on a beat, a sway, a lean) is needed.
- **How** — Build a rotation field: each region (a head, a body, a held bunch of stems) gets a soft-edged weight map, a pivot and an angle; scale the inverse rotation by the weight per pixel and resample the source. Fixed parts get zero weight through soft polygons. Weights fade to zero before the rim; fill outside the rim with the background colour first, so the warp never drags the outline in.
- **Parameters** — Nods 5–6° on each beat with a quick dip `sin²(π·min(phase/0.45, 1))` and a drop of about 0.25 % of the width, staggered by a third of a beat between figures; body sway 1.6° over two beats; lean back 8° about the waist. Warp weight `clip((R − r)/w)`, r the distance from the frame's centre, R about 36 % and w about 4.4 % of the width; head weights feathered about 1.25 %, body about 2.2 %. Stems pivoting at a grip: weight `height^0.65`; idle angle `1.4°·sin(2πt/4) + 1.28°·sin(2πt/4 + 2.4·noise)`, noise a Gaussian-smoothed field (σ about 5.6 % of the width) so the tips drift out of phase.
- **Fails when** — A large lean (13°) drags a head out of shape; reduce the angle and move the pivot down to the waist. A gust that travels across a held bunch reads as twisting, and pale thin parts stretch into a blob. A warp without a cause is a rejected type ([06](06-scene-method.md)).
- **Validated in** — 1 project

## Light and particles

### Spotlight pool with dimmed surroundings

- **Use when** — Several figures share a scene and one should take focus, with no new elements.
- **How** — Multiply everything outside a soft elliptical pool toward a warm dark tone; keep the original colour inside. Dim fast, hold through the action, bring the light back faster than the hold.
- **Parameters** — Pool radii about 15.6 % × 24.4 % of the width; full light inside 0.90 of the radii, smoothstep to dark at 1.12. Dark multiplier per channel (0.32, 0.21, 0.20). Dim over 0.30 s from the start; light back from 2.15 s over 0.35 s, in a 2.67 s event (4 beats).
- **Fails when** — A hard-edged straight beam reads as a solid object and merges with the figure. Neutral darkening looks grey and dirty; a slow return leaves a grey haze.
- **Validated in** — 1 project

### Particles born and dying on a schedule

- **Use when** — An energetic scene where added elements (symbols, sparks, flashes) were explicitly requested. They are new elements: never add them on the agent's own initiative.
- **How** — List particles with birth time and life and draw them by age only, so the loop closes: no idle particle is alive at idle t = 0, and every event particle dies before the event ends. Use the scene's palette with an outline so they read on light and dark backgrounds. Symbols rise, sway and fade; sparks fly off the rim along a spin, only while the spin is fast; zigzag flashes land on the beats.
- **Parameters** — Idle: 3 symbols per 8 s from the upper-right rim (born 0.8, 3.4, 5.8 s; life 2.2 s; velocity about (2.8 %, −6.3 %) of the width per s; sway 1.25–1.9 % with a 1.1 s period; size about 3.1 %). Event: 4 symbols at the peak, 1.05 s life, speed 4.4–6.3 % per s; sparks only above 600°/s, at most one per 1/60 s, life 0.22–0.36 s, drag `exp(−2.5·age)`, fading 1.9–5 % from the canvas edge; flashes at 0.05 / 0.60 / 1.10 s, 0.24 s each. Fade `smoothstep(u/0.15)·(1 − smoothstep((u − 0.65)/0.35))`. All particles gone by 1.6 s of a 2.4 s event.
- **Fails when** — The peak gets crowded, particles sit on the rim, late sparks look like cotton. Launch symbols outside the rim, and use fewer, thicker sparks only at high speed.
- **Validated in** — 1 project
