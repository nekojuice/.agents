# 07a — Character techniques

Reusable techniques for a figure assembled from separately drawn parts, running on the rig, figure transform, local sprite parameters, frame parameter dict and helpers `ss`, `kf`, `bump` in [07](07-character-method.md), under the rules in [05](05-animation-design.md). Every value is a starting value to measure and tune per project; a project's own techniques and settled values go to `.art/techniques/character.md` ([12](12-project-knowledge-base.md)). Lengths are given as a percentage of the canvas side S and assume a figure filling most of a square canvas with its contact point near 92.5 % of the height; y grows downward, so a negative `dy` is up. Angles are degrees, positive = counter-clockwise on screen; times are seconds from the start of the clip, rendered at 30 fps.

**Validated in** counts the projects that built and judged the technique. The skill's manager raises it when a project reports the technique validated ([12](12-project-knowledge-base.md#skill-techniques-and-project-techniques)).

Appendages that hang off the body (ears, leaves, tails, antennae) share one set of techniques: a pivot at the root, a measured rotation limit, a root patch.

## Shared shaping

### Holds, overshoots and zero-ended windows

- **Use when** — any shaped motion: holds, pops with overshoot, multi-beat appendage flaps, envelopes with different attack and release; or an effect, or the stilling of the idle, that must be exactly zero at both ends of an event.
- **How** — with `kf`, a hold is two equal keys and an overshoot is a key past the target followed by the target. With `bump`, multiply the idle motion by `1 − bump` to still it during the event, or multiply an effect by `bump` to let it in and out.
- **Parameters** — keys 0.03–0.9 s apart; pop-in scale keys (0.95, 0.2), (1.15, 1.3), (1.35, 1.0). Bump windows 0.7 s (a flash) to 3.7 s (a long event); idle-stilling windows start 0.2–0.5 s in and end 0.3–0.6 s before the clip ends.
- **Fails when** — the first or last key is not the rest value: the clip starts or ends off idle. A bump window that reaches past the clip end cuts the effect instead of finishing it.
- **Validated in** — 1 project

## Idle techniques

### Round-bottom rock (idle)

- **Use when** — the base idle for a figure with a round bottom; one shared vocabulary for a whole set, with moods differing by amplitude, period and what is added. For another bottom shape, measure the contact curve's radius first, or lean about the contact point instead.
- **How** — `roll = A·sin(2πt/T)` through the roll term of the figure transform, so the body rolls on its base. Variants: a slower squash in quadrature for a wobbly orbit (dazed); a one-sided lean `−A·(0.5 − 0.5 cos(2πt/T))` for a skeptical tilt (doubtful); an added third harmonic for unease (worried); a slow sink `q = −0.015·(0.5 − 0.5 cos(2πt/T))` for sadness.
- **Parameters** — neutral and content ±3°/4 s; proud ±1.5°/4 s; sly ±2.5°/4 s; strong ±1.2°/3 s; happy ±3°/3 s; worried 1.8° plus a 0.6° third harmonic/4 s; sad ±1.5°/5 s; doubtful 0 to −3.5°/5 s; dazed ±3° with `q = 0.015 cos − 0.015`/4 s.
- **Fails when** — the body turns about its centre without the roll's horizontal shift: the base slides on the floor.
- **Validated in** — 1 project

### Tremble and jitter (idle)

- **Use when** — a pleading quiver, fuming anger, over-full excitement.
- **How** — small horizontal sine offsets on the whole figure at a frequency that is a whole multiple of the idle frequency, so the loop closes. Symbol marks get their own offsets with a per-mark phase so they shimmer independently.
- **Parameters** — pleading `dx = 0.10 % S · sin(2π·3t)`, T = 2 s, tremble marks `dx = 0.12 % S · sin(…)` with alpha alternating 0.5–1.0; angry `dx = 0.11 % S · sin(2π·6t)`, T = 3 s; excited `dx = 0.17 % S · sin(2π·5t)`, `dy = −0.13 % S · |sin(2π·4t)|`, T = 1 s, jitter marks ±0.23 % S / ±0.16 % S at 6–7 Hz.
- **Fails when** — a frequency is not a whole multiple of 1/T: the loop jumps at the seam.
- **Validated in** — 1 project

