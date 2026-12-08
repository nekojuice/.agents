---
name: opsx-propose-guide
description: Authoring discipline for the commanding agent who runs the opsx (OpenSpec) propose flow and packages change tasks for delegation. Use when you are the decision-making hub that, after aligning with the user, produces opsx change task packages to hand off to other models or sessions. Covers change scoping to one cohesive unit of work, series naming with numbering, dependency ordering, cold-start self-containment, disclosing agent-made assumptions allocated per change in a series, laying down a verification skeleton, and a pre-handoff checklist. Works alongside openspec-propose, which handles the mechanical CLI steps.
disable-model-invocation: false
metadata:
  author: Cursor Grok 4.5, Codex GPT-5, Claude Code Opus 5.5
  version: "1.8"
  last_updated: "2026-12-08T19:22:59"
extends: openspec-propose
---

# opsx-propose-guide

Authoring discipline for the **commanding agent** — the hub that discusses and finalizes decisions with the user, then, when the work should go through the opsx flow, produces the change task packages. Those packages are usually delegated to **other models or sessions** for implementation, enabling parallel collaboration.

Continue to use `openspec-propose` for the mechanical steps (running the CLI, generating `proposal.md` / `design.md` / `tasks.md`). This guide only constrains *how you scope, name, order, and disclose* so that a downstream implementer with **none of this conversation's context** can execute correctly.

## When to use

- You have finished aligning with the user and decided the work will go through opsx.
- You are about to create one or more change task packages that another session will implement.

Apply this guide alongside `openspec-propose`, throughout package creation and again before you hand off.

## 1. Change scoping — one cohesive unit of work

Scope each change as **one cohesive, self-contained unit of work** — sized so it can be reviewed and reverted as a whole. Tasks are the small implementation steps inside the change; the change is the deliverable.

The scoping question is always: **does this change, as a whole, form one coherent unit of work?**

- **Split** when a change mixes unrelated concerns, spans layers that would review better separately, or is too large to reason about as a single unit.
- **Merge / keep together** when a piece is too small to stand alone, or is meaningless without its sibling work.

