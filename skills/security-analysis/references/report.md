# Reports

Presentation rules shared by both modes, then the detailed version's file set for each mode, then the short version. The reader is someone who must act on the result, not someone who followed the work. Readers are worst at cross-referencing tables, so every item must be readable where it stands.

## 1. Shared rules

Rules 1, 6, 7, 9, and 10 apply to every deliverable in both modes. Rules 2–5 and 8 apply to deliverables that list items with a fix status: the risk report. Incident deliverables have no fix status; their items follow §3. The writing rules in §1.3 apply to every deliverable in both modes. The short version follows §4.

1. **One screen of conclusions first.** A reader who stops here knows how serious it is and what to do. In a risk report, the conclusions follow §2.1. In incident mode: scope in one line; the impact summary; a short list of what to do first (about six items at most).
2. **One status legend.** Fix status is shown with emoji, defined once in a legend near the top, and used the same way in the summary table's Status column and in detail headings. The Production column and the Production and Development lines use the legend's words instead (§1.1). Fix status is separate from severity.
3. **A narrow summary table.** Columns in this order: ID, Status (development), Name, Severity, Production, scanner severity, Confidence, Category. The header cell `ID` stays literal in every language. The scanner severity column is headed with the scanner's actual name and holds the highest severity across all scans; when the item's scan items differ, write each severity with its count, highest first (`Critical 1, High 20`); write `—` when no scan flagged it. Rows are sorted by severity, then by production value in the order not fixed, partly fixed, cannot tell, fixed, no such code, then by ID. A note under the table says why any ID is missing. There is no location column; all locations are in the details. No long text in cells.
4. **One self-contained section per item.** Heading: status emoji, ID, severity, a dash, then the name (`### ❌ R-01 High — <name>`), so the severity shows without reading further. The name says what can happen in plain words. Under it the fixed fields of §2.2. The section repeats confidence and both versions' status, so the reader never needs the summary table to understand it. The only tables in details are the evidence table and the scanner table.
5. **One file holds the items.** Production and development sit side by side in the same report. Do not put the same items into a parallel CSV or a second file the reader must compare with.
6. **No process internals.** No worker names or codes, round codes, run paths, or work-file lists. Work files stay in the run's notes. No sentences about the reasoning, such as "judging from …" or "after rechecking …": write the conclusion only. No reference to a section the report does not have, and no link to a file outside the delivery, such as a query script or a download path on an internal system.
7. **No revision marks.** Text states only the current conclusion, never "corrected on", "added this round", or inline change tags. In incident mode, when an earlier delivery exists, the README states the difference from it (§3). A risk report has no difference section: it shows the current full picture, and the note under its summary table says why IDs are missing.
8. **Counts come from the summary table.** Never type counts by hand. A risk report shows counts only in its overview, computed from the summary table; `scripts/report_check.py` checks that they are equal. The overview header is severity, the status emoji in legend order, then total; a total row is optional.
9. **Each file states its scope first.** Each deliverable opens with its date and version line (`deliverables-guide`); the first sentence after it says what it covers. In a risk report that sentence states the scope only, for example "This report lists the security risks of `<project name>` in production and development and their fix status."; the versions go in its Scope section. Every other file also says how it relates to the other files of the delivery.
10. **No secret values, no real personal data** outside the restricted folder. In the detailed version, real identifiers appear as simple aliases such as "Case 01", never as hash tags (SKILL.md, Sensitive data). In the short version, personal data is partly masked by §1.5, and secret values never appear. IP addresses are shown in full in every version. A `file:line` locates evidence for whoever holds it; it is not a link the reader must open.

### 1.1 Status legend

| Emoji | Meaning |
| --- | --- |
| ✅ | Fixed |
| 🛠️ | Fixed in development, not yet in production |
| 🟡 | Partly fixed |
| ❌ | Not fixed |
| ⏸️ | Feature not released yet |
| ❓ | Cannot tell |

