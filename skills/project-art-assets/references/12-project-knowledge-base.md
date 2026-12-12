# 12 — The project's knowledge base (`.art/`)

Each project keeps its art knowledge in `.art/`. The skill stays project-free; the project folder accumulates the specifications, techniques, parameters and rejected approaches that one product's art needs.

`.art/` sits in the folder above all the repositories the assets serve, usually the workspace root; when they serve one repository, it sits at that repository's root. `PROJECT.md` records where it is and its version-control state.

## Layout

```
<folder above the repositories, or the repository root>/.art/
├── PROJECT.md              # read first on every task
├── techniques/
│   ├── scene.md            # scene-path techniques built and judged in this project
│   └── character.md        # character-path techniques built and judged in this project
├── rejected.md             # approaches tried and rejected here, with the reason
└── tools/                  # project-specific renderers and helpers, with a README
```

Copy the skeleton from [assets/art-skeleton/](../assets/art-skeleton/). Keep only the files the project uses; an asset library with no animation has no `techniques/`.

| Path | Holds | Version control |
| --- | --- | --- |
| `PROJECT.md` | Product and placements, display and output specifications, working canvas, style rules, variants, generator partner type and limits, asset folder layout, locations, the set registry, open decisions | Committed, or ignored while undecided |
| `techniques/*.md` | One entry per technique, in the format below, after a rig or canvas section | Committed, or ignored while undecided |
| `rejected.md` | One entry per rejected approach: what was tried, how it read, why it was rejected, which rule it broke, and its skill status | Committed, or ignored while undecided |
| `tools/` | `README.md` listing every renderer and script written for this project's sets, wherever it is kept; the renderers moved into `tools/` | Committed, or ignored while undecided |

A project whose version control is not settled yet (its structure still changing) may keep `.art/` ignored at first, and the version-controlled place for approved sets may stay undecided too; the informal area is ignored in any case. The user decides; the agent adds the ignore rule only on the user's word and records the state and its date in the Locations table of `PROJECT.md`. `.art/` is committed once the user decides.

Renderers need not move into `.art/tools/`: one may stay where it is (elsewhere in the repository, or in a run), as long as `tools/README.md` gives its location. A renderer moved into `tools/` has its hard-coded absolute paths rewritten relative to the folder that holds `.art/`.

Run records (judging logs, frame sheets, cold reads, reviews, render evidence) never enter `.art/`; they stay in the run. Asset files never enter `.art/`; they live in the set folders ([10](10-asset-management.md)). Commits of `.art/` are the user's or the orchestrator's decision, like any other project file.

## Reading it

1. At the start of every task on this route, read `.art/PROJECT.md`.
2. Planning takes the specifications from it (display size, canvas, output format, variants, locations, asset folder layout). A value the plan changes is a decision for the user, recorded back in `PROJECT.md` once approved.
   - When `PROJECT.md` and one set's own specification (its README or `_docs/`) give different values for the same thing, such as the canvas size, that set follows its own folder. Record the set's value in `PROJECT.md` in the same run: by set or by kind of set when sets differ for a reason, or in the set registry's notes. This records a fact and needs no approval; changing the set's own value is a decision for the user.
3. Before designing motion, read the skill's techniques for the chosen path, the project's catalogue and `rejected.md`. Reuse a technique when its "Use when" fits; do not retry a rejected approach without a new reason written in the plan.

## When the project has no `.art/`

1. Survey the project read-only: where its assets live, what sets exist, what the app displays them at, which records earlier runs left.
2. Write an initialization proposal in the run: a filled `PROJECT.md` and the list of files to create. Mark every value you could not confirm as open.
3. The user approves it with the plan (stage 1). Then create `.art/` from the skeleton with the approved content, and fill `Verified skill version` in `PROJECT.md` with this skill's `metadata.version`. Update that line when a later run checks `.art/` against a newer version of the skill.
4. A project that already has art records elsewhere (an older layout, notes in earlier runs) migrates them in the same step: specifications into `PROJECT.md`, built techniques into `techniques/`, rejected ones into `rejected.md`. Keep each entry's source pointer to the run or file it came from, and copy the key evidence into the entry ([Technique entry format](#technique-entry-format)).

## Writing back

Write to `.art/` in the run that learned something, before the run closes:

| Event | Where |
| --- | --- |
| A technique passed numeric checks, a cold read and the user's review | A new or updated entry in `techniques/<path>.md` |
| An approach was rejected (by a cold read, a review or the user) | An entry in `rejected.md` |
| A specification was settled or changed (size, frame rate, variant, location) | `PROJECT.md` |
| A processing threshold used across sets was settled (recolour, colour accents, lossy-drift tolerance) | `PROJECT.md`; a threshold shared by several techniques of one set goes into the rig or canvas section of that catalogue; a value that belongs to one technique goes into that technique's entry |
| A set changed stage, was promoted or retired | The set registry in `PROJECT.md` |
| A project renderer was written or changed | Its location in `tools/README.md`; the file itself in `tools/` only when the project moves it there |
| A technique or rejected approach was handed to the skill's manager, or included in a skill version | Its **Skill status** line |

An entry records what was observed in this project. A defect found in an existing set goes to whoever manages the project ([10](10-asset-management.md)), not into a technique entry.

## Technique entry format

```markdown
### <Name of the technique: what it does, not the subject it was built for>

- **Use when** — <the situation and the kind of element it fits>
- **How** — <the method, step by step, in terms of layers, parts, pivots and envelopes>
- **Parameters** — <the values that worked, with their units and the canvas they belong to>
- **Fails when** — <how it failed or read wrongly, and what fixed it>
- **Source** — <the run, set and unit where it was built; the renderer and where it is kept>
- **Skill status** — <not submitted | submitted <YYYY-MM-DD> | included in skill <version> as <technique name> | not needed — <the rule or technique that already covers it>>
```

- Name the technique by its motion ("one-way turn back to the rest pose"), and name the subject in "Source" and examples. The name then still fits the next subject.
- Parameters are tied to the project's canvas; state the canvas with them. When another set uses a different canvas, scale them in proportion.
- Write the key evidence into the entry itself: the values measured, how it failed and what fixed it, what the judgement rested on. Runs and the informal area are usually local or ignored, so a teammate can read the pointer in **Source** but not open it.
- State the run paths and their short names (for example `cold read 3`, `review finding 2`) once at the top of the catalogue; each **Source** then gives paths relative to them.
- **Skill status** keeps a technique from being handed over twice and shows which skill version holds the general form of it. A rejected approach in `rejected.md` carries the same value in its **Skill status** column.
- A catalogue holds only techniques that were built and judged. A new technique is designed with the rules in [05](05-animation-design.md), cold-read before the user sees it, and added after it passes.

## Skill techniques and project techniques

**Where each belongs.** The skill's supporting files [06a](06a-scene-techniques.md) and [07a](07a-character-techniques.md) hold techniques that are clearly reusable: the motion and its rules, named by what they do, with starting values in proportions and no project's subject. Each states in **Validated in** how many projects have built and judged it. A project's catalogue holds what this project built: the entry with its subject, its values on the project's canvas and its history. A technique taken from the skill and built in a project gets a project entry too, with the values that project settled on.

**What to hand to the skill.** How a handoff is written and delivered follows skill-feedback-notes. A run that builds a technique from 06a or 07a, or builds one worth handing over, is tracking this skill's quality: it keeps skill notes under skill-feedback-notes even when it changes no skill. This section says only what is worth handing over:

- A project technique that still holds with the subject removed, and that passed its checks, cold read and review here. Hand it over with its key evidence; naming it by its motion and giving values as proportions helps, and the skill's manager does the final generalizing.
- A technique taken from 06a or 07a that was built and judged in a project not yet counted in its **Validated in**: one line saying it was validated in another project, with anything that had to change. The skill's manager raises the count. The project a technique in 06a or 07a was generalized from is already counted: its entry is marked included, and records no further validation.
- A rejected approach that recurs, or that a rule in [05](05-animation-design.md) does not already explain: as a rejected-approach type for [06](06-scene-method.md) or [07](07-character-method.md).
- Need not be handed over: a technique that only makes sense for one project's drawing; it stays not submitted. Never handed over again: an entry whose **Skill status** already says submitted, included or not needed. Use not needed for an entry that an existing rule or technique already covers, and name it.

After handing an entry over, set its **Skill status** to submitted with the date. When a later run finds the general form in 06a or 07a, or the manager's reply names it, set it to included with the skill version and the technique's name there; for a rejected approach, the name of the rejected-approach type in [06](06-scene-method.md#rejected-approach-types) or [07](07-character-method.md#6-rejected-approach-types).