### Rhythmic bob with contact squash (idle)

- **Use when** — a taunting, beat-like bounce with no event.
- **How** — `dy = −A·|sin(2πt/T)|` gives sharp contacts; add a brief squash only near contact: `q = −0.03·max(0, 1 − w/0.2)` with `w = |sin(2πt/T)|`.
- **Parameters** — A = 0.70 % S, T = 2 s (one bounce per second).
- **Fails when** — no failure recorded.
- **Validated in** — 1 project

### Limb tension pulse (idle)

- **Use when** — a raised limb drawn as its own rotating part that should look like it keeps tensing.
- **How** — rotate the limb around its root pivot with a one-sided ease `f = 0.5 − 0.5 cos(2πt/T)`; marks drawn on the limb ride the limb's matrix and pulse with the same `f`.
- **Parameters** — limb `−4·f`°, T = 3 s; marks scale `1 + 0.12 f`, alpha `0.6 + 0.4 f`.
- **Fails when** — under squash the limb root shows a pale break; a root patch ([07](07-character-method.md), joins and seams) fixes it.
- **Validated in** — 1 project

### Appendage lag (idle follow-through)

- **Use when** — long soft appendages (ears, leaves, tails, antennae) on a lively idle.
- **How** — turn the appendages with the same sine as the body, phase-shifted so they trail the rock.
- **Parameters** — `appendage = −4 sin(2πt/3 − 0.7)`° against `roll = 3 sin(2πt/3)`.
- **Fails when** — the amplitude plus any event swing exceeds the rotation clamp; the excess flattens into a hold at the limit.
- **Validated in** — 1 project

### Twinkle (symbols)

- **Use when** — sparkles and stars that should flash in turn.
- **How** — `p = max(0, sin(2π·phase))³`: off half the cycle, a sharp peak in the other half. Drive alpha, scale and rotation from `p`; give star i of n a phase offset `i/n`. When the finished art places stars elsewhere than the symbol part, place copies of the star sprite at the finished art's star positions, scaled to each star's width.
- **Parameters** — alpha `0.55 + 0.45 p`, scale `1 + 0.22 p`, rotation `20 p`°; star period 2 s (calm) or 1.5 s (lively).
- **Fails when** — no failure recorded.
- **Validated in** — 1 project

### Cycling symbols (idle)

- **Use when** — a symbol that carries the mood continuously: rising hearts, sliding sweat, a dripping tear, pulsing side marks, a spinning swirl, a glint.
- **How** — drive each mark from a wrapped phase `ph = (t/T + i/n) mod 1` and fade it at both ends of its path, so the reset is invisible. Tie marks to the body motion when they belong to it (side marks bright on the side the body sways to).
- **Parameters** — hearts: `dy = −7.0 % S · (ph − 0.5)`, alpha `sin(π ph)^0.8`, scale `0.85 + 0.3 sin(π ph)`, T = 4 s. Sweat: `dy = S · (−0.94 % + 3.8 % · ph^1.4)`, alpha keys (0, 0), (0.12, 1), (0.75, 1), (1, 0), T = 4 s. Tear: starts 0.78 % S below the lowest pixel of the tear streak, falls `9.4 % S · u²` over half of a 5 s cycle, scale 0.24 → 0.8 over the first fifth of its fall. Side marks: alpha `0.45 + 0.55 max(0, ±sin)`. Swirl: `−360·t/T`° (one turn per idle). Glint: one flash per cycle, `bump(t, 0.7, 1.4)` adding 0.5 to alpha, 0.45 to scale and 45° to rotation.
- **Fails when** — no failure recorded.
- **Validated in** — 1 project

## Events

Each event's length is a whole number of idle periods ([07](07-character-method.md), chaining).

### Blink by face swap

