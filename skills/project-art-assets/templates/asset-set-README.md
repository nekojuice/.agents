# <Set name>

<One paragraph: what the set is, where the product uses it, its status.>

<!-- Paths below follow the skill's suggested layout; replace them with the project's layout from .art/PROJECT.md. -->
Open [`_previews/preview.html`](_previews/preview.html) to browse the set. To share it, send `_previews/<set>-preview-portable.html`: one file with every clip embedded (<size> px, <fps> fps preview).

## Animation model

Each unit has one seamless idle loop and zero or more events. An event starts on idle frame 0 and ends leading into it, so clips chain in any order.

## Specification

| Item | Value |
| --- | --- |
| Format | |
| Size | |
| Frame rate | |
| Framing | |
| Variants | |
| Files | `<set>-<unit>-<variant>-static.png`, `-idle.webp`, `-event-<name>.webp` |
| Manifest | `manifest.json` |

## Units

| Unit | Idle | Events | Status |
| --- | --- | --- | --- |

## Source and records

- Produced in: <run>. Registered in `.art/PROJECT.md`.
- Changes: `CHANGELOG.md`.
