# 03 — Static assets from hand-drawn sheets

Scripts: `scripts/cut_cells.py`, `scripts/align.py`, `scripts/contact_sheet.py` ([scripts/README](../scripts/README.md)).

## Finding cells

Mark ink and coloured pixels, downscale ×8, dilate 3 cells, label connected components: each drawing becomes one large component. Small separate strokes (facial features, fingers) form their own components; merge them into the cell they sit in by position, never by label order.

## Removing the background

Paper white is inside the body too, so "white becomes transparent" erases the body.

1. Dilate the ink to seal small gaps in the outline.
2. Flood fill from the crop border: what the fill reaches is outside.
3. Recover the alpha of outside ink edges from the white background.
4. The body is the largest enclosed region. Other enclosed gaps are transparent when paper-coloured and kept when coloured (a filled heart).
5. Cells with large gaps in the hand-drawn outline get a larger seal radius on their own.
6. Fragments of neighbouring cells or labels that touch the crop edge are removed whole.

Pillow images built from numpy arrays can share read-only memory; an in-place flood fill then silently does nothing. Copy first.

## Aligning

- Every cell keeps the original sheet's scale.
- Baseline: the lowest opaque point sits on one base line.
- Centre: the horizontal middle of the bottom 25 % of the figure. A wide, stable bottom (a round base, a dish) is a better anchor than the head.
- Generated images are aligned back to their input with the same rule, then refined (scale 0.94–1.06, offset ±16 px) by maximising ink recall of the input. Tall additions (ears, hair) mislead a bounding-box estimate; trust the recall.

## Checking

After each processing run, build an overview on a dark background and a light one. Missing backgrounds, see-through bodies and stray fragments show at a glance.