- **Use when** — every unit with open eyes; the default quiet event.
- **How** — swap the whole front layer for one built with the closed-eye face for 0.2 s mid-cycle; all other motion continues unchanged. Closed-eye faces are new drawing: make them as parts first and check that they change only the eyes.
- **Parameters** — 6 frames at 30 fps, centred at T/2 (T = 4 s: 1.93–2.13 s); event length T when T ≥ 2 s, otherwise 2T.
- **Fails when** — no failure recorded. Check that the closed eyes line up with the open ones; within about 0.6 % S no offset is needed.
- **Validated in** — 1 project

### Appendage flick with a clamp

- **Use when** — a quick appendage reaction inside a larger event (an impact flap, a jump swing, appendages pulled in while cowering). Not as an event on its own.
- **How** — a multi-beat key list on the left and right appendage angles, mirrored for symmetry; the renderer clamps every appendage angle to the measured rotation limit.
- **Parameters** — rotation limit ±10°; twitch keys 7, −4, 2° over 0.4 s; impact flap −6 → +10 → −4 → +2 → 0°; cower ±10° held.
- **Fails when** — used as a standalone event: within the angle the root can cover, a flick does not read, and enlarging it exposes the root seam; keep the unit at a blink instead. Keys beyond the clamp saturate into a short hold at the limit; write them inside it.
- **Validated in** — 1 project

### Hop

- **Use when** — a confident or buoyant jump.
- **How** — anticipation squash, then take-off stretch; a parabolic air phase with a slight stretch easing out and a small stretch before touchdown; a landing squash with a damped rebound. Still the idle rock with a bump across the hop. For a buoyant jump, add an appendage swing that lags take-off and overshoots on landing.
- **Parameters** — anticipation 0.16 s: `q` 0 → −0.09 (at 0.12 s) → +0.05. Air `dy = −4H·u(1 − u)`, air `q` keys (0, 0.05), (0.35, 0), (0.8, 0), (1, 0.03) over air fraction u. Landing `q = −0.11·e^(−0.9τ/0.14)·cos(2πτ/0.34)`, τ from touchdown. Compact hop: H = 5.5 % S, air 0.42 s, start 0.8 s, T = 3 s. Buoyant jump: H = 7.4 % S, air 0.5 s, start 0.7 s; appendage swing keys 0, 14, 10, −9, 5, −2, 0° from take-off to 0.55 s after landing.
- **Fails when** — frame sheets sampled every 0.2 s miss the apex; judge lift, squash and rebound instead of asking for more airborne separation. A swing key past the clamp (14° against ±10°) saturates.
- **Validated in** — 1 project

### Stomp

