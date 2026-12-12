---
name: project-art-assets
description: >-
  The asset route for planning, producing and managing art assets a product
  uses: completing hand-drawn art, building asset sets and parts libraries,
  idle-plus-event animations, previews for the team, and the asset library,
  with each project's techniques and specifications kept in its own .art/
  knowledge base. Use when the main output of the work is art the product
  uses. Not for code that puts the assets into the app, or a single
  throwaway image nobody will maintain.
disable-model-invocation: true
metadata:
  author: Claude Code Opus 5.5
  version: "1.0"
  last_updated: "2026-12-12T11:40:56"
extends: orchestrator-factory, orchestrator-helper
---

# project-art-assets

How an orchestrator runs art asset work for a product: what the asset must do in the app, how it is produced and judged, how it is animated, and how the finished set is delivered and kept. A factory loads this as its **asset route** in place of the opsx route; a helper loads it for small asset jobs and takes only the stages it needs.

Use it when the main output of the work is art the product uses: illustrations, a mascot and its expressions, parts for assembling them, idle and event animations, or the asset library itself. Code that puts the assets into the app is project implementation and goes through opsx separately.

## The skill and the project's knowledge base

The skill holds the method and no project information. Everything specific to one project lives in the project's `.art/` folder, starting with `.art/PROJECT.md`: the product's display specifications, canvas and output sizes, style rules, the generator partner, the registry of asset sets, the techniques built and judged in this project with their parameters, and the approaches it rejected.

- Read `.art/PROJECT.md` before planning. The plan takes its specifications from there.
- A project with no `.art/` gets an initialization proposal first; the folder is created only after the user approves it.
- A technique built and judged, an approach rejected, a specification settled: each is written back to `.art/` in the run that learned it.

Techniques meant to fit any project, each stating how many projects validated it, are in the skill's supporting files [06a](references/06a-scene-techniques.md) and [07a](references/07a-character-techniques.md); what one project built and settled stays in its `.art/`.

Layout, initialization, the technique entry format and which techniques belong in the skill: [12](references/12-project-knowledge-base.md). Skeleton: [assets/art-skeleton/](assets/art-skeleton/).

## Roles

- **Host** — the orchestrator. Plans, cuts, cleans, aligns, assembles, animates by moving existing parts, judges every image, writes the records. The host never draws new content.
- **Generator** — a partner agent with image generation. Everything that adds drawn content, and every new colour design (palette, coloured units), goes to it. The host may apply an approved colour to parts at render time; that adds no new design.
- **Cold reader** — a fresh read-only agent that has not seen the plan. It describes what each animation shows.
- **Design reviewer** — a fresh read-only agent that judges the finished set against the plan.

Creative decisions belong to the host: design, judge, then deliver one answer. Option menus go back to nobody.

## The asset route

Each stage ends on its completion criterion. Stages a job does not need are skipped and named as skipped in the plan.

| # | Stage | Done when | Reference |
| --- | --- | --- | --- |
| 1 | **Plan** | `.art/PROJECT.md` was read (or its initialization approved); the asset plan states the app role, the unit list, the route (scene or character), the stages kept, gates and allowed writes; the user approved it | [01](references/01-planning.md), [00](references/00-asset-route.md), [12](references/12-project-knowledge-base.md) |
| 2 | **Read the source** | Every cell or element is classified (finished unit, part, base, reference) and its identity confirmed where it drives motion | [01](references/01-planning.md) |
| 3 | **Sample** | For still assets one unit, for animation a group covering the set's range of moods, went through the whole chain into the planned path, and the user confirmed the direction on their phone | [01](references/01-planning.md) |
| 4 | **Produce** | Every unit has every variant, each judged and recorded | [02](references/02-roles-and-judging.md), [03](references/03-static-assets.md), [11](references/11-generator-partner.md) |
| 5 | **Layers or parts** | Every element that moves exists as its own layer or part with pivot and provenance | [04](references/04-layers-and-parts.md) |
| 6 | **Animate** | Every unit has an idle loop and its events (or a stated idle-only decision), in every variant | [05](references/05-animation-design.md), [06](references/06-scene-method.md) and [06a](references/06a-scene-techniques.md), or [07](references/07-character-method.md) and [07a](references/07a-character-techniques.md); the project's catalogue |
| 7 | **Verify** | Numeric checks pass for every clip; every event passed a cold read; the design review is judged item by item | [08](references/08-verification.md) |
| 8 | **Deliver the preview** | The set folder, preview page, portable page and phone files are ready; the review report is with the user | [09](references/09-delivery-to-the-app.md) |
| 9 | **Promote** | The user approved the set as final and it moved to its version-controlled place; the set registry in `.art/PROJECT.md` is updated | [10](references/10-asset-management.md) |

**User gates:** plan approval (1), including the `.art/` initialization when the project has none; sample direction (3); each unit's direction when the user asks for per-unit review; the review report (8); promotion (9). Everything else — judging each image, numeric checks, cold reads, the set check — the host settles alone and reports.

## Rules that hold in every stage

- **One unit, every variant.** When the set has line and colour versions, every unit has both, with identical framing and identical motion.
- **Only what the source art has.** Animation moves, turns, scales, fades and swaps existing drawn parts; new elements come only through the generator and the plan.
- **An event is a new cause.** An event that is the idle made bigger is cut; a calm unit may have the idle only. Event force matches the unit's mood.
- **Measure before rejecting.** A rejection for a missing detail follows a full-size zoom; a rejection for position or size follows a measurement written into the record.
- **Phone first.** Unless the user says they are at a desktop, every preview at a gate also goes out as GIF or PNG files, sent, not linked.
- **Records live in the run; the asset folder holds finished files and their specification; what the project learned goes to `.art/`.**

## Files this route uses

| File | Holds |
| --- | --- |
| `.art/PROJECT.md` and the rest of `.art/` | The project's knowledge base ([12](references/12-project-knowledge-base.md)) |
| `_plan.md` (a helper: its context file) | The asset plan: stage list, unit table, gates, allowed writes ([template](templates/asset-plan.md)) |
| `_judging.md` | Every judged image or clip: pass or return, measured reason ([template](templates/judging-record.md)) |
| `work/requests/NN-*.md` | Generator requests ([template](templates/generator-request.md)) |
| generator outputs | Run root, prefixed with the generator's handle from the run's agent roster |
| `deliverables/` | Review reports and other files for the user, per deliverables-guide |
| `_skill-notes.md` | Per skill-feedback-notes, when the run profiles skills or builds a technique worth handing to this skill ([12](references/12-project-knowledge-base.md#skill-techniques-and-project-techniques)) |

Scripts for cutting, aligning, frame sheets, chain checks, set checks, phone files and the portable page: [scripts/README.md](scripts/README.md). They need Python with Pillow and numpy. The set manifest follows [templates/manifest.schema.json](templates/manifest.schema.json).
