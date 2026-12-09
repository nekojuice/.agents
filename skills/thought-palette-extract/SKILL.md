---
name: thought-palette-extract
description: Analyze a project (or article / plan) and distill its design into scored, categorized elements and element relations, then emit a library file that opens directly in the Thought Palette (once-espejo) tool. Use when the user wants a first extraction of a project's core value, architectural health, or any other dimension into a quantifiable overview of libraries (storage), palettes, categories (cat), and scored elements (ele), or wants to add a new perspective (a new palette) of the same project to an existing library. Not for editing an existing library's content or scores — that happens in the tool.
disable-model-invocation: false
metadata:
  author: Codex GPT-5, Claude Code Opus 5.5
  version: "1.2"
  last_updated: "2026-12-09T16:50:42"
---

# Thought Palette Extract

Distill a target (a code project by default, but also an article, plan, or spec) into **elements** — small units of design — grouped into **categories (cat)**, scored, and linked by **relations**, so the user gets a quantifiable, at-a-glance view of the whole. The deliverable is a long-lived library file, `<library>.json`, that opens directly in the Thought Palette (once-espejo) tool and is then maintained there.

You do **not** hand-write the tool's nested JSON. You author a **flat draft** (`draft.json`) and run the bundled **assembler script** (`scripts/assemble.mjs`, Node.js) that compiles it into the library file, deriving stable ids, wiring all cross-references, injecting protected cats, and validating the result. This keeps your reasoning flat and makes the output reliable.

Read [SCHEMA.md](SCHEMA.md) fully before authoring — it defines the flat draft format, the id rules, the scoring rubric, the color guidance, element relations, and the tool's data model and hidden constraints.

## When to use

Use this skill in exactly two cases:

1. **First extraction** — the project has no library yet.
2. **New perspective** — the same project already has a library, and the user wants a different analysis direction added as a new palette.

Do not re-run it to revise an existing library. Edits to element text, scores, and cats happen in the tool, and the tool saves them back to the library file. Merging a re-run into an existing library only adds what is missing; it never updates existing scores (see section 6 of [SCHEMA.md](SCHEMA.md)). Relations cannot be revised either: the tool draws them on each palette's ring chart but offers no way to edit them, and merging into an existing palette only adds the relation pairs that palette lacks, never changing an existing pair's values, so re-running this skill cannot revise existing relations.

## Core mapping

| Concept | Tool object |
|---|---|
| One analysed project, holding **all** elements | a single **library** (`Library` / storage) |
| One extraction direction (core value, architectural health, mixed, …) | one **palette** (盤) |
| A category grouping semantically-close elements | one **cat** (`PaletteCat`) |
| A cat's importance / immediate effect | `cat_factor` / `cat_base` |
| An element's benefit or harm | `ele.val` |
| How two elements of one palette matter to each other | a relation in the palette's `metadata.relations` |

Every palette references elements from the **same** library. Storage is the single source of truth for element text; palettes reference elements by id and add per-palette scores and relations.

## Process

When the user or the delegating agent has already named the direction(s), ask the step 2 and step 3 questions that remain — how to split the palettes, their names, the output location — alongside step 1 when the host allows it: when the host can run step 1 in a background sub-agent (for example a background `Explore`), start it and ask right away; when it cannot, ask first, then investigate.

### 1. Understand the target

If the target is a code project, **read documentation first** — `README`, `docs/`, and any `openspec` / `opsx` specs — to grasp intent and structure. If docs are missing or incomplete, read the necessary source code (entry points, models, stores, core modules) until you genuinely understand the whole. Do not score from a shallow skim; a wrong element is worse than a missing one.

Use the `Explore` subagent for broad codebase sweeps when the project is large.

### 2. Ask which directions to extract

Ask the user which extraction direction(s) to use — one palette per direction. Ask in plain text in the conversation. Confirm how the palettes are split and what they are called at the same time. Allow multiple selections, let the user write their own direction, or discuss to converge on the best fit.

- **Default-selected: Core value** (`kind: value`) — extract the *value itself*, not code tidiness. E.g. for a loyalty-points coupon app: user experience, features, merchant operation, maintainability — *service & usage* value. For a game design doc: art, audio, core loop, UI/UX — *concept & design* value.
- Architectural health & feature completeness (`kind: health`) — an engineering-oriented view: layering cleanliness, over-abstraction, front/back and API integration, dead/deprecated methods left uncleaned, unfinished features. Categorize by architectural layer and major feature; **do not over-fragment**.
- Mixed (`kind: mixed`) — value and engineering in one palette, for small targets or a single overview.
- Future dimensions the user may request: reliability, test coverage, etc. (`kind: custom`).

For a new perspective, the direction must differ from the palettes the library already has.

### 3. Decide output location

- **First extraction:** put the library file where the user describes; if unclear, ask. A reasonable default is a folder inside the target project, e.g. `.thought-palette/<library>.json`, with `draft.json` beside it.
- **New perspective:** ask the user for the path of the existing library file — the one the tool saves to. First have the user bring that file up to date: save every tab with Ctrl+S, and click any 檔案未同步 marker on the library until it clears; if the library is not linked to a file, use **另存新檔…** to write one. Write the new perspective to a **separate** file; never overwrite the existing library file.