Write the legend in the report's language. List only the emoji the report uses, and use no emoji outside this set. The Status column and the Development line show the development status (`references/risk-analysis.md` §6). The Production column and the two value lines use words, not emoji: Not fixed, Partly fixed, Cannot tell, Fixed, or No such code when production does not have the feature (`references/risk-analysis.md` §5.2); the Development line may also be Feature not released yet.

### 1.2 Item fields

A risk report item follows §2.2. An incident item that needs a field list (§3) uses these fields, in this order:

| Field | Content |
| --- | --- |
| Verdict | The mode's verdict label |
| Confidence | 0–100 and the reason |
| Scenario | One plain sentence that adds what the name leaves out: who, under what condition, and how. It does not repeat the name. Name "Anyone logged in can download other customers' files"; scenario "A logged-in customer changes the file number in the download address and receives another customer's file" |
| Evidence | What the code, configuration, or log shows, in words, then the key `file:line`; no secret values |
| Recommended action | First one plain sentence on what to do; then the setting or code to change and the suggested value, who does what where |
| Location | Every location as `file:line`; with more than about five, first say how many and that they follow the same pattern |

### 1.3 Writing

The reader must understand each item without reading code or opening links.

1. **Plain words before identifiers.** A method, class, endpoint, file, scanner rule, weakness category number, or vulnerability ID never stands alone as an explanation. First say in plain words what the system does, then give the identifier where the reader needs to find it. Identifiers belong in evidence, locations, scanner tables, and the second half of a recommended action; the name, category, problem, and scenario read without them.
2. **Few references.** An item is understood without opening any link. A risk report item has no links; other items have at most one.
3. **Evidence in words.** Describe what the code or log shows, then cite the key `file:line`, a few at most; the full list is in Location, or in a risk report's evidence table. Quote code only when a few lines show the flaw directly.
4. **One main fact per sentence.** At most one condition, placed first: "Only users logged in to `<site name>` can …". No inserted parentheses and no double negatives. A scenario, and a line of a risk report's conclusions, may combine who, condition, action, and consequence. The fixed parentheses for original timestamps, confidence, and verdict labels are not insertions.
5. **Standard terms, explained where used.** Use widely used industry names, and keep them out of the name and the scenario. When a term appears in an item, add one plain sentence of its own saying what it means the first time it appears in that item, so each item stands alone. A risk report also ends with a Terms section (§2) listing only security and process terms a reader may not know, never code identifiers. Other deliverables have no glossary section.
6. **Codes are explained in the deliverable.** Every code the reader meets, such as confidence scores, the `High*` mark, priorities P0–P3, or victim levels L1–L5, is explained in one line in the legend or the README.
7. **One language.** Fixed labels (verdicts, severities, field names) use one consistent set of words in the report's language.
8. **Document rules (risk report).** A risk report also follows `doc-general-guide` §2.6 (one-line scope), §2.11 (no design rationale), §2.13 (no invented terms: sites and services keep the project's actual names), §2.14 (single language; product names not translated), and §2.21 (half-width space between Chinese and English); revise it by its §8. Its rules for commands and screen steps do not apply.
9. **Copy IDs and versions (risk report).** Vulnerability IDs and version numbers are copied from the evidence file, never typed from memory.

| Instead of | Write |
| --- | --- |
| Name: `` `FileService.Get()` missing authorization `<rule ID>` `` | Name: Anyone logged in can download other customers' files |
| Evidence: `` `id` flows from the query string into `Find(id)` with no ownership check, see `<link>` `` | Evidence: The download address takes a file number and returns the file without checking who owns it. `<file:line>` |
| Because the check, which only runs when the request carries an admin flag, is skipped otherwise, any caller can … | The server checks permissions only when the request carries an admin flag. Without the flag, any caller can … |

### 1.4 Severity definitions

Define severity by consequence and by who can cause it, in the legend section of the report. Defaults, adjusted to the system when needed; the High* row names the system's actual conditions for reaching it from the internet:

| Severity | Meaning |
| --- | --- |
| High | An outsider, or any logged-in user, can take personal data or money, change other people's or the system's data, obtain credentials that let them log in, or control a host. Credentials for a non-production environment are graded by what that environment allows, and the item says which environment they log in to |
| High* | Would be high if it can be reached from the internet, which is not yet confirmed. If it can, it is high; if only the internal network can reach it, it is medium. It can be reached from the internet only when `<allowlist>` lists the path and `<feature switch>` is on |
| Medium | Needs a login with a particular role in `<site name>`, or special conditions; or the damage is limited; or users can change only their own data; or it affects only whether the service is available. For example, a `<role name>` user can see more records than the role needs |
| Low | Hard to exploit, or the impact is small; for example, an error page shows the software version |
| Informational | No direct risk; a good-practice improvement |

An item's severity is the assessment before any fix; its status shows whether it is fixed. When the gaps in the two versions differ in severity, the item takes the higher.

### 1.5 Partial masking (short version)

The masked part must let a recipient match a record to their own data without revealing the full value.

| Type | Mask | Example |
| --- | --- | --- |
| Name | Keep the family name; replace every other character with ○ | 王○○ |
| National ID number | Keep the first character and the last three | A******789 |
| Phone number | Keep the last three digits | ********321 |
| Email | Keep the first character of the account; write the domain as it is | a***@example.com |
| Bank account or card number | Keep the last four digits | ****5678 |
| Address | City and district only | `<city> <district>` |
| Case number | Keep the last three characters | ****123 |
| Case contents and other free text | Not included; write only what kind of data it is | — |

Secret values are never shown in part, because a partial value reveals its length or its beginning. Write the kind of secret and the system component where it appears. Test values the attacker typed may be written as they are.

## 2. Risk mode deliverables

Each delivery is a version folder under `deliverables/` per `deliverables-guide`; restricted material goes in its `restricted/`.

| File | Content | When |
| --- | --- | --- |
| Risk report | Every item, with production and development side by side; each version is named by commit or tag, whether the two are separate branches or tags on one branch | Always |
| Topic report | One self-contained file on a platform or host advisory (`references/risk-analysis.md` §5.6) | Only when the user asks |
| Architecture column | `references/risk-analysis.md` §7 | Only when the user asks |
| Short version | §4 | When the user chooses it, or has not chosen a version |

Risk report sections (template: `assets/risk-report.template.md`), after the opening scope sentence (rule 9):

1. Conclusions (§2.1).
2. Scope: repositories; the production and development versions, each as branch or tag plus commit; the scans and the version each scanned; what is out of scope.
3. Legend and premises: status legend (§1.1), the `[Development Only]` tag, severity definitions (§1.4), the meaning of confidence in one line (how certain the risk judgment is, independent of fix status), a table of the detail fields that names the version behind each field and states the line-number rule (`file:line` counted by LF only), environment premises the user stated and the items they affect.
4. Overview: counts by severity and development status, taken from the summary table.
5. Summary table (rule 3).
6. Details: one section per item, in the same order as the summary table (§2.2). IDs are assigned in this order at the first delivery and never renumbered afterwards; new items take the next free number. The last subsection, To confirm, lists what is missing and who can confirm it, citing item IDs: every ❓ item, every `High*` item, and every item whose impact the evidence cannot settle.
7. Scanner comparison: verdict counts by scanner severity and by rule; dependency results grouped. The last subsection, Front-end libraries, lists the libraries the scanner cannot see and the result of the lookup (`references/risk-analysis.md` §5.5). Verdict words appear only in this section.
8. Limitations: what was not covered and why.
9. Terms (§1.3 rule 5).

### 2.1 Conclusions

- Four parts, in this order; leave out a part with nothing in it:
  1. Exploitable in production now.
  2. What can be done now, without waiting for a release.
  3. What development must finish before release.
  4. What to watch at release.
- Each part starts with one sentence stating how its items were chosen. Every High and `High*` item whose production value is not Fixed or No such code appears in the first part, so its count can be checked against the summary table.
- Each line starts with its severity, and lines in a part are sorted by severity. Each line says who can exploit it, how, under what precondition (for example "knows another customer's case number"), and with what consequence; it ends with the item ID.
- Paths from the internal network and from the internet are written as separate sentences; a condition goes only on the path where it applies.
- Each "now" line names the responsible team. Check it against the details: whether it has a side effect, and whether it actually works.
- Use the same words as the details. No counts: they are in the overview.

### 2.2 Details

- Heading: `### <status> <ID> <severity> — <name>`. An item found only in development starts its name with the tag `[Development Only]`, in the heading and in the summary table.
- Then four lines, each holding only its value, with no explanation after it:

| Line | Value |
| --- | --- |
| Confidence | 0–100, as in the summary table |
| Confidence basis | What the judgment rests on: what was traced, and what is not confirmed |
| Production | As in the summary table's Production column |
| Development | The word for the development status (§1.1); with the fixing commits when fixed or partly fixed |

- Then these parts, in this order. Leave out any part with nothing in it.
  - **Problem.** What can happen, to whom, and how, in plain words. When the two versions differ, one bullet each.
  - **Remaining gap in development.** Partly fixed items only.
  - **Recommended actions.** One plain sentence on what to do first, then who does what where; give the full path of each setting operations must check. Write only what development still has to do and what other teams must do. A fix that only needs the fixed version released gets no step, except that commits which must be released together are named. No marks such as "not yet assessed by development".
  - **Evidence table.** Columns Version (Production, Development, or Both), What was seen, File, Line. State the path prefix all rows share above the table and leave it out of the File cells.
  - **Scanner table.** Headed with the scanner's name; columns Scan, Scanned version, Rule, scanner severity, Count. A scan that did not flag the item shows `—` and 0. When a later scan stops flagging it, say why, or write "Reason not checked; this does not mean fixed."
- A risk report shows no verdict, priority, action type, or reason for the severity. The scanner's own result IDs stay in the work files, where they can point whoever holds the scan report to the original.

Before handing over, run:

```text
python -I <skill>/scripts/report_check.py <report.md>
```

Then the fact check and the readability review (SKILL.md, Deliverables) read it.

## 3. Incident mode deliverables

One version folder per round under `deliverables/`, per `deliverables-guide` (template: `assets/incident-report.template.md`). File names are defaults; when translated, keep the number prefixes and order. The short version is one more file in the same folder (§4).

| File | Content |
| --- | --- |
| `README.md` | Scope, sources, reading order, time zone and line-number rules, a table defining the short names of sources (host plus log kind), environment premises; one line each on what verdicts, confidence scores, victim levels, and priorities mean; from the second round on, the background: the facts from earlier rounds this delivery depends on, in 3–5 plain sentences; the difference from the previous delivery, only when one exists |
| `00-urgent-notice.md` | One page: the answers to the reader questions in §4.1, including the host and file integrity sentence; immediate actions ordered by priority; items the operations team must confirm (about six at most) |
| `01-conclusions.md` | Impact assessment first (how serious, what was taken, what succeeded), then the host and file integrity sentence, signals, and the answer to each question |
| `02-victims.md` | Victim targets by level (`references/incident-analysis.md` §4), with verdict and confidence |
| `03-timeline.md` | From first reconnaissance to last activity, as a vertical table; cross-environment interleaving when relevant |
| `04-iocs.md` | The full current list of indicators; the ones new since the previous delivery are listed in the README's difference section |
| `05-pending-and-requests.md` | Needs confirmation items and data requests, grouped by responsible team |
| `restricted/` | The alias table, real identifiers, impersonated customers, where secrets appear in logs (file and line only, unless the user agreed to the plaintext exception in SKILL.md, Sensitive data); with a README saying it must not be passed on and recording who received it |

- A conclusion is not a retelling of known facts: answer impact first.
- Each item in victims and IOCs is one line or one short block; when a field list is needed, use verdict, confidence, scenario, location, evidence, and recommended action from the item fields above rather than a wide table.
- The timeline and the signal tables are the exception to that rule:
  - Timeline: a vertical table with time, event, and result. No diagram such as Mermaid: many viewers show it as code.
  - Signals: a table with time, inference, source, result, verdict and confidence, and evidence.
  - Confirmations that the logs show nothing go in a table of their own, never mixed with signals.
  - The source column uses the short names defined in the README.
- The impact assessment keeps the damage period apart from the period of the attack's activity. For each impact, write when it first and last happened, its peak, and whether it is still going on.
- One sentence states host and file integrity: the verdict, the confidence, which logs were checked, and the period they cover. Write it even when the verdict is No evidence.
- Every count comes from one source table and is copied from it. Before handover, compare the counts of the same event across all files.
- Raw log lines appear only in the detailed version, in `restricted/` when they hold personal data; never in the short version.
- The impact assessment, every answer to a question, and every victim item state the consequence in plain words: who did what, to what, with what result. Evidence is written in words first, then `file:line`.
- Victim headings carry the level's meaning with its code: `L1 Operated — <target>`.

## 4. Short version

One file for a reader who will act on it without the detailed version, such as management. Both modes. Templates: `assets/short-report.template.md` (default) and `assets/short-report.template.html`. Use only general field names; never copy fields from a particular system.

### 4.1 Reader questions

The first screen of the short version, and `00-urgent-notice.md` in the incident detailed version, answer these, each with a direct answer. When a question cannot be answered yet, write "Cannot tell" and what is missing.

Incident mode:

1. What happened.
2. When: the period of damage, its peak, and whether it is still going on.
3. How many people and records are affected, and what was taken.
4. Whether a host or the system was compromised, and how sure that is.
5. Whether it can still be exploited now.
6. Who must do what.

Risk mode:

1. What is the worst that can happen.
2. How many items are not yet fixed, per severity.
3. What to do first.
4. Who is responsible.

### 4.2 Layout

1. Top: a confidentiality mark, then one line with the report date, the time the data was queried, the evidence it rests on, and the baseline it is compared with.
2. First screen, in this order: status cards colored red, yellow, or green (colors only, no emoji, so they are not confused with the status legend), one paragraph of conclusion, the reader-question table, and immediate actions.
3. Status cards show counts: incident mode, affected records, people, changed data, and actions done; risk mode, items not fixed in production (production value other than Fixed and No such code) per severity, with High* apart from High.
4. Reader-question table: one row per reader question, with one sentence. In incident mode it also has a column Affected, Not affected, or Cannot tell, next to the verdict and confidence; colors follow that column, not the verdict. Write "Not affected" only for No evidence when the logs fully cover the period; with partial coverage, write "Cannot tell".
5. Incident mode, impact by data source: records, cases, and people, each marked as an exact count, an upper bound, or an estimate.
6. Incident mode, data read and data changed in separate tables. For changed data, say whether it has been restored.
7. Actions table: status (done, in progress, to do) and urgency; in risk mode, severity instead of urgency.
8. Incident mode, attack path: a diagram embedded in html, a numbered text path in md; both with a table of entry points.
9. Incident mode, timeline summary: at most 10 rows.
10. Evidence images with captions, in html only.
11. No `file:line`, no raw logs. A secret appears only as its kind and the system component where it was found.

### 4.3 Map to the detailed version

When the detailed version is also made, end with a table that maps each reader question to the section of the detailed version holding its evidence. A question the short version leaves out on purpose says so in that table.

### 4.4 Formats

- md is the default. md does not embed images; describe what an image would show in words.
- html: start from the template; fixed styles, no script, and printable on A4. Images are embedded in the file as data URIs, so the file stands alone.
- Before handover, run `scripts/report_check.py` on the file: an md short version with `--general` (it has no legend or summary table), html as it is (checked on its text). Add `--dump-text <out>`, with `<out>` outside the delivery folder, and run the short version's pre-handover check (SKILL.md, Deliverables) on both parts of `<out>`.

### 4.5 Urgent mode

In incident mode, the user may turn on urgent mode (SKILL.md, Deliverables): findings go into the short version as soon as they are found. The rules in §4 do not change.
