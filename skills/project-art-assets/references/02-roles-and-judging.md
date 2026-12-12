# 02 — Roles and judging

## Who does what

- Anything that adds drawn content or colour goes to the generator. The host processes: cut, clean, align, assemble, rig, render, package.
- The host owns creative decisions and delivers one design. Candidates are compared by the host, not handed to the user.
- A host joining someone else's work first learns how they built it, then improves on that method.

## Judging generated images

Judge in this order, and write every verdict with its numbers in `_judging.md` ([template](../templates/judging-record.md)):

1. **Numbers.** Scale, baseline, centre, stroke recall against the input, sampled body colour against the palette. Alignment has its own check value (for example the recall of the base body); when it is low, run the refine search before judging the drawing.
2. **Overview.** A sheet of all new images on dark and light backgrounds. The overview only finds suspects.
3. **Full size.** A rejection for a missing small element (eye dot, nose, symbol) follows a full-size zoom of that region. A rejection for position, size or distance follows a measurement (coordinates, pixel counts) written into the record.

**Doubt yourself first.** When the same defect survives a redraw, check the host's own processing (alignment, background removal, measurement) before returning the image again. Return limits are spent only on the generator's own errors.

**Return limit.** Three returns per image. After the third, report the image and the defect to the user instead of returning it again.

**Palette first.** Before any colour batch, the generator proposes a palette (one colour per unit plus shared accents) and the host judges it: colours that cannot be told apart at the display size go back. The approved palette is the reference for sampled-colour checks.

**Only what the source has.** A generated image that adds elements the source and the request do not have is returned.

When the generator disputes a verdict, the full-size view decides, and the record gets a correction line.

**Know what a measure can judge.** Stroke recall against the input holds only where the input and the base share the same shape. A part drawn from a cell whose head differs from the base, or a different view (side, back), is judged by body measurements and a full-size visual comparison, with the recall kept for reference.

## Batch rhythm

- One request file per batch, a table with each image's input, what to add, colours and output name ([template](../templates/generator-request.md)); send the batch at once.
- Judge when several have arrived, with one script run: align, overlay, overview, then verdicts. Only the returned image is redone.
- After any change to a processing script, rerun every image and check that images already passed did not change.
