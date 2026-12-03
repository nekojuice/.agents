---
name: deliverables-guide
description: >-
  Where and how an orchestrator (manager, factory, or helper) keeps the deliverables of its
  run when no output path was given: one folder per delivery under the run's `deliverables/`,
  named by date, content, and version, with an index, versions that are never changed once
  handed over, and only files ready to show or send. Use whenever such a run produces a
  report, document, or other file meant for the user or for people the user shares it with.
  Not for sessions without a manager, factory, or helper run; edits made in place to code,
  specifications, skills, or other managed objects; worker results returned to the
  orchestrator; handoff files between roles; run state and working files; or output whose
  path the user or the contract gave.
disable-model-invocation: false
metadata:
  author: Claude Code Opus 5.5
  version: "1.0"
  last_updated: "2026-12-03T08:52:06"
---

# deliverables-guide

A run's deliverables are the files the user can show or send to someone as they are. Keep
them in one place, apart from the run's working files, with names that say when, what, and
which version.

## When it applies

- A manager, factory, or helper run produces a file meant to be read by the user or by people
  the user passes it to: a report, document, plan, slide deck, exported table.
- No output path was given for it. When the user, or the contract a helper works under, names
  a path, use that path.

It does not cover:

- Code, specifications, skills, or other managed objects changed in place.
- Worker results, findings, and drafts returned to the orchestrator.
- Handoff files between roles and effort evaluations, even when the user carries them to
  another session.
- Run state, notes, staging drafts, review records, scripts, intermediate data, backups.

Folders delivered before this guide applied keep their names and places. Every new version
from then on follows this guide.

## Layout

```text
<run>/
└── deliverables/
    ├── README.md
    ├── 2026-12-03_migration-plan_v1/
    │   ├── <files of the deliverable>
    │   └── restricted/
    └── 2026-12-05_migration-plan_v2/
```

- `deliverables/` sits at the run root, under the same name in every run:
  `.manager/_runs/<run>/` or `.factory/_runs/<run>/`. A helper with its own workspace uses
  that workspace's root; a helper hosted in a manager or factory run uses the host run's
  `deliverables/` and index, unless the contract says otherwise.
- The `deliverables/` root holds only the index and version folders.
- Each delivery is one folder: `<YYYY-MM-DD>_<topic>_v<N>`.
  - Date: the day the version folder is created. It is not renamed later.
  - Topic: English kebab-case (`[a-z0-9-]+`) that names the content, such as
    `migration-plan` or `quarterly-review`. Not a generic word such as `report`, `output`, or
    `final`. Every version of the same deliverable keeps the same topic.
  - Version: `v1`, `v2`, … only. No `final`, `new`, or `fixed`.
- When the user asks for it, the topic of folders inside `deliverables/` may be in Chinese,
  such as `2026-12-03_遷移計畫_v1`: words joined with `-`, no spaces, none of
  `\ / : * ? " < > |`. The `deliverables/` name, the date, and the version part stay as they
  are.
- Files inside a version folder are named by their content, in the deliverable's language.
  Each document states its date and version in its first lines, so a single file sent on its
  own still shows which version it is.

## Versions

- A draft is a version not yet handed over. Update it in place, including after the user
  reviews it and asks for changes.
- A version is handed over when the user confirms it as final or tells the orchestrator to
  deliver or send it. A domain skill that delivers in its own units, such as rounds, may set
  its own handover point; each unit is one version.
- A handed-over version is never changed. Any later change, even a small correction, goes into
  a new folder with the next version number; a domain skill may hold a correction for its
  next delivery instead.
- Earlier handed-over versions stay. A draft that was never handed over may be deleted; remove
  its row from the index.
- A run with several deliverables numbers each topic on its own.

## Index

`deliverables/README.md` lists every version folder:

```markdown
| Folder | Topic | Version | Status | Handed over | Recipients | Restricted | Changes from previous version |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2026-12-03_migration-plan_v1/` | migration-plan | v1 | handed-over | 2026-12-04 | <who it went to> | yes | — |
| `2026-12-05_migration-plan_v2/` | migration-plan | v2 | draft | — | — | — | <what changed, in one or two sentences> |
```

- Status is `draft` or `handed-over`.
- Recipients: who the version was handed to, when known; `—` otherwise.
- Restricted: `yes` when the folder holds `restricted/`.
- Update the row when a version is created and when it is handed over.

## What goes in

- Only files ready to show or send as they are, and the images or attachments they use.
- A deliverable does not depend on files outside its own folder. Do not link to the run's
  working files; the reader cannot open them.
- `restricted/` holds restricted material that accompanies a delivery, and only when the
  domain needs it (for example, the real values behind aliases in a report). It sits inside
  the version folder, never goes out with the rest of the folder, and never enters version
  control: when the run is inside a tracked repository, the orchestrator confirms an ignore
  rule covers it before writing to it. The domain skill decides what goes in it.

## Relation to other skills

- A domain skill decides which files a delivery contains, how they are written, and, where it
  says so, when a delivery is final. This guide decides where the delivery lives, what its
  folder is called, and when a new version starts. On those three points this guide wins
  unless the user says otherwise.
- Workers write into `deliverables/` only when the orchestrator assigns them an exact path in
  a draft version folder.

## Handing over

Give the user the version folder's path and list the files that go out. When the folder holds
`restricted/`, say in the same message that it stays behind and is not sent with the rest.
