# 09 — Delivery to the app

## Specification for developers

Every set's `README.md` states, in a table, with the values from `.art/PROJECT.md`:

| Item | Example |
| --- | --- |
| Format | Animated WebP with transparency; PNG for still frames |
| Size | `<W × H>` px for a transparent square unit; the display rectangle for a full-bleed unit (exceptions named per unit) |
| Frame rate | `<fps>`, for example 30 |
| Framing | Baseline y and centre x in the canvas, or the mask shape and what lies outside it |
| Files | `<set>-<unit>-<variant>-static.png`, `-idle.webp` (loops forever), `-event-<name>.webp` (plays once) |
| Chaining | Each event starts and ends on idle frame 0; play events between idle loops in any order |
| Manifest | `manifest.json` lists every unit, variant, clip, frame count and length ([schema](../templates/manifest.schema.json)) |
| Still masters | One PNG per unit and variant at the working canvas size, for print, advertising and any size the app derives |

Developers read the manifest, not the folder: event lists stay open and grow.

## Previews

| Preview | For | Built by |
| --- | --- | --- |
| Phone files | The user on a phone: GIF or PNG, idle → event → idle, sent as files | `scripts/phone_gif.py` |
| `_previews/preview.html` (suggested layout; else where the project's layout puts previews) | Browsing the set in place; reads the files next to it | Set-specific page |
| Portable page | Sharing with the team: one HTML file, every clip embedded, no external links | `scripts/build_portable.py` |
| Overview PNG | Checking transparency and framing at a glance, on a checkerboard | `scripts/contact_sheet.py` |

The portable page is for desktop browsers. A user on a phone gets the GIF or PNG files, plus the portable page's path for sharing later.

Portable page rules:
- Clips are embedded as base64 and played through Blob URLs recreated on each play, so events restart.
- Controls: variant switch (when more than one), background (light, dark, white, checker), manual mode with event buttons, auto-chain mode (idle one to three times, then a random event).
- Notes on the page: the animation model, the delivery specification, and that the preview is reduced.
- Size is the constraint: reduce frame rate and size for the preview (for example half the frame rate, about 300 px) and say so on the page. Some built-in browser panes refuse large local files; test through a local HTTP server.

## Review report

Use [the template](../templates/review-report.md): the reviewer's overall verdict, a table of every finding with the host's decision and reason, what changed, and what still needs the user's eyes. Store it as a delivery per deliverables-guide.
