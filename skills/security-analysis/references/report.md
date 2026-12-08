# Reports

Presentation rules shared by both modes, then the detailed version's file set for each mode, then the short version. The reader is someone who must act on the result, not someone who followed the work. Readers are worst at cross-referencing tables, so every item must be readable where it stands.

## 1. Shared rules

Rules 1, 6, 7, 9, and 10 apply to every deliverable in both modes. Rules 2–5 and 8 apply to deliverables that list items with a fix status: the risk main report and production report. Incident deliverables have no fix status; their items follow §3. The writing rules in §1.3 apply to every deliverable in both modes. The short version follows §4.

1. **One screen of conclusions first.** Scope in one line; the risk or impact summary; a short list of what to do first (about six items at most). A reader who stops here knows how serious it is and what to do.
2. **One status legend.** Fix status is shown with emoji, defined once in a legend near the top, and used the same way in the summary table and in detail headings. Fix status is separate from the verdict.
3. **A narrow summary table.** Columns in this order: ID, status, name, severity, category, verdict with confidence, priority. The header cell `ID` stays literal in every language. There is no location column; all locations are in the details. No long text in cells.
4. **One self-contained section per item.** Heading: status emoji, ID, severity, a dash, then the name (`### ❌ R-01 High — <name>`), so the severity shows without reading further. The name says what can happen in plain words. Under it a fixed field list (below). The section repeats severity, verdict, confidence, and status, so the reader never needs the summary table to understand it. No wide tables in details.
5. **One file holds the items.** Do not put the same items into a parallel CSV or a second file the reader must compare with.
6. **No process internals.** No worker names or codes, round codes, run paths, or work-file lists. The origin of an item is written as code review, scanner, or both. Work files stay in the run's notes. No sentences about the reasoning, such as "judging from …" or "after rechecking …": write the conclusion only. No reference to a section the report does not have, and no link to a file outside the delivery, such as a query script or a download path on a back-office system.
7. **No revision marks.** Text states only the current conclusion, never "corrected on", "added this round", or inline change tags. When an earlier delivery exists, a separate section "Difference from the previous delivery" lists what changed; without one, the section is absent.
8. **Counts come from the summary table.** Never type counts by hand; the counts in the conclusion summary (§2) are copied from the overview and the summary table and checked by hand before handover. `scripts/report_check.py` checks that the overview counts equal the table. The overview header is severity, the status emoji in legend order, then total; a total row is optional.
9. **Each file states its scope first.** Each deliverable opens with its date and version line (`deliverables-guide`); the first sentence after it says what it covers and how it relates to the other files (for example: "Every item here is already fixed in development and takes effect on release; shared problems are in the main report").
10. **No secret values, no real personal data** outside the restricted folder. In the detailed version, real identifiers appear as simple aliases such as "Case 01", never as hash tags (SKILL.md, Sensitive data). In the short version, personal data is partly masked by §1.5, and secret values never appear. IP addresses are shown in full in every version. A `file:line` locates evidence for whoever holds it; it is not a link the reader must open.

### 1.1 Status legend

| Emoji | Meaning |
| --- | --- |
| ✅ | Fixed and released to production |
| 🛠️ | Fixed but not yet released |
| 🟡 | Partly fixed |
| ❌ | Not fixed |
| ⏸️ | Feature not released yet |
| ❓ | Fix status needs confirmation |

Write the legend in the report's language. List only the emoji the report uses, and use no emoji outside this set.

### 1.2 Item fields

| Field | Content |
| --- | --- |
| Severity | High, High* (conditional, see the risk reference), Medium, Low, Informational; with the reason when it differs from the scanner |
| Verdict | The mode's verdict label |
| Confidence | 0–100 and the reason |
| Scenario | One plain sentence that adds what the name leaves out: who, under what condition, and how. It does not repeat the name. Name "Anyone logged in can download other customers' files"; scenario "A logged-in customer changes the file number in the download address and receives another customer's file" |
| Evidence | What the code, configuration, or log shows, in words, then the key `file:line`; no secret values |
| Recommended action | First one plain sentence on what to do; then the setting or code to change and the suggested value, who does what where |
| Action type | Code change, configuration, deployment or operations, process or policy, accept the risk |
| Priority | P0 act now: exploitable in production and not fixed there; P1 fix in the next release; P2 schedule; P3 when convenient. The orchestrator sets it at consolidation; when it differs from what the severity suggests, give the reason |
| Production | The production filter result (`references/risk-analysis.md` §5.2), risk mode only |
| Location | Every location as `file:line`; with more than about five, first say how many and that they follow the same pattern |
| Origin | Code review, scanner, or both |
| Scan items | The scanner's own identifiers of the scan items merged into this item (result ID, or rule plus `file:line`), so a reader holding the scan report can find them; omit when the origin is code review only |
| Reference | At most one link; omit when there is none |
| User feedback | What the user said about this item; omit when there is none |

Fields follow the order of this table. Keep the first three fields as severity, verdict, confidence, and scenario fourth. Write each value's word or number first (`High, reason`; `Confirmed`; `90, reason`), without bold or code formatting. `scripts/report_check.py` compares them with the summary table, whose verdict cell is written `Confirmed (90)`.

