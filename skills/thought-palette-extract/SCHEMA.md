# Draft schema, rubric, color, relations, and tool model

This file defines everything needed to author a correct `draft.json` and understand what the assembler produces.

## 1. Flat draft format (`draft.json`)

Author this. It is intentionally shallow (2 levels) so cross-references cannot drift — the assembler wires the deep structure.

```jsonc
{
  "library": "once-espejo project analysis",   // storage_name; the library id is derived from it
  "library_id": "lib-once-espejo",              // optional; pin the library id so a rename keeps the same library
  "elements": [
    {
      "id": "ux-onboarding",                    // stable latin slug, unique, [a-z0-9-]; the assembler adds the library prefix
      "text": "First-run guide to create a library from the explorer",
      "storage_cat": "frontend"                 // NEUTRAL filing by source/subsystem, not by dimension
    }
  ],
  "palettes": [
    {
      "name": "Core value",                     // pal_name; the palette id is derived from it
      "id": "pal-core-value",                   // optional; pin the palette id so a rename keeps the same palette
      "kind": "value",                          // value | health | mixed | custom (stored in metadata)
      "metadata": {},                           // optional; free-form, merged with kind
      "cats": [
        {
          "name": "User experience",            // cat_name; the cat id is derived from it
          "id": "pcat-core-value-ux",           // optional; pin the cat id
          "base": 0,                            // cat_base, default 0
          "factor": 1,                          // cat_factor, default 1
          "color": "#4F86C6",                   // cat_color, #RRGGBB; see color guidance
          "group": "experience",               // optional semantic-group hint, stored in metadata (keyed by cat id)
          "elements": [
            { "ele": "ux-onboarding", "val": 3 }  // ele = element id above; val in -5..+5
          ]
        }
      ],
      "relations": [                            // optional; see section 5
        { "a": "ux-onboarding", "b": "api-auth", "ab": 3, "ba": 1, "kind": "depends", "note": "Onboarding needs sign-in" }
      ]
    }
  ]
}
```

Renaming a library, palette, or cat changes its derived id, so the tool treats it as a new one when merging — unless the draft pins the id.

### Ids the assembler derives

`slug(name)`: lowercase; keep `a-z0-9`; every other run of characters becomes `-`; trim leading and trailing `-`. When the name holds non-ASCII text (e.g. Chinese), append `-` plus the first 8 hex characters of the name's SHA-1; when the slug is empty, use only those 8 characters. The same name always yields the same id.

| Object | Id |
| --- | --- |
| Library | `library_id` if given, else `lib-<slug(library)>`; with `--base`, always the base library's `storage_id` |
| Storage cat | `scat-<slug(storage_cat)>`; protected `scat-u` (`未分類`), `scat-g` (`通用`); with `--base`, a cat whose name matches a base storage cat reuses its `cat_id` |
| Palette | `id` if given, else `pal-<slug(name)>` |
| Palette cat | `id` if given, else `pcat-<palette key>-<slug(name)>`, where the palette key is the palette id without its leading `pal-`; protected `pcat-<palette key>-u` and `-g` |
| Element | `<prefix>.<draft id>`, where the prefix is the library id without its leading `lib-`; a draft id that already carries the prefix is kept as is; with `--base`, a draft id that matches a base element id — exactly, with the prefix, or by the part after the first `.` when only one base element has that part — reuses that id |

Palettes and relations may reference an element by its draft id with or without the prefix.

### Rules the assembler enforces (see report)

- Every `elements[].id` is unique and non-empty. An element referenced by a palette but absent from `elements` is an **ERROR** (orphan reference).
- Two objects of the same kind resolving to the same id (e.g. cats `Backend` and `backend` in one palette, or two palettes `P` and `p`) is an **ERROR**; rename one or pin an explicit `id`.
- An element may appear in **multiple palettes**, but **at most once per palette** (duplicate within one palette is an ERROR — the tool would reject the second add).
- Named cats per palette (excluding protected cats) must be **≤ 21** (ERROR if over). **> 11** is a WARNING.
- `val` outside −5..+5, negative `base`, or an element that no palette references are **WARNINGs**.
- `color` must be `#RRGGBB` if present; anything else is an ERROR. Omit `color` to leave a cat neutral.
- Relation rules: see section 5.
- The assembler always injects the protected cats `未分類` and `通用` into storage and every palette. To place elements into them, name a cat `未分類` or `通用` in the draft — its `base`/`factor`/elements merge into the injected protected cat. Each palette **should normally include a `通用` cat** populated with cross-cutting elements (see section 4); an empty `通用` triggers a WARNING. Only use `未分類` deliberately (parked / undecided elements).

### `--base` (adding a perspective to an existing library)

- The base file must hold exactly one library (either file shape in section 6); otherwise ERROR.
- Reused elements must still be listed in the draft's `elements`, with their existing ids; a palette reference to an id not in `elements` is an orphan ERROR.
- The output keeps the base library's id and name; elements matching base elements reuse their ids and stay in their exact base storage cat (a different draft `storage_cat` is a WARNING), and the base text wins (a different draft `text` is a WARNING). A new element whose text equals a base element's text is a WARNING: reuse that id instead.
- A new palette whose id already exists in the base is a WARNING: merging would add its cats into that palette and keep that palette's metadata, adding only the relation pairs that palette lacks.
- Writing the output over the base file is an ERROR (the comparison follows links and ignores case on Windows).

