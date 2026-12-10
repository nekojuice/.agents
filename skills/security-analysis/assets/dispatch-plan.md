# Dispatch plan: `<mode>`

Present this to the user before the analysis starts. Nothing beyond the read-only inventory needed for this plan happens until the user authorizes it, whether workers are dispatched or the orchestrator reviews alone.

## 0. Premises

- Environment premises stated by the user: `<premises>`
- Exposure words clarified: `<what "external" or "public" means here; or "none used">`

## 1. Scope

- Question to answer: `<the user's question in one sentence>`
- Evidence: `<repositories, scan files, log folders>`
- Out of scope: `<excluded folders or sources>`
- Read only for secrets: `<documentation outside the scope that is scanned for secrets; or "none">`

## 2. Evidence list (incident mode)

| File | Host role | Type | Lines | Time zone | Period covered | Hash |
| --- | --- | --- | --- | --- | --- | --- |
| `<file>` | `<role>` | `<type>` | `<n>` | `<zone>` | `<start–end>` | `<sha256>` |

With many files, give one row per source with its file count and period; the Hash cell cites the manifest file holding every file's hash.

## 3. Question list (incident mode)

| # | Question | Main source |
| --- | --- | --- |
| 1 | `<question>` | `<source>` |
| 2 | `<question about a period or event>` | Cross-source: `<sources>` |

## 4. Plan

| Worker | Scope | Reads | Reference sections | Writes |
| --- | --- | --- | --- | --- |
| `<name>` | `<module group, theme, scan rule batch, or evidence source>` | `<paths>` | `<for example risk §3, §5.4; incident §3.1–3.3>` | `findings/<file>.md` |

- Head count: `<n>` in the first round.
- Order: `<workers that wait for others, for example architecture after the theme axis; or "all in parallel">`
- Review round (risk mode): up to `<n>`, covered by this authorization, only for items where the axes disagree, high-severity items from one source, and Needs confirmation items the source can settle.
- Fact check (risk mode): about 10 items per worker, after each substantive change to the report and before the readability review; writes `work/fact-check-<n>-<batch>.md`.
- Readability review: one reader, given only the listed deliverable files, before the first risk draft goes to the user and after each substantive rewrite, or before each incident round ends; writes `work/readability-<n>.md`.
- Covered by this authorization without asking again: the review round up to its head count, the incident dedupe worker, redoing a batch whose coverage is incomplete, the fact check, and the readability review.
- Or, when the volume is small: the orchestrator reviews it alone, because `<reason, for example the scan has few items and one reader can judge them consistently>`.

Public vulnerability lookups (risk mode; leave out when none):

| Worker | What is looked up | Databases | Sent |
| --- | --- | --- | --- |
| `<name>` | `<dependency advisories, front-end libraries, or a platform advisory>` | `<for example OSV, GitHub Advisory, NVD>` | Name, version, advisory ID, file hash only |

## 5. Deliverables

- `<risk report, topic report, architecture column; or the incident deliverable folder>`, in the version folder `deliverables/<YYYY-MM-DD>_<topic>_v<N>/` per `deliverables-guide`, unless the user names a path

## 6. Waiting on the user

- `<premises to confirm; or "none">`