### 4. Author the flat draft

Write `draft.json` following [SCHEMA.md](SCHEMA.md):

- Write each element's `text` **once** in `elements`, with a stable latin-slug `id` and a neutral `storage_cat` (file by **source / subsystem** — e.g. `frontend`, `backend`, `docs`, `tests`, or a module name — *not* by analytical dimension). The assembler adds the library prefix to ids; you write short slugs.
- Under each palette's cats, reference elements by `ele` + `val` only.
- Merge semantically-close elements into the same cat. Aim for **5 / 7 / 9** cats per palette; keep it **under 11** to avoid fatigue, and **never exceed 21**.
- Score with the rubric in [SCHEMA.md](SCHEMA.md): `val` in −5..+5, `factor` default 1, `base` default 0 (avoid negative `base` — let `ele.val` carry the negative sign).
- **Populate each palette's `通用` (common) cat** with cross-cutting elements — ones that evaluate the target as a whole rather than one functional area. The primary content is **documentation health**: one element per existing document type (README, manuals, arch docs, deployment SOP, plans, design mocks), scored positive if well-written, negative if poor or drifted; a missing doc gets **no element**. See section 4 of [SCHEMA.md](SCHEMA.md) for the decision test, per-kind candidates, and the promotion rule. Keep `通用`'s `factor` at 1.
- Assign each cat a `color` per the color guidance in [SCHEMA.md](SCHEMA.md).
- **Add relations** to each palette: only the links that matter when reading the overview. Give both directions an importance 0..5 (`ab`, `ba`); put an optional `depends` / `conflicts` / `reinforces` marker in the relation's `kind` field — never in an element's `text`. Do not write cat-level relations; the tool derives them. See section 5 of [SCHEMA.md](SCHEMA.md).
- **New perspective:** read the existing library file first. Reuse its element ids for content it already has — still list each reused element in `elements`, with its existing id — and its storage cat names; create elements only for genuinely new content. Give the new palette a name (or `id`) distinct from the existing palettes.

### 5. Assemble and validate

Run the bundled assembler with Node.js:

```sh
node scripts/assemble.mjs <draft.json> [output.json]                                   # first extraction
node scripts/assemble.mjs <draft.json> [output.json] --base <existing-library.json>    # new perspective
```

Without `output.json`, it writes `<library>.json` beside the draft (`<library>.perspective.json` with `--base`), and refuses when that file already exists — it may be the library file the tool writes back to. Pass an explicit `output.json` only when overwriting is really intended. If Node.js is unavailable, tell the user it is required.

The script derives all ids and `index` fields, injects the protected cats (`未分類`, `通用`), writes the library file, and prints a validation report. **Read the report** — resolve any ERROR (orphan `ele` references, two names resolving to the same id, cat count over 21, duplicate ids, invalid color, invalid relations, output over the `--base` file) before handing off. Address WARNINGs (cat count over 11, `val` outside −5..+5, negative `base`, unreferenced elements, empty `通用` cat, too many relations, `--base` mismatches) with judgment — an empty-`通用` warning usually means you skipped cross-cutting elements such as documentation health; go back and add them unless the palette deliberately excludes them.

### 6. Hand off

Tell the user the output path and a short summary (library, palettes, cat counts, relation counts, notable scores from the assembler report), then how to bring it into the tool. Both commands below are in the **檔案** menu — the title bar menu in the web build, the native menu in the Electron build — and in the tool's command palette (命令選擇區, Ctrl+Shift+P or F1) as **檔案: 開啟檔案…** and **檔案: 合併檔案到庫…**.

- **First extraction:** in the tool, choose **開啟檔案…** (Ctrl+O) or drag the file into the window. A file holding one library becomes linked to it: later edits in the tool, saved with Ctrl+S, are written back to the same file.
- **New perspective:** in the tool, choose **合併檔案到庫…**, select the perspective file, tick every item in it, and pick the mode **自動識別與融合**. Do not keep the dialog's default **自動識別與覆蓋**: it replaces each ticked storage cat wholesale, dropping elements the old palettes still use. Merging only adds missing palettes, cats, and elements and keeps existing scores; if that library is linked to a file, the file is updated too. Do not open the perspective file with 開啟檔案…: it carries the same library id, so the tool asks whether to switch, replace, or open it as a new library, and replacing would overwrite the existing library.
- The tool draws relations as lines between the cats on each palette's ring chart, their thickness following the aggregated weight.

**Optional — direct delivery over MCP.** When the user runs the Electron build and the agent is connected to its MCP server, you may call `importJson` with `mode: "merge"`, `libraries` set to the output file's `libraries`, and `selection: {}` instead. The empty `selection` object limits the import to the items in the file; without it, the call saves every library's unsaved edits, closes all tabs, and writes back every linked file. A new library id adds a new library, which is not linked to any file — tell the user to use **另存新檔…** if they want it linked. An existing library id is merged, and if that library is linked, its file is updated. File delivery stays the default.