### Output path

Without an explicit output path, the assembler writes `<library>.json` beside the draft (`<library>.perspective.json` with `--base`) and refuses (ERROR) when that file already exists. Pass an explicit path to overwrite deliberately.

## 2. Scoring rubric

Score consistently; the tool computes `cat total = cat_base + cat_factor × Σ(ele.val)`.

| Field | Meaning | Default | Guidance |
|---|---|---|---|
| `ele.val` | An element's benefit (+) or harm (−) | — | +1 basic feature / −1 minor flaw; +3 core selling point / −3 serious perf issue; +5 epic idea / −5 appalling design; **comment-type element = 0** (use comments sparingly). Stay within −5..+5. |
| `cat.factor` | How much this cat contributes to the whole | 1 | 0.x only if the cat's impact is negligible; > 1 only for outsized impact. |
| `cat.base` | Immediate effect of the cat existing at all | 0 | Keep 0 unless the cat is inherently very valuable or very bad. **Avoid negative `base`** — let `ele.val` carry the negative sign; the cat itself should not go negative unless the user specifically designs it that way. |

Negative-score column (tool-side): for each element `term = base + factor × val`; only `term < 0` terms sum into the cat's negative score. This is why a negative `base` double-counts across every element — another reason to avoid it.

The assembler report lists, under each palette, every scored cat's element count, total, and negative score, then the palette's total and negative total. The palette total adds up the scored cats' untruncated totals (`factor` weighs each cat's contribution to this whole) and truncates once at the end, the same way as the negative total; when a `factor` is not a whole number it can differ slightly from adding up the listed cat totals. Cat totals and negative scores use the tool's formulas; values are truncated toward zero; `未分類` is not scored and not listed. Use these numbers for the hand-off summary instead of computing them separately. The tool's statistics panel shows the cat totals, negative scores, and negative total, but not the palette total.

## 3. Color guidance (per cat `color`)

Each cat gets one original `#RRGGBB` color. The palette's ring chart (the tool's palette statistics chart) draws each cat as a circle in its color; the lines between the circles are aggregated from element relations (section 5). Future versions will do further score math and color mixing on that chart, so pick colors that carry meaning now.

- **Hue = semantic proximity.** Semantically close cats take **nearby hues** on the color wheel; distant concepts take distant hues. (E.g. "merchant operation UX" and "in-app store features" are close → similar hue; "user point accumulation" is farther → different hue.)
- **Spread evenly.** Across a palette's cats, distribute hues around the wheel so they stay visually distinguishable — avoid clustering everything into one region.
- **Lightness/saturation = importance.** The more vivid / important the cat, the brighter and more saturated its color. **Avoid near-white and near-black** (roughly keep L ≈ 35–70%, moderate-to-high saturation).
- **`通用` (common)** is fixed **pure white `#FFFFFF`** by the assembler — don't color it yourself.
- **`未分類` (uncategorized)** has **no** color (neutral theme). It is not scored, not charted.

Practical method: cluster cats into semantic groups, allocate each group a hue band around the wheel, then set lightness/saturation by importance within the allowed range.

## 4. The `通用` (common) cat — cross-cutting elements

`通用` is the hub node pinned at 12 o'clock on the ring chart, present in every palette. It holds **cross-cutting** elements: ones that evaluate the target *as a whole*, horizontally, rather than any single functional area. Do not leave it empty by default — most targets have whole-project properties worth scoring.

**Decision test** — put an element in `通用` when any of these holds:

- (a) it describes the project/design *overall*, not one functional block;
- (b) it would remain true even if any single named cat were removed;
- (c) you would otherwise be tempted to duplicate it into 3+ named cats.

**Primary content: documentation health.** Create **one element per document type that exists** — README, user manual / operation guide, architecture docs (arch/ADR), deployment SOP, project plan / proposal, design mocks, etc. Score each on completeness **and fit** (does it match the actual implementation?):

- Well-written, up-to-date doc → positive `val`.
- Doc exists but is poor or drifted from reality → negative `val`.
- Doc missing → **no element at all** (do not add a 0-score placeholder). Presence/absence then reads at a glance: what exists and is good, what exists and is bad, and what simply isn't there.

**Other candidates by palette kind:**

| Kind | Cross-cutting candidates |
|---|---|
| `value` | overall vision coherence (do all features serve one goal? any "why does this exist" features?), brand / experience consistency (UI style, copy tone, interaction logic across screens) |
| `health` | convention consistency (naming, error-handling patterns, directory structure, terminology aligned across code/docs/UI), developer experience (one-command build/lint/test, environment setup, CI, git hygiene), observability / logging, license & governance (LICENSE, contribution guide, roadmap) |
| any | security / privacy baseline (secret management, input-validation conventions) |

