# `<project name>` security risk report

Date `<YYYY-MM-DD>`, version `v<N>`.

This report lists the security risks of `<project name>` in production and development and their fix status.

## 1. Conclusions

**Exploitable in production now**

`<How the items in this part were chosen, for example: every High and High* item whose production value is not Fixed or No such code; the count matches those rows of the summary table.>`

- High: `<who can exploit it, how, under what precondition, with what consequence>` (R-01)
- High: `<from the internal network: who, how, consequence>`. `<From the internet: the condition, then who, how, consequence>` (R-02)

**Can be done now, without waiting for a release**

`<How the items in this part were chosen>`

- High: `<team>` `<does what>`; `<side effect, or none>` (R-01)

**Development must finish before release**

`<How the items in this part were chosen>`

- Medium: `<what is still missing>` (R-03)

**Watch at release**

`<How the items in this part were chosen>`

- High: `<for example, commits that must be released together>` (R-02)

## 2. Scope

| Item | Content |
| --- | --- |
| Repositories | `<repositories>` |
| Production | `<branch or tag>`, commit `<commit>` |
| Development | `<branch or tag>`, commit `<commit>` |
| Scans | `<scanner>`, `<scan date>`, scanned version `<commit>` |
| Out of scope | `<excluded folders or systems>` |

## 3. Legend and premises

| Emoji | Meaning |
| --- | --- |
| ✅ | Fixed |
| 🛠️ | Fixed in development, not yet in production |
| 🟡 | Partly fixed |
| ❌ | Not fixed |
| ⏸️ | Feature not released yet |
| ❓ | Cannot tell |

The Status column shows development. The Production column and the Production and Development lines use words: Not fixed, Partly fixed, Cannot tell, Fixed, or No such code when production does not have the feature or the flawed code; the Development line may also be Feature not released yet. An item found only in development is tagged `[Development Only]`.

| Severity | Meaning |
| --- | --- |
| High | An outsider, or any logged-in user, can take personal data or money, change other people's or the system's data, obtain credentials that let them log in, or control a host. Credentials for a non-production environment are graded by what that environment allows, and the item says which environment they log in to |
| High* | Would be high if it can be reached from the internet, which is not yet confirmed. If it can, it is high; if only the internal network can reach it, it is medium. It can be reached from the internet only when `<allowlist>` lists the path and `<feature switch>` is on |
| Medium | Needs a login with a particular role in `<site name>`, or special conditions; or the damage is limited; or users can change only their own data; or it affects only whether the service is available. For example, a `<role name>` user can see more records than the role needs |
| Low | Hard to exploit, or the impact is small; for example, an error page shows the software version |
| Informational | No direct risk; a good-practice improvement |

An item's severity is the assessment before any fix; its status shows whether it is fixed. When the gaps in the two versions differ in severity, the item takes the higher.

Confidence (0–100) is how certain the risk judgment is, independent of fix status: 90 or more means directly shown in the code; below 50 means only indirect signs.

| Detail field | Meaning |
| --- | --- |
| Confidence basis | What the judgment rests on: what was traced, and what is not confirmed |
| Production | Status in production, `<production version>` |
| Development | Status in development, `<development version>`, with the fixing commits |
| Remaining gap in development | What development still lacks; partly fixed items only |
| Version | In the evidence table: Production, Development, or Both |
| Line | Counted by LF only; a lone CR does not start a line |
| Count | In the scanner table: how many scan items of that rule the scan reported for this item |

| Premise stated by the user | Items affected |
| --- | --- |
| `<premise>` | `<IDs>` |

## 4. Overview

| Severity | ✅ | 🛠️ | 🟡 | ❌ | ⏸️ | ❓ | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| High | 0 | 1 | 0 | 1 | 0 | 0 | 2 |
| Medium | 0 | 0 | 1 | 0 | 1 | 0 | 2 |

## 5. Summary table

