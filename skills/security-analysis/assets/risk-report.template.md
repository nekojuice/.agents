# `<project or system>` security risk report

Date `<YYYY-MM-DD>`, version `v<N>`.

This report covers `<repositories and version>` and every item found by code review and by `<scanner>`. `<Relation to other files, for example: items present only in production are in the production report.>`

## 1. Conclusions

- Scope: `<one line>`
- Summary: `<first sentence: per severity, how many are not yet fixed in production, and how many are P0; second sentence: the worst consequence in plain words>`
- Do first:
  1. `<ID name — action>`
  2. `<ID name — action>`

## 2. Legend and premises

| Emoji | Meaning |
| --- | --- |
| ✅ | Fixed and released to production |
| 🛠️ | Fixed but not yet released |
| 🟡 | Partly fixed |
| ❌ | Not fixed |
| ⏸️ | Feature not released yet |
| ❓ | Fix status needs confirmation |

| Severity | Meaning |
| --- | --- |
| High | An outsider, or any logged-in user, can take personal data or money, change data they should not, obtain credentials that let them log in, or control a host |
| High* | Would be high, but whether it can be reached from outside is not yet confirmed |
| Medium | Needs a staff login or special conditions, or the damage is limited; for example, a staff member can see more records than their role needs |
| Low | Hard to exploit, or the impact is small; for example, an error page shows the software version |
| Informational | No direct risk; a good-practice improvement |

An item's severity is the assessment before any fix; its status shows whether it is fixed.

| Priority | Meaning |
| --- | --- |
| P0 | Act now: exploitable in production and not fixed there |
| P1 | Fix in the next release |
| P2 | Schedule |
| P3 | When convenient |

Confidence (0–100) is how sure the verdict is: 90 or more means directly shown in the code; below 50 means only indirect signs.

Locations are `file:line`, with lines counted by LF only (a lone CR does not start a line).

| Version | Reference |
| --- | --- |
| Development | `<branch and commit>` |
| Production | `<tag>` |

| Premise stated by the user | Items affected |
| --- | --- |
| `<premise>` | `<IDs>` |

## 3. Overview

| Severity | ✅ | 🛠️ | 🟡 | ❌ | ⏸️ | ❓ | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| High | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| Medium | 0 | 0 | 1 | 0 | 0 | 0 | 1 |

## 4. Summary table

| ID | Status | Name | Severity | Category | Verdict (confidence) | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | ❌ | `<what can happen, in plain words>` | High | `<plain category, for example access control>` | Confirmed (90) | P0 |
| R-02 | 🟡 | `<what can happen, in plain words>` | Medium | `<plain category>` | Partly confirmed (75) | P1 |

## 5. Details

### ❌ R-01 High — `<what can happen, in plain words>`

- Severity: High
- Verdict: Confirmed
- Confidence: 90, `<reason>`
- Scenario: `<who, under what condition, and how; not a repeat of the name>`
- Evidence: `<what the code does, in words; then the key file:line; no secret values>`
- Recommended action: `<one plain sentence on what to do; then the setting or code and the suggested value>`
- Action type: Code change
- Priority: P0
- Production: Yes
- Location: `<file:line>`, `<file:line>`
- Origin: Both
- Scan items: `<scanner result IDs, or rule and file:line>`
- Reference: `<one link; omit when none>`
- User feedback: `<omit when none>`

### 🟡 R-02 Medium — `<what can happen, in plain words>`

- Severity: Medium
- Verdict: Partly confirmed
- Confidence: 75, `<reason>`
- Scenario: `<...>`
- Evidence: `<...>`
- Recommended action: `<...>`
- Action type: Configuration
- Priority: P1
- Production: Yes
- Location: `<file:line>`
- Origin: Code review

### Needs confirmation

- `<ID>`: `<what is missing>`, `<who can confirm>`

## 6. Scanner reconciliation

| Scanner severity | Items | Confirmed | Partly confirmed | Fixed | Needs confirmation | False positive |
| --- | --- | --- | --- | --- | --- | --- |
| `<severity>` | `<n>` | `<n>` | `<n>` | `<n>` | `<n>` | `<n>` |

`<Counts by rule; dependency results grouped; libraries the scanner cannot see. Each report item lists its scan items in its Scan items field.>`

## 7. Limits

- `<what was not covered and why>`

## 8. Difference from the previous delivery

Keep this section only when an earlier delivery exists; otherwise delete it.

- New: `<IDs>`
- Status changed: `<ID: old status → new status>`
- Conclusion changed: `<ID: what changed and why>`
- Removed: `<IDs and why>`
