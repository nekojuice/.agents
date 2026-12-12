# project-art-assets scripts

Generic tools for cutting, aligning, checking, reviewing and sharing a project's art assets. Nothing in them is tied to one product: every project-specific value is a command-line option, comes from the set's manifest, or is taken from `.art/PROJECT.md`. Project-specific renderers do not go here; they are listed in the project's `.art/tools/README.md`, wherever they are kept.

## Python

Use a Python on the machine that already has Pillow and numpy; do not install packages. The scripts need only the standard library, Pillow and numpy. Run them in isolated mode (`python -I`); each script adds its own folder to the import path, so they can import `assetlib.py` and each other.

Every script has `--help`, prints what it did, and exits with a non-zero code when a check fails or an input is missing.

## Manifest

Set-level tools read a manifest that follows [`../templates/manifest.schema.json`](../templates/manifest.schema.json) (JSON Schema draft 2020-12): set name, kind (`still` or `animation`), format, size, optional fps and framing, the variants every unit has, and per unit and variant the `static` / `still` image and the `idle` and `events` clips. Paths are relative to the manifest, or to its optional `root`.

## Scripts

| Script | What it does | Input | Output |
| --- | --- | --- | --- |
| `cut_cells.py` | Finds the drawings on a hand-drawn sheet, cuts them, removes the paper and places each on a common canvas by baseline and centre | Sheet PNG | `blobs.json`, `cells/<name>.png`, `clean/<name>.png`, `cells/cells.json` |
| `align.py` | Aligns a generated image to the input it was made from, with an optional scale and offset refine search | Generated PNG, placed reference PNG | Aligned PNG, optional overlay PNG, JSON on stdout |
| `check_chain.py` | Checks that an idle loop and its events chain seamlessly, from the decoded files | Idle and event clips (animated WebP or GIF) | `render-evidence.json` |
| `verify_set.py` | Checks a whole set against its manifest: files, variants, sizes, framing, frame counts, chaining | Manifest | Markdown report, optional evidence per clip |
| `contact_sheet.py` | Overview sheets: a grid of stills, or frame strips of animations with time labels | Images, clips or a manifest | PNG |
| `phone_gif.py` | A GIF a phone shows inline: units in a grid, each playing idle, then each event, then idle | Manifest and unit ids, or one idle and its events | GIF |
| `build_portable.py` | One self-contained HTML preview with every clip embedded; variant, background and mode switches; notes from the manifest | Manifest | HTML |
| `mask_outside.py` | Makes everything outside a circle or mask transparent, or verifies that it already is | Still or animated images | Masked image, or a per-file verdict |
| `convert_manifest.py` | Converts an older manifest shape into the schema shape, written to another folder | Older `manifest.json` | Manifest JSON |
| `assetlib.py` | Shared helpers (manifest, decoding, frame difference, backgrounds, body anchor); not a command | — | — |
| `portable_template.html` | Page template used by `build_portable.py` | — | — |

### cut_cells.py

Detects drawings on a sheet downscaled by `--factor` and dilated by `--dilate`, merges loose strokes that lie inside a drawing's box back into it, and leaves label text beside a drawing out. Each cell is cropped with `--pad`, its outline sealed with `--seal` px (per cell with `--seal-override NAME=PX`), the paper flood-filled from the border, the body interior kept, the edge alpha recovered from white and fragments touching the crop edge dropped. Cells are named `r<row>c<col>`; run `--detect-only` first, and pass `--cells` with a `{name: [blob indexes]}` file when the automatic grouping needs a correction.

```sh
python -I cut_cells.py sheet.png --out work/cut --canvas 1024 --baseline 947 --seal-override r4c1=18
```

### align.py

Removes the generated image's paper, scales it so the bottom 25 % of the body matches the reference's width, and places it on the reference's baseline and centre (or `--baseline` / `--center-x`). `--refine` searches scale `--scale-range` and offset `--shift` for the highest recall of `--refine-ref` ink; `--refine-only` runs only the search on an already placed image.

```sh
python -I align.py generated.png work/cut/clean/r2c3.png --out aligned.png --overlay overlay.png --refine --refine-ref base-body.png
```

### check_chain.py

Decodes the clips, expands encoder-merged frames back to the frame interval, and measures on premultiplied RGBA: the idle wrap compared with its largest ordinary step, whether each event starts on idle frame 0 and whether its last frame leads into idle frame 0 (`--join lead-in`, `closing` or `either`), the largest step, and whether anything touches the `--edge` band. A join passes when its mean difference is below `--seam` (default 0.05), or when no pixel differs by more than `--codec-noise` levels (default 32), which is lossy-encoding drift; `--codec-noise 0` applies the strict mean-only rule.

```sh
python -I check_chain.py --idle unit-idle.webp --event wave=unit-event-wave.webp --fps 30 --out evidence/unit/render-evidence.json
```

### verify_set.py

Reports PASS or FAIL with one reason per problem. Use `--evidence-dir` to keep a `render-evidence.json` per unit and variant, and `--units` to check part of a set.

```sh
python -I verify_set.py assets/set/manifest.json --report verify-report.md --evidence-dir evidence
```

### contact_sheet.py

`stills` lays images out in `--cols` columns of `--tile` px; `frames` shows one row per clip with a frame every `--step` seconds in `--cell` px cells. `--bg` takes `light`, `dark`, `white`, `black`, `checker` or `#rrggbb`; `--trim` crops everything to the area the art uses.

```sh
python -I contact_sheet.py frames review/frames.png --manifest assets/set/manifest.json --units a,b --variant color --step 0.25 --bg dark --trim
```

### phone_gif.py

Every `--step`-th frame is kept, the idle plays at least `--min-idle` seconds before the events, and transparent art is placed on `--bg`.

```sh
python -I phone_gif.py --manifest assets/set/manifest.json --units a,b --variant color --out review/phone.gif --cols 2 --cell 240 --trim
```

### build_portable.py

Clips are re-encoded at `--size` px wide, every `--fps-step`-th frame, WebP `--quality`; `--lossless UNIT/VARIANT/CLIP` keeps one clip lossless when lossy encoding would break its join. The variant switch appears only when the set has more than one variant.

```sh
python -I build_portable.py assets/set/manifest.json --out share/set-preview.html --size 300 --fps-step 2 --quality 65
```

### mask_outside.py

`apply` sets alpha to 0 outside the shape (anti-aliased circle edge); `verify` checks `--frames first` or `all` and allows `--tolerance` px for the edge. The default circle is the largest one centred in the image.

```sh
python -I mask_outside.py verify assets/set/*/*-idle.webp --frames all --circle 256,256,256
```

### convert_manifest.py

Recognises a map of `{unit: {variant: {static, idle, events}}}` and a list of `{id, files: {static, idle, event}}`. The output's `root` points back at the old manifest's folder; it refuses to write next to the source.

```sh
python -I convert_manifest.py assets/set/manifest.json --out work/manifest.json --static-size 512,512 --framing 474,256
```
