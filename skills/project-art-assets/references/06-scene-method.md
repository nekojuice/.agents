# 06 — Scene animation method

This chapter applies when the unit is **one merged illustration** with no source layers: a flat drawing where everything that moves has to be separated, or made to move in place, before it can be animated. The other path is a character assembled from drawn parts ([07](07-character-method.md)); a scene switches to that path for one element when its joints cannot be cut cleanly (the generator then draws that element's parts).

The rules every animation obeys (idle plus events, new cause, mood, one-way actions) are in [05](05-animation-design.md). Layer and part handling in general is in [04](04-layers-and-parts.md). Reusable techniques for this path: [06a](06a-scene-techniques.md). The techniques built in a project, with the values it settled on, are in that project's `.art/techniques/scene.md` ([12](12-project-knowledge-base.md)).

Render supersampled (2–4×) and downsample with a high-quality filter to the output size the project specifies.

## Scene renderer structure

One renderer per unit. Every frame is a pure function of time; nothing is carried from the previous frame.

```text
layers = [base_plate, contact_shadows, moving_objects, translucent_effects]
frame_mask = alpha of the original illustration (the round frame, etc.)

idle_state(t):
    p = (t mod IDLE) / IDLE
    return every animated value as a function of p        -- p = 0 and p = 1 give identical values

event_state(te):                                          -- 0 <= te <= EVENT
    s = idle_state(te)                                    -- or idle_state(0) frozen, see below
    for each event channel c:
        s[c] += envelope_c(te) * delta_c(te)              -- envelope_c(0) = envelope_c(EVENT) = 0
    return s

render(s):
    out = base_plate
    for layer in layers[1:]:
        out = over(out, layer.transformed_by(s))
    out.alpha = min(out.alpha, frame_mask)                -- transparent outside the frame
    return out
```

- **Shared timeline.** Idle and event read the same clock. An event either keeps the idle running underneath or freezes the idle at its phase-0 shape for the event's length. Either way the event's first frame is idle frame 0.
- **Event length.** When the idle keeps running, make the event a whole number of the idle's own periods — beats, strides, breaths — so the idle's phase at the end equals its phase at the start; force every periodic phase to a whole number of cycles. When the idle is a continuous turn, choose the event's extra rotation so the end angle lands on idle frame 0: `extra = k·360° − idle_speed·EVENT`.
- **Render both sides of the join at the same state.** The event's last frame and the idle frame that follows it are rendered from the same state values, not cross-faded. A fade at the tail to "get back" hides a discontinuity instead of removing it.
- **Numeric join checks.** Idle frame at `t = IDLE` equals frame 0 (pixel difference 0, or an angle difference far below one frame's step). Event frame 0 equals idle frame 0. Event last frame to idle frame 0 differs less than one ordinary event step.
- **Frame mask.** Effects that cross the frame (sparks, a lifted object, a raised head) either stay inside the canvas with a transparent border or fade before the canvas edge. Warps fade to zero a few pixels inside the rim so the frame's outline never bends.
- **Encoding.** Lossless animated WebP with frame durations that average the project's frame rate; idle `loop 0`, event `loop 1`, plus an idle → event → idle demo. The encoder merges identical consecutive frames, so verify decoded files by time, not frame count. A lossy clip can make the last frame jump against idle frame 0; re-encode that clip losslessly.

## Layer separation for a merged illustration

Split into four kinds of layer:

| Layer | Contents | Rule |
| --- | --- | --- |
| Fixed base plate | Everything that never moves, with the areas under moving objects repaired | Repair only where a moving object or its baked shadow was; every other pixel stays identical to the source |
| Moving objects | Each object that moves, as its own RGBA layer with a pivot | Take original pixels; do not redraw |
| Contact shadows | Shadows of moving objects | Remove the baked shadow with the object; regenerate per pose. A still object keeps its original painted shadow |
| Translucent effects | Steam, smoke, light, reflections | Procedural layer on top, or a fixed veil (a reflection belongs to the light, not to the object that turns under it) |

**Cutting moving objects.**

- Trace a polygon at 4× supersampling and keep only trusted pixels (the object's own tone, above measured colour and alpha floors); replace antialiased edge pixels with the object's tone so background texture does not travel with the object.
- Over a known flat colour, unmix instead of cutting: `alpha` from colour distance, `colour = (rgb − (1 − alpha)·flat) / alpha`. This also separates line art from a flat ground.
- Over a repaired plate, matte by colour difference against the clean plate, with a measured floor and full value; drop stray strokes of the drawing behind by the object's measured width.
- Protect the fixed subject: subtract its conservative silhouette from every repair mask, and check every event frame for moving-object overlap with the subject grown by 2 px.

Record the floors and thresholds that worked in the technique's entry, or in the catalogue's canvas section when several techniques of one set share them ([12](12-project-knowledge-base.md)).

**Filling what a moved object uncovers**, in order of preference:

1. Flat areas: refill with the measured flat colour, or rebuild a measured regular pattern (a grid from fitted column and row lines and its measured colours).
2. Symmetric surfaces: copy from a donor at the same radius on a clean part of the object, blended radially; concentric patterns from the same radius at another angle.
3. Thin printed lines crossing the hole: bridge each hole pixel along the direction whose two exits agree best (search many directions over 180°, cost smoothed over a few pixels so a whole line picks one direction); refit straight bands from their visible ink and continue them.
4. Generated fill, last: only inside the uncovered mask, tone-matched at the boundary, recorded with prompt and source file. Never take a generated object, outline or geometry.

**Provenance record** next to the layers (`provenance.json`): source file and its hash, what the moving-object pixels are ("original pixels within traced silhouettes"), what the fill came from ("same-radius donors and neighbouring colours"), plus the repair masks saved as images.

**Checks.**

- Recompose all layers at the original pose and compare with the source; the difference in each moving object's box stays near zero.
- Render each moving object at its largest displacement on the project's light and dark check backgrounds, at the smallest display sizes: ghosts, doubled objects, fill seams, solid bodies turned translucent.
- Zoom the repair 2× at the poses that expose it longest.
- Across every frame of every clip, the fixed region's visible pixels equal the base plate, and the count of opaque subject pixels is constant.

## Recording a technique

Every effect built for a unit — a light sweep, a travelling wave, a turn back to the rest pose, a shadow that shows height — is written into the project's `.art/techniques/scene.md` once it passes, whether it came from [06a](06a-scene-techniques.md) or is new, in the entry format of [12](12-project-knowledge-base.md): when to use it, how it is built, the parameters on the project's canvas, how it failed and what fixed it, and where it was built.

## Rejected-approach types

These kinds of approach failed whenever they were tried. Each project's own cases go to its `.art/rejected.md`.

- **Pixel warping without a cause.** Bending pixels behind masks and proving motion by frame differences: the files pass, the motion reads as unnatural.
- **Amplified-idle events.** The idle's motion made larger or faster, presented as an event.
- **Violent events in calm scenes.** An event whose force does not match the unit's mood reads weak or wrong, however well it is executed.
- **Elements the source art does not have.** Added hands, rings, glows, flying pieces or covers read as broken art.
- **Out-and-back events.** A motion that goes out and returns with no visible cause reads as a rewind.
- **Effects unreadable at display size.** Fast spins, stepped flips and rigid cut-outs turn into blur or flicker at the size the app shows.
- **Generated donor plates.** A generated full image used as a fill donor paints objects the art never had and leaves seams.
- **Tail cross-fades and stepped time.** Fading the last frames back to the first pose, or stepping time, hides a broken join instead of fixing it.
- **Resampling fine detail.** Redrawing or resampling fine surface detail frame by frame passes every file check and still looks unnatural.
- **Mixed ownership on a moving surface.** An object at the edge of a moving surface must clearly ride with it or clearly stay; half of each reads as glued or ignored.
