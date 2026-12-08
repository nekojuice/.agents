# Incident deliverable folder

Create one version folder per round under `deliverables/`, named per `deliverables-guide`. Each file below opens with a line giving its date and version, then the sentence that states its scope.

## README.md

Date `<YYYY-MM-DD>`, version `v<N>`.

This folder is the `<round>` delivery for the incident on `<date>`; read `00` first, then `01`.

- Sources: `<evidence list, with hashes>`
- Reading order: `<files>`
- Times: local time `<zone>`; original timestamps kept in parentheses. Lines: `file:line`, counted by LF only (a lone CR does not start a line).
- Source short names:

| Short name | Host | Log kind | Time zone |
| --- | --- | --- | --- |
| `<name>` | `<host>` | `<log kind>` | `<zone>` |

- Environment premises: `<premises>`
- Background: `<from the second round on: the facts from earlier rounds this delivery depends on, in 3–5 plain sentences>`
- Verdicts: Proven, the log shows it; Proven (request), the request is logged but not its result; Inferred, several clues point to it; No evidence, the logs cannot decide it; Needs confirmation, someone named must check.
- Confidence: how sure the verdict is. 90–100 directly shown; 70–89 main path confirmed; 50–69 partly inferred; 30–49 indirect only; 0–29 speculation.
- Victim levels: L1 operated; L2 connection attempted; L3 credentials leaked and reachable; L4 credentials leaked, reachability unknown; L5 only reconnoitered.
- Priorities: P0 act now; P1 within days; P2 schedule; P3 when convenient.
- Difference from the previous delivery: `<only when one exists: new indicators, changed conclusions, and the previous folder's name>`

## 00-urgent-notice.md

What happened and what to do now, in one page; details are in `01`.

- What happened: `<answer>` (`<verdict>`, confidence `<n>`)
- When: damage from `<time>` to `<time>`, peak `<time>`; still going on: `<yes / no / cannot tell>`
- Affected and taken: `<answer>`
- Host and file integrity: `<verdict>`, confidence `<n>`; logs checked `<short names>`, covering `<period>`
- Can it still be exploited: `<answer>`
- Do now:
  1. P0 `<action>`
- Operations must confirm: `<item, who>`

## 01-conclusions.md

Answers to the investigation questions; victims, timeline, and indicators are in `02`–`04`.

### Impact

`<How serious, which data was taken, which operations succeeded; in plain words: who did what, to what, with what result.>`

| Impact | First | Last | Peak | Still going on |
| --- | --- | --- | --- | --- |
| `<impact>` | `<time>` | `<time>` | `<time>` | `<yes / no / cannot tell>` |

The attack's activity ran from `<time>` to `<time>`.

- Host and file integrity: `<verdict>`, confidence `<n>`; logs checked `<short names>`, covering `<period>`.

### Signals

| Time | Inference | Source | Result | Verdict and confidence | Evidence |
| --- | --- | --- | --- | --- | --- |
| `<local time>` | `<what it means>` | `<short name>` | `<succeeded / failed>` | `<verdict (n)>` | `<file:line>` |

Confirmed absent in the logs:

| What was checked | Source | Period covered | Verdict and confidence |
| --- | --- | --- | --- |
| `<activity looked for>` | `<short name>` | `<period>` | `<No evidence (n)>` |

### Question `<n>`: `<question>`

- Answer: `<one plain sentence with the consequence: who did what, to what, with what result>`
- Verdict: `<Proven / Inferred / No evidence / Needs confirmation>`, confidence `<n>`
- Evidence: `<what the log shows, in words; then file:line>`

## 02-victims.md

Targets affected, by victim level.

### L1 Operated — `<target>`

- Verdict: `<...>`, confidence `<n>`
- Scenario: `<who did what to this target, with what result>`
- Evidence: `<what the log shows, in words; then file:line>`
- Action: `<...>`

## 03-timeline.md

From first reconnaissance to last activity.

| Time | Event | Result |
| --- | --- | --- |
| `<local time>` (`<original>`) | `<what happened>`; `<file:line>` | `<succeeded / failed>` |

## 04-iocs.md

The full current list of indicators; the ones new since the previous delivery are listed in the README.

- `<type>`: `<value>` — `<where seen>`

## 05-pending-and-requests.md

Open items and data to request, grouped by responsible team.

### `<team>`

- Request `<data>`, `<how>`, answers question `<n>`.

## restricted/README.md

This folder holds real identifiers, the table from aliases to real values, and other restricted material for `<round>`; it goes only to the recipients the user names and must not be passed on.

- Received by: `<recipient, date>`
