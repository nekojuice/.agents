---
name: doc-tutorial-guide
description: Writing or revising a tutorial that a first-time operator follows step by step to finish a deployment, an environment setup, or the takeover of an existing system — mainly clicks in GUI administration tools where available, with equivalent commands as alternatives and command-only steps allowed, location and permission preconditions, notes cited at sentence end and collected at section end, shared steps with self-contained cards for repeated setups, and result tables after verification points. Extends doc-general-guide; this guide wins on conflict. Not for SOPs / runbooks for operators who already know the environment (doc-sop-guide), end-user manuals for an application's own screens (doc-user-guide), READMEs (doc-readme-guide), API docs (doc-openapi-guide), or inventory / audit lists (doc-general-guide §0.1). Use when creating or revising a tutorial for engineers, including one for taking over an existing system.
disable-model-invocation: false
metadata:
  author: Claude Code Opus 5.5
  version: "1.1"
  last_updated: "2026-11-30T14:45:20"
extends: doc-general-guide
---

# Tutorial Authoring Guide

A tutorial lets **someone doing it for the first time** finish a deployment, an environment setup, or the takeover of an existing system by following it from top to bottom. Assume the reader does not know the environment: every location, permission, screen, and expected result is written out.

This guide **extends doc-general-guide**. Read that guide for the shared foundations. Where the two conflict, **this guide wins**.

## 0. Scope and boundaries

| Neighbor | Boundary |
|---|---|
| SOP / runbook, `doc-sop-guide` | An SOP gives an operator who knows the environment the shortest path, with no rationale. A tutorial serves a first-time operator and allows cited notes and result tables. Choose one type per document; link between them when both exist |
| End-user operation manual, `doc-user-guide` | When the objects operated are administration tools and the server environment, and the reader is an engineer or the person taking over, it is a tutorial. Operating the application's own screens is an end-user manual |
| README, `doc-readme-guide` | The architecture overview belongs in README; link to it |
| Inventory / audit list, doc-general-guide §0.1 | Inventory data is never placed inside a tutorial. It is a separate list document; the tutorial links to it where needed |

## 1. Inherited from doc-general-guide

| Inherited rule | Meaning here |
|---|---|
| §1 shallow-to-deep understanding and verification rules | Document only the settled state; flag a defect found while writing and propose a fix |
| §2.5 tables for inventory-type information | Result tables and any service or port overview are tables |
| §2.6 one-line scope statement | Every tutorial opens with one line saying what the reader will have finished |
| §2.7 name only what the reader types or sees | Includes the labels shown on administration tool screens |
| §2.9 short section openings | Unchanged |
| §2.12 each `>` note at most 2 lines | Applies to the preconditions callout in §4; overflow is handled in Overrides |
| §2.13 no invented terms; §2.14 single language | Unchanged |
| §2.15 an example value appears once | After "the following uses `<X>` as the example", later steps say "replace with the actual location / value". Cards for repeated operations, §8, are exempt: each card carries the full content to paste, even when another card has the same content |
| §2.16 placeholders for identifying information; secrets never written | Unchanged |
| §2.17 stay within the team's responsibility | A step owned by another team is one line: "ask `<owning role>` to handle it" |
| §2.18 consistent with settled decisions | No contradicting approach, not even as an alternative or a counterexample |
| §2.19 one action per screen step | Applies to every UI step, §5 |
| §2.20 generic names and descriptions | Includes the names and descriptions the reader enters on screens and from cards |
| §3 name-first headings | Unchanged |
| §4 parentheses discipline | Applies and is stricter here: conditions never trail a step or a result in parentheses, see §5 |
| §2.1 every command in a code block; doc-general-guide §5 code-block comment format | Apply to alternative commands and command-only steps |

### Overrides

| doc-general-guide rule | Here |
|---|---|
| §2.2 numbered steps, each with its own code block | The step unit is a UI action. An equivalent command is an alternative, in a code block right after that step; §5 |
| §2.10 minimum concept, placed right next to the commands or tables | A concept a step needs goes into that section's notes, §6; never between steps |
| §2.11 no design rationale by default | A valuable supplement is written as a note, cited at sentence end and collected at section end; §6 |
| §2.12 an overlong `>` note is split into steps or moved to README | The preconditions callout may be followed by a short preconditions table; preconditions are never moved to README, §4 |
| doc-general-guide §5 behavior note as a `>` line after a code block | After an alternative command, a behavior note becomes a note cited from the step's sentence, §6; no `>` line between steps |
| §7 completion checklist | Replaced by §10 |

## 2. Understanding and verification

Gather material in the order of doc-general-guide §1. Verify screen labels, menu paths, status codes, and error messages against the real administration tool screens and the real configuration and source — never invent them.

When writing while the user operates the screens, get the actual screen text or a screenshot from the user each time a new screen opens. Official documentation is a reference only, never the basis for screen labels. A label not yet checked against a real screen is listed as pending verification; the final version contains no unchecked label.

## 3. Document structure

The document opens with a one-line scope statement. Each operation section keeps this element order:

| Order | Element | Required |
|---|---|---|
| 1 | Name-first section heading | yes |
| 2 | Preconditions callout, §4 | when the section places files, directories, settings, or services, or depends on a condition |
| 3 | Steps, §5 | yes |
| 4 | Result table after each verification point, §7 | at every verification point |
| 5 | Notes, §6 | when the section has any; after its last step or result table, before the next section's divider |

## 4. Location and permission preconditions

When a section places files, directories, settings, or services, state before its steps where each one goes, which identity needs to read it, and which identity needs to write it. Conditions that limit the section — environment, required state, feature availability — go here too.

Open the section with a callout using the fixed label 操作條件, the same condition-callout label doc-user-guide uses, rendered in the document's language. In a Chinese document:

```
> ⚠ 操作條件：<host> 上有 <path>；<service account> 讀取；<admin account> 寫入。
```

When the items do not fit in the 2-line callout, follow it with a short table with the columns item, location, reader, and writer. Preconditions stay in the tutorial; they are never moved to README.

## 5. Steps

- **UI first, commands as alternatives.** Each step is a click or entry in a GUI administration tool. When an equivalent command exists, put it in a code block right after that step, following doc-general-guide command rules.
- **Command-only steps.** When no GUI can do the step, the command itself is the step, in a code block, following doc-general-guide command rules. The document does not become an SOP because of it.
- **One action per step**, as defined in doc-general-guide §2.19, naming each UI element by its exact on-screen label.
- **UI paths**, the same notation as doc-user-guide. Join path nodes with `→`. The starting point, the tool or application name, takes no quotation marks. In a Chinese document, menu nodes after the start use 『』 and button names use 「」:

  ```
  <tool> →『<menu>』→『<submenu>』，按「<button>」
  ```

  A document in another language uses that language's customary quotation marks in the same two roles.
- **No conditions in trailing parentheses.** Never append an environment limit, a required state, feature maturity, or any other condition in parentheses after a step or a result. Move it into the §4 preconditions callout, or write it as its own sentence before the step:

  | Instead of | Write |
  |---|---|
  | `<step> (only when <condition>)` | `When <condition>:` as a lead-in sentence, then `<step>` |
  | `<result> (<state> only)` | A separate sentence: `This result appears only when <state>.` |

## 6. Notes

Notes here are the numbered list at the end of a section, not `>` lines; in a tutorial a `>` line is used only for the §4 preconditions callout.

- A supplement never sits between steps and is never written into a step's sentence. When a step needs one, end the step's sentence with a citation: `[1]`, or `[2, 5]` for several.
- Collect the notes at the end of the section, before the next section's divider, one line per note under its number, separated by blank lines so each note renders on its own line. A section is an operation section, from its heading to the next divider; its subsections share its notes and numbering. Numbering restarts at 1 in each section.

  ```
  **註解**

  [1] <note>

  [2] <note>
  ```

  Render the 註解 label in the document's language.
- A note records only valuable, necessary information; why a setting is chosen and what happens if it is skipped are examples. Common knowledge and what the screen shows at a glance are never notes.
- Notes are the exception, not a part of every step. Reformatting a document never adds notes.
- No architecture overview, which belongs in README, and no experimental conclusions.

## 7. Result tables

Every verification point is followed by a result table. It is a standard element of this type, not an optional block at the end.

| What you see | What it means | What to do |
|---|---|---|
| `<status code, error message, or screen state>` | `<meaning>` | `<action>` |

- Render the column headings in the document's language.
- Take every status code, message, and screen state from a real source: the actual screen, logs, or source code.

## 8. Repeated operations

Applies to a tutorial the reader follows to repeat the same steps many times with only the values changing.

- Write the steps once, in one shared-steps section. Put the values in cards in an appendix.
- Order each card's blocks by the shared steps; each block heading names the step number it is used in.
- Each card carries the complete content to paste, test data included; a test data heading states the expected result. While doing one card, the reader looks at only two places: the shared steps and that card. Never add a shared-fragment appendix, or another table or explanation the reader must cross-check.
- Lay out cards for easy reading and copy-paste.
- For a few items with the same steps and different values, skip the cards: one value table plus one set of steps.
- Every change operation is written into the document; never "same as the previous one" or a reference to a conversation.

## 9. Only what the reader does

- Write only the settings that stay in the end; no temporary or observation-only setting appears in the final version.
- When a value must be looked up first, write how to look it up in a subsection just before the item that uses the value.
- A tutorial holds no completion status. An overview table lists names and content only; a result table's "What to do" never says to go back and mark a status. Progress belongs to the agent's own memory or its workflow run records.

## 10. Completion checklist

- [ ] The reader is a first-time operator or the person taking over; the document is not an SOP, an end-user manual, or a README, and holds no inventory data, only links to the list.
- [ ] Every section that places files, directories, settings, or services opens with a preconditions callout under the fixed label 操作條件, rendered in the document's language, naming location, reader, and writer, followed by a short table when needed; no preconditions moved to README.
- [ ] Steps are UI actions where a GUI exists; equivalent commands are alternatives in a code block after the step; command-only steps follow doc-general-guide command rules.
- [ ] UI paths follow §5: unquoted start, menu nodes in 『』, button names in 「」; a document in another language uses its customary quotation marks in the same two roles.
- [ ] One action per step per doc-general-guide §2.19; UI elements named by their on-screen labels.
- [ ] No condition trails a step or a result in parentheses.
- [ ] No supplement sits between steps or inside a step's sentence; notes are cited at sentence end and collected at section end, numbered per section.
- [ ] Each note carries valuable, necessary information; no common knowledge or what the screen shows at a glance; reformatting added no notes.
- [ ] Every verification point has a result table; codes and messages come from real sources.
- [ ] Repeated operations use shared steps plus self-contained cards; doing one card needs only the shared steps and that card.
- [ ] No temporary setting in the final version; each lookup sits just before the item that uses the value.
- [ ] No completion status in overview tables or result tables.
- [ ] Names, variables (including those in alternative commands), descriptions, and comment strings the document creates or the reader enters hold no adjustable value, per doc-general-guide §2.20.
- [ ] Inherited rules hold: scope line, example value once outside cards, placeholders and no secrets, only in-scope operations, nothing contradicting settled decisions, name-first headings, `>` callouts ≤2 lines.
- [ ] Every path, label, menu, and command was verified against real sources, labels against real screens; no label pending verification remains; defects found were flagged.