Scripts that change a production environment (e.g. database change scripts) are deliverables of the change: the tasks place them inside the project, following the project's precedent, and deliver them with the code, never in a workflow's working folder (e.g. an orchestrator's run folder). Who writes such a script and where it lives are separate questions.

**Do not write anything about committing into the change documents, and do not perform commits as part of producing the package.** Whether and when to commit is entirely the user's decision and lies outside the scope of the task package. The "unit of work" framing above is only a sizing guide for you — it must never appear in the change as an instruction or action.

## 2. Naming & numbering

Format for ordered or same-series changes:

```
<series>-<NN>-<subtitle>
```

- `series` — the series code: the backbone name shared by the changes that make up one feature line (e.g. `user-api`).
- `NN` — a **two-digit** sequence number (`01`, `02`, …). Two digits keeps ordering stable past nine changes.
- `subtitle` — the specific work of this change (e.g. `fix-auth-bugs`).

Example: `user-api-01-fix-auth-bugs`.

Rules:

- **Number** a change when it belongs to a series or has an ordering relative to siblings.
- **Do not number** a standalone change with no follow-ups — use a plain kebab-case name (e.g. `add-user-auth`).

## 3. Dependency & ordering

Order and dependencies are expressed **in text, inside the change documents** — the implementer must not need to infer them.

- **Within a change:** when tasks form a chained sequence, state the required order explicitly in `tasks.md` (which step must precede which, and why).
- **Across changes:** describe cross-change dependencies in prose at a fixed spot in `proposal.md` (e.g. a `Depends on:` line naming the prerequisite change and stating it must be merged first). Cross-change dependencies are captured as text, not as tooling metadata.

### Cross-repo contracts

When a change touches a contract value shared across repositories (an interface shape, a constant, a message format), state in `design.md` the **single source** — which side and which definition is authoritative — and **how consistency is verified**, and add that verification to the skeleton (section 5). The change on the other side references that source instead of hard-coding its own copy.

## 4. Assumption disclosure (dual-track — both required)

Boundary conditions and assumptions are decided by **you (the agent) in the moment**, and may be **overridden or changed by the user in the moment**. They are fluid, not final. Every assumption you settled on the user's behalf must be disclosed on **both** of these tracks:

1. **In-document, fixed section** — record the assumptions you decided in a fixed section of `proposal.md` (e.g. `## Assumptions & Decisions Made`), so a cold-start implementer sees them. Frame them as decisions that may still be changed.
2. **In-conversation report** — after building the package, list to the user, as bullet points, exactly which boundary conditions you finalized on their behalf, so they can override any of them on the spot.

Neither track may be skipped. The document keeps the implementer aligned; the conversation report gives the user the chance to change course.

When the user specifies the value of something, that value is its entire content: do not keep other existing defaults there on your own. Not keeping them is a decision made on the user's behalf; disclose it on both tracks.

### Per-change allocation (series)

A pre-propose discussion worksheet is **input for allocation**, not content to paste. When packaging one or more changes:

- **Settled only** — write only decisions already closed. Do not put open / TBD / "needs resolution" rows into Assumptions as implementer instructions.
- **This change only** — each package's Assumptions (and its conversation report) include only rows that **this change implements**. Do not paste the full worksheet into any one change.
- **One owner** — map each settled row to the change that owns the work (same series numbering as section 2). Prefer a single owning change; if a later change needs the same decision, **reference** the earlier change instead of duplicating the full text.
- **Deferred** — if a settled-or-open row belongs to a future sibling, name that change (e.g. "deferred to `alert-03-retention-policy`") and omit the detail from this package until that change is proposed.

## Amendments

An amendment revises a change after apply and before archive. When to amend an existing change versus open a new one, and which human gates apply, are defined in `orchestrator-factory` `### Amendment rounds`; do not redefine them here. When you author an amendment:

- **Annotate it in the change documents** — mark the round number, reason, and date, and put the appended tasks in their own section of `tasks.md`, so the implementer can tell amended work from the original.
- **Name the superseded behavior** — when the amendment changes existing behavior, state which behavior it replaces. This is the only boundary within which the implementer may rewrite or delete existing assertions (`opsx-apply-guide`, `## Amendment rounds`).
- **Same disciplines apply** — the appended tasks get a verification skeleton (section 5) and dual-track assumption disclosure (section 4).
- **Large-scale amendments** — mark the amendment as large-scale when it replaces most of a feature's behavior, or when the old tests can no longer map one-to-one onto the new behavior (in factory mode the orchestrator marks it; otherwise you do, as the commanding agent writing it), and require the implementer to list in `tasks.md` every rewritten or deleted test with the old behavior it covered.

## 5. Verification skeleton

Lay down, in `tasks.md`, a skeleton of how the change should be verified so the implementer knows what "done" looks like:

- For work that warrants tests, state the **unit-test intent** (test-first): what behavior should be covered.
- For work that only needs checking rather than testing, state **what should be checked**.
- Mark any end-to-end / browser-driven verification as **E2E** — never something the implementing session drives itself. A coordinating workflow may send it to a dedicated E2E reviewer first (`opsx-apply-guide` section 3); what remains goes to the developer.
- Write E2E items at the level `opsx-apply-guide` section 4 sets, grouped by screen, and only where human judgment is needed — not what unit tests or hard checks already cover (`need-ask-user-guide`). That section is the canonical rule and holds the placeholder contrast.
- **Safety boundary** — no step may run a command that prints secret values; to check that a secret exists, list only the file name. No step may call a paid external service. If verification genuinely needs a real paid service, mark it as such and note the cost and side effects; an E2E reviewer may call only paid endpoints the project's rules or the user listed in advance, and everything else is human acceptance, so mark a check that needs an unlisted paid endpoint as human acceptance, not as E2E pending approval (full rule: `e2e-review` Boundaries).

This is only a skeleton. The final, concrete verification list is produced by the implementing session (it may differ from what was foreseen here) and confirmed with the user then. Do not turn the skeleton into a rigid script.

## Example identifiers in requested docs

When a package asks for documentation, a README, or examples, require identifiers in those examples — accounts, hosts, organizations, products, and the like — to be anonymous fictional names or placeholders. The tool's own name and the project's own name are exempt. Tasks must not instruct the implementer to use real external names.

## 6. Pre-handoff checklist

Because the package will be implemented by a session with **no access to this conversation**, verify each package is self-contained before handoff:

- **Scope** — the change is one coherent unit of work; not too large, not trivially small; and the documents contain no commit instructions or actions.
- **Naming** — series/numbering follows section 2; standalone changes are unnumbered.
- **Ordering** — intra-change task order and cross-change dependencies are stated in text (section 3).
- **Assumptions** — every agent-made boundary for **this** change is in the fixed document section *and* reported to the user (section 4); no full-worksheet paste; no unsettled TBD as instructions; cross-change reuse is by reference.
- **Self-containment** — an implementer with no prior context can act on the package without asking what was meant.
- **Acceptance** — success criteria are concrete enough that the implementer can tell when the change is done.
- **Verification skeleton** — `tasks.md` states unit-test intent or check items, with any E2E marked as such and never driven by the implementing session; E2E items are at the level `opsx-apply-guide` section 4 sets; no step prints secrets or calls a paid external service (section 5).
- **Cross-repo contracts** — when values are shared across repositories, `design.md` names the single source and the verification method (section 3).
- **Example identifiers** — examples in requested docs use only anonymous fictional names or placeholders.
- **Amendments** — an amendment states the behavior it supersedes and is annotated per Amendments.

Do not provide a fill-in-the-blank handoff template. A template invites the downstream session to "copy the homework" and lose focus on the actual task. State what the package must contain; let each package be written to fit its own work.