- **Use when** — anger: the landing must dominate the action.
- **How** — a quick, low lift with ease-out; a brief hang; a fast ease-in drop; at contact the deepest, shortest squash plus a small recoil; a horizontal impact shudder; an appendage flap that reacts to the impact. Force the squash to exactly zero well before the clip ends.
- **Parameters** — anticipation `q` keys (0.7, 0), (0.82, −0.06), (0.85, 0.04); lift 0.85 → 1.05 s, `dy = −2.5 % S · (1 − (1 − u)²)`; drop 1.05 → 1.13 s (0.08 s), `dy = −2.5 % S · (1 − u²)`; impact `q = −0.19·e^(−τ/0.09) + 0.03·e^(−τ/0.25)·sin(2πτ/0.3)`; fade `q·(1 − ss((t − 2.3)/0.3))`, zero from 2.6 s of 3 s; shudder `dx += 0.23 % S · sin(2πτ/0.06)` for 0.12 s; idle tremble stilled with `bump(0.6, 1.6)`.
- **Fails when** — it is a hop with a slightly bigger landing squash: it reads as a small jump. Fix with the asymmetric lift and drop, a deeper and faster squash (−0.19 with 0.09 s decay against the hop's −0.11 with 0.14 s) and the shudder. A recoil tail that has not decayed leaves the last frame off idle; the forced fade fixes it.
- **Validated in** — 1 project

### Double hop with contact between hops

- **Use when** — excitement: two impulsive lifts.
- **How** — two hop calls, switching to the second at its start time. Leave a visible ground contact between the first landing and the second anticipation. Fade the squash to zero before the end.
- **Parameters** — H = 4.3 % S; hop 1 at 0.2 s, air 0.34 s (lands 0.70 s); hop 2 at 1.0 s, air 0.32 s; `q·(1 − ss((t − 1.75)/0.22))`; jitter stilled with `bump(0.1, 1.9)`; length 2 s = two idle periods.
- **Fails when** — the second hop starts while the first rebound is still running: it reads as alternating stretch and squash instead of two jumps. Start it a little later (0.05 s was enough).
- **Validated in** — 1 project

### Sigh (inhale, hold, release)

- **Use when** — satisfied contentment.
- **How** — stretch up on the inhale, hold, release into a longer, lower squash, settle. Side marks retract on the inhale and pop back slightly enlarged with the release, so the marks show the cause.
- **Parameters** — rock reduced by 75 % under `bump(0.3, 3.7)`; `q` keys (0.5, 0), (1.4, 0.085), (1.95, 0.085), (2.75, −0.06), (3.3, 0.008), (3.6, 0): inhale 0.9 s, hold 0.55 s, release 0.8 s. Mark alpha keys (0.6, 1), (1.2, 0), (2.5, 0), (2.9, 1); mark scale `1 + 0.35·bump(2.5, 3.4)`.
- **Fails when** — shallow and without the marks, it reads as a dozing nod; deepen it and tie it to the marks.
- **Validated in** — 1 project

### Puff (held presentation)

- **Use when** — pride: a held, presented pose, not a breath.
- **How** — uniform grow (not vertical stretch) plus a lean back (chin up), held; one extra sparkle pops in with an overshoot at the held peak and turns slowly; release with a tiny undershoot. Still the idle rock across the event.
- **Parameters** — `grow = 1 +` keys (0.5, 0), (1.0, 0.1), (2.4, 0.1), (2.9, −0.015), (3.25, 0.004), (3.5, 0); roll −5° × keys (0.6, 0), (1.1, 1), (2.3, 1), (2.9, 0); extra star offset (3.5 % S, 13.3 % S) from the star it copies, scale 0.8 × keys (0.95, 0.2), (1.15, 1.3), (1.35, 1.0), alpha keys (0.95, 0), (1.15, 1), (2.4, 1), (2.8, 0), turn 0 → 30° over 1.0–2.6 s.
- **Fails when** — small, it reads as a nod; enlarge it and add the chin-up lean. Uniform grow plus lean gives a different silhouette from a sigh's vertical stretch, so the two do not overlap.
- **Validated in** — 1 project

### Lean-in with a hold

- **Use when** — pleading: lean in and stay there.
- **How** — lean about the contact point (not roll), hold, return slowly; stop the rock and most of the quiver while held so the hold reads as deliberate.
- **Parameters** — `hold` keys (0.3, 0), (0.9, 1), (2.6, 1), (3.6, 0); `lean = 12·hold`°; `roll·(1 − hold)`; quiver `dx·(1 − 0.85 hold)`; length 4 s = two idle periods.
- **Fails when** — small frames sampled every 0.1 s read it as a light sway; judge it on frames of about 300 px. A head-only tilt needs a separate head part; without one, the whole-body lean stays distinct from a rolling skeptical tilt by its pivot and its held stillness.
- **Validated in** — 1 project

### Snicker (suppressed-laugh burst)

- **Use when** — sly, suppressed laughter.
- **How** — a compact burst: a still lead-in, 0.65 s of fast small hops with a little side shake and squash in time, then a definite stop. A glint mark stays fully lit and spins with each pulse. Timing carries it, not amplitude.
- **Parameters** — envelope keys (1.45, 0), (1.5, 1), (2.15, 1), (2.22, 0); rock reduced 80 %; `w = |sin(2π·4(t − 1.4))|` (8 pulses per second); `dy = −1.6 % S · env·w`; `dx = 0.31 % S · env·sin(2π·4(t − 1.4) + 1.2)`; `q = 0.05·env·(w − 0.5)`; glint scale `1 + 0.5·env·w`, rotation `90·env·w`°.
- **Fails when** — the pulses run without a clear start and stop: it reads as glancing eyes or a faint shake. Group them into a burst; the amplitude need not grow. Fast pulses alias in 0.2 s sampling, so judge this one at playback speed.
- **Validated in** — 1 project

### Reach (sustained stretch)

- **Use when** — craving: stretching toward something.
- **How** — a sustained vertical stretch with a quick tiptoe wobble replacing the rock, then a drop back with a small landing squash.
- **Parameters** — envelope keys (0.6, 0), (1.3, 1), (2.6, 1), (3.1, 0); `q = 0.14·env`; roll blends to `2.2·env·sin(2π·3(t − 1.3))`°; landing `q` keys (3.0, 0), (3.15, −0.025), (3.4, 0).
- **Fails when** — a lower stretch reads but is weak; stretch higher.
- **Validated in** — 1 project

### Second symbol

- **Use when** — a feeling grows: a second mark of the same kind appears (a second question mark for doubt).
- **How** — draw a copy of the existing symbol sprite as an extra sprite: pop in with an overshoot, hold, shrink and fade out; tilt it the other way. Place it clear of the head through the whole idle lean.
- **Parameters** — offset (−33.6 % S, −7.4 % S) from the first mark, scale 0.8 × keys (1.0, 0), (1.2, 1.2), (1.35, 1.0), (3.4, 1.0), (3.8, 0), alpha keys (1.0, 0), (1.1, 1), (3.4, 1), (3.8, 0), rotation −12°; length 5 s = one idle period.
- **Fails when** — placed just above the crown, it looks attached to the head; move it up and out and check it zoomed.
- **Validated in** — 1 project

### Cower with an added mark

- **Use when** — worry: a withdrawal.
- **How** — a fast squash down, held with a fine shiver and appendages pulled in to the clamp, then a slow recovery; a copy of the sweat drop slides down on the other side of the head.
- **Parameters** — envelope keys (0.7, 0), (1.05, 1), (2.4, 1), (3.2, 0) (in 0.35 s, out 0.8 s); `q = −0.15·env`; `dx = 0.20 % S · env·sin(2π·8t)`; appendages ∓10·env°; drop offset (−34.4 % S, −1.6 % S + 3.9 % S · u^1.4) over 1.05–2.65 s, scale 0.85, rotation −15°, alpha keys (0, 0), (0.12, 1), (0.8, 1), (1, 0).
- **Fails when** — shallow, it reads as a head tilt; deepen the squash, strengthen the shiver and add the drop. A drop that crosses an eye must move outside the head.
- **Validated in** — 1 project

### Sniffle

- **Use when** — sadness: involuntary catches, not breathing.
- **How** — two quick upward catches with a slower release and a pause between, then a smaller third and a long settle; still the rock across them; keep any slow tear cycle running.
- **Parameters** — hitch keys (1.4, 0), (1.52, 1), (1.85, 0), (2.1, 0), (2.22, 1), (2.55, 0), (2.8, 0), (2.9, 0.6), (3.2, 0) (0.12 s up, 0.33 s down); `q += 0.07·hitch`; `dy = −1.1 % S · hitch`; rock stilled with `bump(1.2, 3.2)`; length 5 s.
- **Fails when** — soft, merged catches read as faint; make three clear catches, each with its own release.
- **Validated in** — 1 project

### Near-fall with rolling recovery

- **Use when** — dazed: losing balance and righting, on a round-bottom figure.
- **How** — tip far past the idle range, hold at the extreme, then swing back through a damped oscillation of the roll term (it rolls on its base); fade the extra roll to zero before the end. Give a spinning symbol one extra turn with a monotonic ease so it never reverses and ends where the idle is.
- **Parameters** — rock stilled with `bump(0.2, 3.9)`; extra roll 17° × keys (0.3, 0), (1.0, 1), (1.2, 1), then `17·e^(−1.5τ)·cos(2π·0.85τ)`°; fade `1 − ss((t − 3.2)/0.7)`; swirl `−360·ss((t − 0.3)/3.3)`° added (one full turn).
- **Fails when** — tipped only slightly past the idle, it reads as ordinary rocking; tip far, hold briefly at the tipping point, and add the extra symbol turn.
- **Validated in** — 1 project
