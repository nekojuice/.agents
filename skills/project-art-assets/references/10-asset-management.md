# 10 — Asset management

## Informal area, then version control

- Unfinished sets live in an informal area: a folder that version control ignores, at the place `.art/PROJECT.md` records in its Locations table (for example a prefixed folder next to the repositories). Check that it is ignored before the first write.
- The set registry in `.art/PROJECT.md` ([12](12-project-knowledge-base.md)) has one row per set: kind, path, stage, units, last run. The informal area needs no registry of its own.
- A set moves to its version-controlled place only when the user approves it as final.

## What every set keeps

These hold whatever the folder layout:

- Every set has a `manifest.json` that records where its files are, regenerated from the files after every change. The scripts read file locations from it, so they work with any layout.
- Every set has a preview and a README or other specification of its own.
- Folders or files that are not deliverables (guidelines, original cut cells, references, unused concepts, previews, old versions) are kept apart from the deliverables.
- Replacing a file in an approved set keeps the old version ([Versions and evidence](#versions-and-evidence)).

## Suggested set layout

A project that has no folder layout of its own uses the layout and names below. A project that has one records it in the asset folder layout section of `.art/PROJECT.md` ([12](12-project-knowledge-base.md)), and that record wins over this section.

```
<set>/
  README.md
  manifest.json
  CHANGELOG.md
  <unit>/
  _animations/<unit>/
  _docs/
  _source/
  _reference/
  _concept/
  _previews/
  _history/
<set>-parts/
  README.md
  manifest.json
  <category>/
```

- One folder per unit, named by its ID: an expression word, or `<NN>-<scene>`.
- Folders starting with `_` are not deliverables: guidelines, original cut cells, references, unused concepts, previews, old versions kept only for comparison.
- Animations of a still set go in `_animations/<unit>/`. A set that is itself animation keeps its clips in the unit folders.
- Parts live in a separate `<set>-parts` set whose manifest records pivots, what each part replaces and its alignment.
- Every set has `README.md`, `manifest.json` and `_previews/`. A set changed over several rounds keeps `CHANGELOG.md`.

## Suggested file names

`<set>-<unit>-<variant>[-<clip>].<ext>`

| Part | Values |
| --- | --- |
| `variant` | `line`, `color`; omitted when the set has one version |
| `clip` | `static` (PNG), `idle` (loop), `event-<name>` (one-shot, named after the action) |
| parts | `<set>-<part-id>-<variant>.png` |

Lowercase, digits and hyphens only.

## Versions and evidence

- Replacing a file in an approved set moves the old one to the set's old-versions folder and records the change (in the suggested layout, `_history/<version>/` and a `CHANGELOG.md` line).
- Production records — frame sheets, render evidence, cold reads, reviews — stay in the run. An approved preview may keep its `render-evidence.json` next to the files as proof of quality.
- `manifest.json` is regenerated from the files after every change, never edited by hand.

## Defects found in existing sets

A defect found in a set while working on something else (a test run, a migration) is recorded with its measurement and reported to whoever manages the project, in that run's manager handoff. It is not fixed in passing, and a README is not changed to say "fixed" until the files are re-checked.

## Migrating an older set

A set made before these rules keeps working as it is. When the project uses the suggested layout, rename to it when the set is promoted (for example an event file without an action name becomes `event-<name>`), and update its manifest in the same step.