| ID | Status (development) | Name | Severity | Production | `<scanner>` severity | Confidence | Category |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | ❌ | `<what can happen, in plain words>` | High | Not fixed | High | 90 | `<plain category, for example access control>` |
| R-02 | 🛠️ | `<what can happen, in plain words>` | High | Not fixed | Critical 1, High 20 | 85 | `<plain category>` |
| R-03 | 🟡 | `<what can happen, in plain words>` | Medium | Partly fixed | — | 75 | `<plain category>` |
| R-04 | ⏸️ | [Development Only] `<what can happen, in plain words>` | Medium | No such code | — | 80 | `<plain category>` |

`<Why any ID is missing, for example: R-05 was merged into R-01.>`

## 6. Details

### ❌ R-01 High — `<what can happen, in plain words>`

- Confidence: 90
- Confidence basis: `<what was traced, and what is not confirmed>`
- Production: Not fixed
- Development: Not fixed

**Problem**

`<What can happen, to whom, and how, in plain words. A term's meaning in a sentence of its own.>`

**Recommended actions**

1. `<one plain sentence on what to do; then who does what where, with the full path of each setting to check>`

**Evidence** (paths under `<common prefix>`)

| Version | What was seen | File | Line |
| --- | --- | --- | --- |
| Both | `<what the code does, in words; no secret values>` | `<file>` | `<line>` |

**`<scanner>` scans**

| Scan | Scanned version | Rule | `<scanner>` severity | Count |
| --- | --- | --- | --- | --- |
| `<scan date>` | `<commit>` | `<rule>` | High | `<n>` |
| `<later scan date>` | `<commit>` | `<rule>` | — | 0 |

`<Why the later scan stopped flagging it; or: Reason not checked; this does not mean fixed.>`

### 🛠️ R-02 High — `<what can happen, in plain words>`

- Confidence: 85
- Confidence basis: `<...>`
- Production: Not fixed
- Development: Fixed, `<commit>`, `<commit>`

**Problem**

`<...>`

**Recommended actions**

1. Release `<commit>` and `<commit>` together; `<what breaks when only one is released>`

**Evidence** (paths under `<common prefix>`)

| Version | What was seen | File | Line |
| --- | --- | --- | --- |
| Production | `<...>` | `<file>` | `<line>` |
| Development | `<...>` | `<file>` | `<line>` |

**`<scanner>` scans**

| Scan | Scanned version | Rule | `<scanner>` severity | Count |
| --- | --- | --- | --- | --- |
| `<scan date>` | `<commit>` | `<rule>` | Critical | 1 |
| `<scan date>` | `<commit>` | `<rule>` | High | 20 |

### 🟡 R-03 Medium — `<what can happen, in plain words>`

- Confidence: 75
- Confidence basis: `<...>`
- Production: Partly fixed
- Development: Partly fixed, `<commit>`

**Problem**

- Production: `<...>`
- Development: `<...>`

**Remaining gap in development**

`<what development still lacks>`

**Recommended actions**

1. `<...>`

**Evidence** (paths under `<common prefix>`)

| Version | What was seen | File | Line |
| --- | --- | --- | --- |
| Both | `<...>` | `<file>` | `<line>` |

### ⏸️ R-04 Medium — [Development Only] `<what can happen, in plain words>`

- Confidence: 80
- Confidence basis: `<...>`
- Production: No such code
- Development: Feature not released yet

**Problem**

`<...>`

### To confirm

- R-01: `<what is missing>`, `<who can confirm>`

## 7. Scanner comparison

| `<scanner>` severity | Items | Confirmed | Partly confirmed | Fixed | Needs confirmation | False positive |
| --- | --- | --- | --- | --- | --- | --- |
| `<severity>` | `<n>` | `<n>` | `<n>` | `<n>` | `<n>` | `<n>` |

`<Counts by rule; dependency results grouped by package.>`

### Front-end libraries

| Library | Version | Identified by | Advisories that apply | Sources checked |
| --- | --- | --- | --- | --- |
| `<name>` | `<version>` | `<file header, or file hash>` | `<advisory IDs, or none>` | `<databases, with the number of results from each>` |

`<Withdrawn advisories, named and not counted. Maintenance status, such as no longer maintained, noted apart; it is not a vulnerability.>`

## 8. Limitations

- `<what was not covered and why>`

## 9. Terms

| Term | Meaning |
| --- | --- |
| `<security or process term a reader may not know>` | `<one plain sentence>` |