### 1.3 Writing

The reader must understand each item without reading code or opening links.

1. **Plain words before identifiers.** A method, class, endpoint, file, scanner rule, weakness category number, or vulnerability ID never stands alone as an explanation. First say in plain words what the system does, then give the identifier where the reader needs to find it. Identifiers belong in Evidence, Location, Scan items, and the second half of Recommended action; the name, category, and scenario read without them.
2. **Few references.** An item is understood without opening any link. At most one link per item, in its Reference field.
3. **Evidence in words.** Describe what the code or log shows, then cite the key `file:line`, a few at most; the full list is in Location. Quote code only when a few lines show the flaw directly.
4. **One main fact per sentence.** At most one condition, placed first: "Only staff logged in to the back office can …". No inserted parentheses and no double negatives. The scenario is the one sentence allowed to combine who, condition, action, and consequence. The fixed parentheses for original timestamps, confidence, and verdict labels are not insertions.
5. **Standard terms, explained where used.** Use widely used industry names, and keep them out of the name and the scenario. When a term appears in an item, add one plain sentence saying what it means the first time it appears in that item, so each item stands alone. No glossary section.
6. **Codes are explained in the deliverable.** Every code the reader meets, such as priorities P0–P3, confidence scores, or victim levels L1–L5, is explained in one line in the legend or the README.
7. **One language.** Fixed labels (verdicts, severities, field names) use one consistent set of words in the report's language.

| Instead of | Write |
| --- | --- |
| Name: `` `FileService.Get()` missing authorization `<rule ID>` `` | Name: Anyone logged in can download other customers' files |
| Evidence: `` `id` flows from the query string into `Find(id)` with no ownership check, see `<link>` `` | Evidence: The download address takes a file number and returns the file without checking who owns it. `<file:line>` |
| Because the check, which only runs when the request carries an admin flag, is skipped otherwise, any caller can … | The server checks permissions only when the request carries an admin flag. Without the flag, any caller can … |

### 1.4 Severity definitions

Define severity by consequence and by who can cause it, in the legend section of the report. Defaults, adjusted to the system when needed:

| Severity | Meaning |
| --- | --- |
| High | An outsider, or any logged-in user, can take personal data or money, change data they should not, obtain credentials that let them log in, or control a host |
| High* | Would be high, but whether it can be reached from outside is not yet confirmed |
| Medium | Needs a staff login or special conditions, or the damage is limited; for example, a staff member can see more records than their role needs |
| Low | Hard to exploit, or the impact is small; for example, an error page shows the software version |
| Informational | No direct risk; a good-practice improvement |

An item's severity is the assessment before any fix; its status shows whether it is fixed.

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
| Main report | All items except those that belong only in the production report, with development as the baseline; status and placement follow `references/risk-analysis.md` §6, and each item's Production field shows where it applies | Always |
| Production report | Only items present in production but already fixed in development; no overlap with the main report. Same structure as the main report, sections 1–5 and 7; its first sentence says every item is already fixed in development and takes effect on release | When production differs from development |
| Architecture column | `references/risk-analysis.md` §7 | Only when the user asks |
| Short version | §4 | When the user chooses it, or has not chosen a version |

Main report sections (template: `assets/risk-report.template.md`):

1. Conclusions: scope; risk summary, whose first sentence gives, per severity, how many items are not yet fixed in production (every status except ✅) and how many are P0, and whose second sentence states the worst consequence in plain words; top-priority list.
2. Legend and premises: status legend, severity definitions (§1.4), priority definitions, the meaning of the confidence score in one line, the line-number rule (`file:line` counted by LF only), versions compared, environment premises the user stated and the items they affect.
3. Overview: counts by severity and status, taken from the summary table.
4. Summary table.
5. Details: one section per item, in the same order as the summary table: priority, then severity. IDs are assigned in this order at the first delivery and never renumbered afterwards; new items take the next free number, and items that no longer hold are listed as removed in the difference section. Items marked Needs confirmation are collected again at the end of the details as a list of what is missing and who can confirm, citing item IDs.
6. Scanner reconciliation: verdict counts by scanner severity and by rule; dependency results grouped; libraries the scanner cannot see. Which scan items went into which report item is in each item's Scan items field.
7. Limits: what was not covered and why.
8. Difference from the previous delivery, only when one exists.

Before handing over, run:

```text
python -I <skill>/scripts/report_check.py <report.md>
```

Then the readability review (SKILL.md, Deliverables) reads it.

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
3. Status cards show counts: incident mode, affected records, people, changed data, and actions done; risk mode, open items per severity and P0.
4. Reader-question table: one row per reader question, with one sentence. In incident mode it also has a column Affected, Not affected, or Cannot tell, next to the verdict and confidence; colors follow that column, not the verdict. Write "Not affected" only for No evidence when the logs fully cover the period; with partial coverage, write "Cannot tell".
5. Incident mode, impact by data source: records, cases, and people, each marked as an exact count, an upper bound, or an estimate.
6. Incident mode, data read and data changed in separate tables. For changed data, say whether it has been restored.
7. Actions table: status (done, in progress, to do) and urgency.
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
