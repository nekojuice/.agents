# 04 — Layers and parts

Two sources of moving elements, chosen by the animation path ([00](00-asset-route.md)).

## Layers from a merged illustration (scene path)

- Split into: **fixed base plate**, **moving objects**, **contact shadows**, **translucent effects** (steam, light).
- Generation fills only what a moved object uncovers. Limit the accepted area with a mask and record the source of every filled region (`provenance.json` next to the layers).
- Contact shadows are their own layer so they can follow, fade or offset independently. A still shadow keeps the original painted one.
- Check the frame with each moving object at its largest displacement, on dark and light backgrounds: ghosts, doubled objects, seams in the fill, translucent bodies that should be solid.
- Previews may use hand-traced objects and nearby texture for fills to win direction approval; the final round rebuilds complete base plates and objects (original layered files, redraws or generated fills), whichever delivers complete, consistent assets.

## Parts drawn for assembly (character path)

- When joints cannot be cut cleanly — overlapping limbs, outline strokes, glows — ask the generator to draw the parts. Do not spend rounds repairing cuts.
- Parts live in their own library set, apart from finished units ([10](10-asset-management.md)): base bodies, feature variants (ears, tails), faces including blink faces, paws, arms, symbols.
- The parts manifest records for each part: category, variant files, **pivot** (in canvas coordinates), what it **replaces** on the base, and the **alignment** used (scale, offset).
- Every part is aligned to the base body with the refine search before it is judged ([03](03-static-assets.md)).

## Joints and seams

- Every rotating part has a limit past which its root shows; measure it on a dark background and clamp the rig to it (an appendage on a round head may allow only about ±10°). Record the measured limit in the rig section of the project's character catalogue, or in the technique entry when only one technique uses it ([12](12-project-knowledge-base.md)).
- Draw a **root patch** over each rotating part's root: a piece of body interior near the pivot, eroded from the outline, soft-edged, drawn after the part. It hides the part's inner edge at every angle.
- In the static pose, every limb extreme (fist, foot) at both ends of its swing should sit outside the torso silhouette; extremes inside it read as smudges.
