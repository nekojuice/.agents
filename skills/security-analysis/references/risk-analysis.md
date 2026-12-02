# Risk mode

Source code plus scan reports: decide for every item whether the weakness really exists, grade it, say how to fix it, and track whether it is fixed in development and in production.

Scan reports are leads and a coverage check, not the main list. Scanners produce many false positives, and serious problems are often found only by reading the code along the axes below.

## 1. Preparation

1. **Scope.** List the target repositories, read-only reference repositories, and excluded folders (build output, third-party packages, tests, a separate documentation repository). Documentation is still scanned for secrets (see SKILL.md, Sensitive data).
2. **Topology first.** Before the first dispatch, read the deployment sections of the READMEs and deployment notes and draw the components, hosts, and who calls whom. Severity depends on reachability, so this is a default step.
3. **Archives.** Extract zip archives with `scripts/safe_unzip.py`. For other formats, list the members first (`tar -tf`), check every path the same way, and extract into an empty folder; or ask the user for a zip export. Convert PDF reports to text. Prefer the CSV export: PDF exports often drop low and informational items.
4. **Which code was scanned.** Record the branch and scan time, then infer the matching commit: sample items and check that the reported line still holds the reported code at that commit.
5. **Stable IDs.** Sort items by severity, rule, file, and line, then number them (`SAST-0001`, `SCA-001`) for internal tracking. Keep the scanner's own identifier beside each number (its result ID, or rule plus `file:line` when it has none); reports cite the scanner's identifier, because readers holding the scan report cannot see the internal numbers. Internal numbers belong to one scan; pairing across scans uses the key in §5.1, never the number. Batch items by rule so that one worker judges all items of a rule consistently.
6. **Field map.** Scanners name their export columns differently. Before parsing, fill this map for the scanner at hand and keep it in `work/`:

| Generic field | Meaning |
| --- | --- |
| severity | Scanner severity |
| rule | Rule or query name |
| source file, source line, source name | Where tainted input enters |
| sink file, sink line, sink name | Where it reaches the dangerous operation |
| status | Scanner triage status, if any |
| package, version, vulnerability ID | Dependency findings |
| fixed version, exploit flags | Dependency findings, if the scanner provides them |

## 2. Dispatch

Run the first round in parallel.

| Group | Split | Purpose |
| --- | --- | --- |
| Module axis | One worker per module group, reading every category in its area | Depth |
| Theme axis | Three workers across the whole project: access control and authentication; injection and input handling; secrets, cryptography, logging, and headers | Breadth and consistency |
| Scan triage | One batch per rule, roughly one rule per batch; dependency findings as their own batch | A verdict for every scan item |
| Architecture (optional) | Endpoint audience and call relations, built on the theme axis's endpoint authorization list | Material for the architecture column; only when the user asks for it |

- Every code area is read at least once by each axis. Agreement between the axes raises confidence.
- Scale the head count with code size: module axis one worker per module group, theme axis fixed at three, scan triage one batch per rule (merge rules with few items). When the total gets large, merge module groups and rule batches first, and state in the plan what was merged and why.
- The dependency batch also inventories what the scanner cannot see: front-end library files copied into the repository by hand or by a non-package-manager tool.

## 3. Verdicts

| Verdict | Meaning |
| --- | --- |
| Confirmed | Code or configuration shows the flaw exists and outside input can trigger it |
| Partly confirmed | The flaw exists but exploitation is limited or the impact is lower; state why it was downgraded |
| False positive | The data flow does not hold, the hit came only from a name (password, token, id), or an effective guard exists; point to the guard |
| Fixed | Scan triage only: the scanned item is already fixed in the baseline version; cite the commit |
| Needs confirmation | Runtime, deployment, or business information is missing; state what and who can confirm |

- Report items use Confirmed, Partly confirmed, or Needs confirmation: the verdict says whether the flaw existed, and whether it is fixed shows in the fix status (§6). The verdict is judged on the version where the flaw is or was last present: development while it is still there, otherwise production or the earlier version compared.
- **Severity** is re-graded (high, medium, low, informational): workers propose a grade, and the orchestrator settles it during consolidation. Grade from exploitability (login needed, reachable from the internet, back-office only) and impact (personal data, money, host control). Write the reason when it differs from the scanner.
- **Conditional high (`High*`).** When a confirmed flaw's exploitability depends on topology that is not yet known, keep it high, mark it `High*`, and list it under Needs confirmation. Missing information never lowers a grade.
- **Unused is not retired.** A service still running is graded as live.
- **Before saying "not in the repository",** search history for deletions (`git log --diff-filter=D`, commit messages about removal) and analyze the commit before removal.
- Recent fix commits and earlier investigations are leads; the verdict comes from the baseline source.
- An item for a target about to be retired stays in findings; the deliverable gets one line saying so.

## 4. Consolidation and review

