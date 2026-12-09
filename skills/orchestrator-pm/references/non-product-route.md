# Non-product Route

Steps for editing a non-product managed object directly. Default steps run unless their skip condition applies. Record each stage change in the run; canonical status changes go through `staging/` (section 7).

## 1. Requirements comparison (default)

- Decompose the request; `explain` may be used. Compare it with the managed object's current content and with any decomposition the library keeps. List conflicts and design suggestions, and restate the request.
- Write `requirements-comparison.md` at the run root from [../assets/requirements-comparison.template.md](../assets/requirements-comparison.template.md). Number every item; the conflict and design tables carry a user column.
- Write it for a user who has not opened the sources. Every requirement, element, conflict, suggestion, and question states its content in plain words; the current-rule column says what the text says, not only where it is. Every requirement, direction, and design suggestion names its source after its content, such as the user's words, a handoff item number, or a section number; one with no source is marked as the PM's proposal. A source follows the content, never replaces it. Use the words of the sources, the user, or everyday speech; do not coin labels. A question says what is being asked and what each answer would change.
- Before listing a question, drop what the PM can decide itself per `need-ask-user-guide`. What the managed object should already require is written as a direction, not asked. A comparison with no questions is fine.
- For a design the user proposes, check it against the existing rules first and give only the smallest mechanism that achieves the stated effect. The user's examples are not listed as new items.
- Supporting evidence from other workspaces is optional and goes to `findings/`; project content stays in the run.
- The file name, the fixed title, and when to write it follow section 9.
- May skip: a small edit to a single target with a clear request.

## 2. Settle with the user

- Record each round of the user's replies as a dated reply section. Never rewrite an earlier answer.
- Write change decisions only after every open item is settled.

## 3. Change decisions

- One document per target under `changes/`, from [../assets/change-decision.template.md](../assets/change-decision.template.md). Each change row cites the requirements-comparison item it carries out, or the user's original request when section 1 is skipped.
- `changes/_index.md` lists batches, dependencies, a manager-impact summary, and any question that comes up while writing the decisions.

## 4. Edit

- Edit after the user reviews the settled requirements comparison and instructs the edit; when section 1 is skipped, after the user's instruction. Follow the managed object's own authoring rules, such as version and timestamp updates.
- After the edit and before review, the PM checks the edit row by row once against the settled requirements comparison, or the user's original request when section 1 is skipped. This self-check does not replace section 5.
- The item enters `in-delivery`.

## 5. Review (default)

- Dispatch reviewers that follow `code-review`, grouped by target and run in parallel where possible. Basis order: the user's settled answers, then library decisions, then the change decisions. The fixed point is the state before the edit.
- Triage every finding into `reviews/_triage.md` from [../assets/review-triage.template.md](../assets/review-triage.template.md): adopt, adopt in part, or reject with the basis for a false positive. Reviewers lack context, so never adopt a finding unchecked.
- Discuss findings that need the user before fixing. Re-check only what the fix touched, until no new findings remain.
- A low-severity wording fix within a settled direction may skip the re-check; record it in the triage.
- A necessary edit outside the original scope gets an added change decision. Annotate a superseded design in the older change decision instead of rewriting it.
- May skip: the user declines review, or the edit only changes wording.

## 6. Completion

The review in section 5 checks the diff; the user does not review the diff. The user's judgment comes before the edit, on the requirements comparison. When the review passes, or when section 5's skip applies, report to the user what changed and what the review found, or that the review was skipped and why; the item enters `verifying`.

## 7. Manager impact

- First run the closing evaluation per run-lifecycle § Conclude step 1, so the effort-ledger draft joins this check.
- Draft every canonical update into `staging/`: the change decisions' manager impact, and status and milestone proposals through `pm-status-review`. When the library keeps a decomposition of the managed object, re-decompose the edited parts from the new text and include it.
- The user checks the draft once; then apply it.

## 8. Commit and close

- Commit only when the user asks: the managed object and canonical manager files in separate commits unless the user says otherwise. Never push unless asked.
- Close the run per run-lifecycle, or split off a topic into a new run.

## 9. Requirements comparison and progress summary

These two documents also serve factory and helper runs for non-implementation tasks that change something that already exists, such as a skill, a document, or a rule set. There the orchestrator follows sections 1, 2, and this section inside its own run; the PM-only parts (status changes, `findings/`, manager impact) do not apply.

- **Requirements comparison** — `requirements-comparison.md` at the run root, titled exactly "<Topic>: requirements and comparison" ("<主題>：需求與對照" when written in Traditional Chinese); never rename or retitle it. It previews, at the level of meaning, what will change and what conflicts, and it is the user's basis for judging the change. Write it before the first edit without waiting to be asked, unless section 1's skip applies; then the user's original request is the basis. Make the first change only after every open item is settled and the user instructs it. When the user adds or changes a requirement midway, add a reply round and update the affected rows in the same file.
- **Progress summary** — `progress-summary.md` at the run root, titled exactly "<Topic>: progress summary" ("<主題>：進度總覽"), from [../assets/progress-summary.template.md](../assets/progress-summary.template.md). It is a management report: one row per change, pointing to its requirements-comparison row, with a one-line description and the current stage. It holds no current or proposed text, and it is never a basis for judging a change or a gate. Write or update it only when the user asks about status: progress, the current state, how far the work is, or what remains.
- **Telling them apart** — users often use loose names for these. A request about content (what will change, the conflicts, whether it is right, show it before editing), or a loose name such as "change table", "comparison table", or "summary table", means the requirements comparison. A request about status means the progress summary. When it is unclear: before any edit, give the requirements comparison; once editing has begun, give the progress summary with the path of the requirements comparison. Name the document's fixed title in the first sentence of the message that hands it over.