**Promotion rule:** if a cross-cutting concern is the *main axis* of the palette or the project (e.g. documentation health for a documentation tool), promote it to a named cat instead — `通用` holds what is important overall but not any palette's headline. Decide this **per palette**: the same storage element may sit in `通用` in one palette and in a promoted named cat in another, and may carry a different `val` in each, because placement and score belong to the palette's reference, not to the element.

**Scoring:** keep `通用`'s `factor` at 1 (and `base` at 0) unless the user asks otherwise. Its color is fixed pure white by the assembler.

## 5. Element relations

A relation links two elements **within one palette**: how important the two are to each other from that palette's perspective. Each palette owns its relations; the same pair may carry different weights in different palettes.

```jsonc
{ "a": "ux-onboarding", "b": "api-auth", "ab": 3, "ba": 1, "kind": "depends", "note": "Onboarding needs sign-in" }
```

| Field | Meaning |
| --- | --- |
| `a`, `b` | Element ids; both must be referenced by this palette |
| `ab` | Importance of a → b, integer 0..5 |
| `ba` | Importance of b → a, integer 0..5; the two ends of the line on the ring chart may have different widths |
| `kind` | Optional marker: `depends`, `conflicts`, or `reinforces`. It is a separate field of the relation record — never write it into an element's `text`. It does not change line width or any score |
| `note` | Optional one-sentence reason |

**Scoring:** 5 = one cannot stand without the other; 3 = clearly shapes the other; 1 = loosely related; 0 = no relation in that direction. Write only the relations that matter when reading the overview; completeness is not the goal.

**Cat-level lines are derived.** The tool sums element relations into the lines between cat circles automatically. Never write cat-level relations in the draft.

**Rules the assembler enforces:**

- ERROR: an end is not referenced by this palette; `a` equals `b`; the same pair appears twice (in either order); `ab` or `ba` is not an integer 0..5; both are 0; `kind` is not one of the three markers.
- WARNING: a palette has more relations than twice the number of elements it references.

**Where they go:** the palette's `metadata.relations` (each `a`/`b` resolved to the final element id), plus `metadata.relations_version: 1`. A palette without relations gets neither key. A library the tool has saved may hold a palette with an empty `relations` array, which means the same as having no relations. Write relations only in the palette's `relations` array; a draft that puts `relations` or `relations_version` into a palette's `metadata` gets a WARNING and those keys are dropped.

**Current tool behavior:** the tool keeps `metadata` as is when opening, saving, writing back, and exporting. Two operations change relations. Deleting an element removes every relation that points to it, in every palette. Merging into an existing palette with the same id through 自動識別與融合 adds the relation pairs that palette lacks (matched by pair, in either order) and leaves existing pairs unchanged; when the two sides have different `relations_version` values, relations are not merged. The tool draws relations but cannot edit them. A new perspective's palette is new and keeps its relations.

## 6. Tool data model (what the assembler outputs; for reference)

The assembler writes a library file — the same shape the tool exports and writes back. You never write this by hand.

```
{ version: 1, exportedAt: <ISO time>, libraries: Library[] }   // libraries holds one library
```

The tool also opens the older bare `Library[]` shape, but the assembler only writes the wrapped one.

```
Library      { storage_id, storage_name, storage_element: StorageCat[], paletas: Palette[] }
StorageCat   { cat_id, cat_name, cat_ele: StorageElement[] }        // element source of truth
StorageElement { ele_id, text }                                     // no score here
Palette      { pal_id, pal_name, metadata: {}, cats: PaletteCat[] }
PaletteCat   { cat_id, cat_name, cat_base, cat_factor, cat_color?, cat_ele: PaletteRef[] }
PaletteRef   { ele_id, val, index }                                 // references StorageElement.ele_id
```

Hidden constraints the assembler handles for you:

- **Ids decide identity.** Opening a file checks `storage_id` to tell whether the library is already open. Merging matches `storage_id`, `pal_id`, `cat_id`, and `ele_id`; names play no part. This is why the assembler derives stable ids (section 1).
- **Merging only adds.** The merge mode adds palettes, cats, and elements that are missing; existing ones win, so a merge never updates an existing element's `val`, a cat's `base` / `factor` / `color`, or a palette's metadata. The one exception is relations: an existing palette gains the relation pairs it lacks (section 5).
- **Protected cats must exist.** The app's delete/uncategorize logic requires a `未分類` cat; the assembler always injects `未分類` and `通用` into storage and every palette.
- `未分類` is never scored/charted. `通用` is pinned to 12 o'clock on the ring chart; other cats follow the palette's array order clockwise (so cat order in the draft matters for chart layout).
- **Palette metadata** holds `kind`, `cat_groups` (`group` hints keyed by cat id), `relations`, and `relations_version`. The tool reads `relations` and `relations_version`; it does not read `kind` or `cat_groups` and keeps them as they are.
- **Compatibility.** The tool only adds optional fields to this format, so files the assembler writes keep opening, saving, and writing back. When a `--base` library carries fields this document does not list, the assembler ignores them and the tool keeps them when merging.
