# 00 — The asset route

The full definition behind the route table in `SKILL.md`. A factory states these items for any non-project route; this chapter fills them for art assets.

## When this route applies

| Situation | Route |
| --- | --- |
| The main output is art the product uses: illustrations, a character and its expressions, parts, animations, the asset library | This route |
| The work also changes app code to show the assets | This route for the assets; the code change is a separate opsx change that consumes the delivered set |
| One quick image job (complete one drawing, recolour one asset) | A helper with this route cut down: read → generate → judge → file |
| A single throwaway image nobody will maintain | Not this route |

## Choose the animation path at planning

| Path | Source | Motion comes from | Techniques |
| --- | --- | --- | --- |
| **Scene** | One merged illustration, no layers | Separating layers, then moving, sweeping light, looping effects | [06](06-scene-method.md), [06a](06a-scene-techniques.md) |
| **Character** | A character drawn as separate parts (or parts the generator draws) | Assembling parts on a rig and posing them per frame | [07](07-character-method.md), [07a](07a-character-techniques.md) |

A scene whose figures need jointed motion (running limbs) switches those figures to the character path: the generator draws the limbs as parts.

## Stages

| # | Stage | Enter when | Produces | Gate |
| --- | --- | --- | --- | --- |
| 1 | Plan | The request names the assets | `.art/PROJECT.md` read, or an initialization proposal ([12](12-project-knowledge-base.md)); asset plan: app role, units, path, stages kept, gates, allowed writes, deliverables | **User approves** (with the `.art/` initialization when there is one) |
| 2 | Read the source | Plan approved | Reading notes: what is visible vs inferred, per-cell classification, open questions, object identities | Host; questions to the user only when an identity changes the motion logic |
| 3 | Sample | Reading done | One unit through the whole chain, filed at its planned path, phone file sent | **User confirms direction** |
| 4 | Produce | Direction confirmed | Every unit in every variant; `_judging.md` complete | Host judges each image |
| 5 | Layers or parts | Units final, motion needs moving elements | Layers or a parts library with pivots and provenance | Host |
| 6 | Animate | Layers or parts ready | Idle and events per unit and variant; a one-line intent per event | Host; per-unit direction from the user if requested |
| 7 | Verify | All clips rendered | Render evidence, cold-read records, design review and its item-by-item judgement | Host |
| 8 | Deliver the preview | Verification complete | Set folder, preview page, portable page, phone files, review report | **User reviews** |
| 9 | Promote | User approves the set as final | Set in its version-controlled place; set registry in `.art/PROJECT.md` updated | **User approves the move** |

A stage left out of the plan stays out; a stage added later goes into the plan first.

- **No source art yet:** the generator paints the first version from the plan's brief. Stage 2 then reads that first version, and judging compares it with the brief (subject, mood, framing, palette) instead of with an input drawing.
- **One unit only:** the sample is that unit at draft level; the proposal, preview and final rounds ([01](01-planning.md)) are its checkpoints.

## Workers

| Worker | Does | Gets | Never |
| --- | --- | --- | --- |
| Generator | Draws missing content, completes faces and symbols, colours, draws parts | A request file per batch: inputs, what to add, colours, output names | Writes outside the run root; decides acceptance |
| Cold reader | Describes each clip from frame sheets | Sheets and a neutral prompt ([template](../templates/cold-read-prompt.md)) | Sees the plan or the intended meaning |
| Design reviewer | Judges the whole set against the plan | The plan, frame sheets, the review request ([template](../templates/design-review-request.md)) | Edits files; sees the host's conclusions |

The host does all processing that draws nothing new: cutting, background removal, alignment, assembly, rigging, rendering, packaging.

## Allowed writes

- The run directory: records, `work/`, generator outputs at the run root, `deliverables/`.
- The project's `.art/` knowledge base ([12](12-project-knowledge-base.md)): once it exists, or after the user approves its initialization.
- The informal asset area: the folder for unfinished assets that version control ignores, one folder per set, at the place the Locations table of `.art/PROJECT.md` records ([10](10-asset-management.md)). When the project has none, the plan proposes one and the user approves it with the plan. Check that the path is ignored before the first write.
- The version-controlled asset location: only at stage 9, after the user approves. The plan names it. When it is inside an app repository, the move belongs to the opsx change that makes the app use the set, not to this route.
- Read-only lookups in app code are allowed when the plan needs facts from it (display size, placement).

## Deliverables

The asset set itself lives in the informal asset area, not in the run's `deliverables/`; `deliverables/` holds the reports and other files handed to the user.

- The asset set folder ([10](10-asset-management.md)): finished files, their specification, `manifest.json` and a preview, in the layout `.art/PROJECT.md` records (the suggested layout when it records none).
- Phone files (GIF or PNG) at each gate where the user looks.
- A portable preview page for sharing with the team ([09](09-delivery-to-the-app.md)).
- A review report with the host's decision on each finding ([template](../templates/review-report.md)).

## How a factory uses this route

- Classify the work at the start: art assets → non-project route → this route.
- Order of the first gate: factory Discuss and Converge → the asset plan written as `_plan.md` → the plan review when the user accepts the plan route (it checks allowed writes and output locations) → the user approves the plan. That approval is stage 1's gate; the review does not replace it.
- Factory run controls stay: status, memory of user decisions, effort, skill notes, deliverables. The generator is called through its non-interactive mode ([11](11-generator-partner.md)); a shared discussion room under peer-agent-coordination is used only when the user enables it or the approved plan names it.
- opsx stages (propose, apply, sync, archive) are not created for asset work.

## How a helper uses this route

Take only the stages the job needs, state them in the helper's context file, and keep the gates that remain (at minimum: the user sees the result before it is filed as final).

## Library state across runs

This route sets the rules for storage, naming, versions and promotion ([10](10-asset-management.md)). Each run keeps the set registry in `.art/PROJECT.md` current for the sets it touched; deciding what to work on next across runs belongs to whoever manages the project's status, not to a single run.