1. **Coverage.** Every scan item must end with a verdict. Expand ID ranges written by workers (`SAST-0001–0005`), list the items that have none, and send them back before consolidating.
2. **Merge.** Merge findings that share a root cause or location into one report item (`R-01`…). Keep the origin as code review, scanner, or both.
3. **Spot-check** high-severity items by opening the source: authorization attributes, conditions, path composition.
4. **Review round.** Send only three kinds of items to independent reviewers: items where the axes disagree, high-severity items from a single source, and Needs confirmation items the source code could settle. Group them by attack surface (internet-reachable chains, back-office or single-source) and ask the reviewer to answer the exploitation preconditions. Reviewers get the worker brief too, and return per item: the preconditions for exploitation, the verdict, the confidence, and the evidence as `file:line`.

## 5. Multi-version work

### 5.1 Comparing two scans

1. Pair each new item with an old one on the exact key (rule, source file, line, name, sink file, line, name).
2. Pair the rest on the same key without line numbers, choosing the nearest lines; mark these "moved".
3. Classify as new, gone, or still present. Carry over an old verdict only when the pair is unique; when one new item could match several old ones, or the reverse, dispatch it.
4. Dispatch only: new items; ambiguous pairs; gone items whose old verdict was not false positive (confirm the fix is real); still-present items whose files changed, or whose path from input to sink depends on configuration, authorization, or dependencies that changed. Re-check a random sample of old false positives.

### 5.2 Production filter

A development-branch result is not a production risk. Judge every item against the current production tag, development, and, when relevant, an earlier production version used as a comparison point. Read each with `git show <ref>:<path>`.

Which version each environment runs is a premise the user states (plan section 0); a tag in the repository is not proof that it is deployed. When environments run different versions, judge each and name the environments in the Production field. When the deployed version is unknown, or the fix is configuration whose deployed value differs from the repository or cannot be read, the production result is Needs confirmation and the status is ❓ (§6).

| Result | Meaning |
| --- | --- |
| Yes | Present in production |
| Hot-fixed | Present before, fixed in production |
| Development only | Present only in development |
| Unreleased feature | The code path is not released yet |
| No | Not present |

### 5.3 Incremental merge

When the development branch moves on, workers read only `old-baseline..new-baseline` and fill four fixed tables:

| Table | Columns |
| --- | --- |
| Effect on existing items | ID, effect, new status, evidence `file:line` |
| New risks | The findings table columns from the worker brief |
| Production items waiting for release | ID, fixing commit, release that will carry it |
| Effect on counts | Severity × status, before and after |

 If the report has not been handed over yet, the orchestrator rewrites the matching sections in place; nothing is appended at the bottom. If it has been handed over, write a new report showing the full current picture, with a "Difference from the previous delivery" section.

### 5.4 Dependency triage

For each dependency finding, answer:

1. Which version is actually resolved: read it from what the build resolved or shipped (lock file, resolved dependency list, build output, published package), then use the declarations to explain where it comes from. Resolution rules differ by package manager; without a resolved record, say so as a limit.
2. Is the vulnerable function reachable: search the code for the vulnerable API, and consider frameworks and other dependencies that call it indirectly. "No call found" is not proof of "unreachable"; only evidence that the path cannot run supports a downgrade.
3. Is it used only in development or build.
4. Does it belong to an unreleased feature.

Summarize dependency results back into the main report.

## 6. Fix status

Fix status is separate from the verdict: the reader wants to see at a glance whether the code has improved. Anything already done in production counts as fixed. The emoji legend is in `references/report.md`. Decide status and placement from this table; write the production filter result (§5.2) in the item's Production field.

| Development | Production | Status | Goes in |
| --- | --- | --- | --- |
| Flaw present | Present, or development only | ❌ | Main report |
| Partly fixed | Any | 🟡 | Main report |
| Flaw present in a code path not yet released | Not released | ⏸️ | Main report |
| Fixed | Still present | 🛠️ | Production report; main report only when no production report is written |
| Fixed | Fixed, including hot-fixed | ✅ | Main report |
| Cannot be determined | — | ❓ | Main report, and listed under Needs confirmation |

## 7. Architecture column (optional)

Write only when the user asks. It is a higher level of abstraction than the weakness report, so it is a separate file and does not cite individual item IDs; the per-endpoint mapping stays in findings.

1. Current architecture: deployment and call diagram, component table, endpoint audience (customers, staff, system-to-system, no caller).
2. Design problems and direction: problem, current state, risk, direction, priority.
3. Target architecture in three fixed parts:
   - Long-term architecture, the default: if it can be reached now, go straight to it.
   - Acceptable short-term architecture: per item the long-term way, the short-term way, the condition for falling back, residual risk, and when to catch up.
   - Bottom line that must never be crossed.
4. Roadmap: each stage with its long-term path and its fallback path.
5. Open decisions.

Rules:

- Data stores (databases, file storage) are first-class components, drawn inside their host, with a row at every layer.
- Several sites on one host: state the isolation premises (separate run-as identities, no shared-group ACLs, separate decryption keys and temp folders, local calls still authenticated) and what isolation cannot stop (privilege escalation, one site starving another).
- Define each architecture term (for example BFF) at first use and map it to the project's own component names.
- Diagrams show only components and calls; status and schedule go in tables. Group by host, not by lifecycle. Do not put ambiguous exposure words on a diagram. In Mermaid, quote every label (`id["label"]`, `-->|"label"|`) and render the diagram before delivery.
