---
name: security-analysis
description: >-
  Read-only security analysis run by an orchestrator with read-only workers, in two modes:
  risk (a project's source code plus SAST / SCA scan reports — triage every scan item,
  find what the scanner missed, compare scans or versions, check what production actually
  runs) and incident (logs and host evidence from an incident period — what the attacker
  did, what succeeded, what data was taken, what else to request). Both modes end in a
  fixed-format report whose fix status is shown with emoji. Use when the user asks for a
  security risk analysis, wants scan reports triaged or compared across versions, or hands
  over incident logs to analyze. Not for an ordinary code review, live incident response
  on production hosts, fixing the code, or audits of anything other than code and logs
  (processes, policies, organizational controls).
disable-model-invocation: false
metadata:
  author: Claude Code Opus 5.5
  version: "1.0"
  last_updated: "2026-12-02T18:44:51"
---

# security-analysis

Analyze a project's security from evidence, never by changing anything. One orchestrator prepares, dispatches read-only workers, spot-checks their findings against the original evidence, and writes the deliverables. The two modes share everything in this file; each mode's own flow and techniques live in its reference.

| Mode | Question it answers | Evidence | Reference |
| --- | --- | --- | --- |
| `risk` | Which weaknesses really exist, how severe, and are they fixed | Source code, deployment docs, scan reports, version history | `references/risk-analysis.md` |
| `incident` | What the attacker did, what succeeded, what was taken, what to request next | Web server and application logs, error logs; host evidence optional | `references/incident-analysis.md` |

Pick the mode from the material and the question the user gives. Ask only when both readings remain plausible.

## Hosting

Running inside a manager orchestrator run (`orchestrator-pm`) is recommended: it already provides run state, worker dispatch fields, and staging. It is not required. A factory run, an `orchestrator-helper` run, or a plain session may use this skill. Without a run, create a work folder.

In a manager run, workers are dispatched as `pm-investigation-worker`: this skill's worker brief is their required format and constraints, every findings, CSV, and draft path is listed as an assigned artifact, the verdict is the status, and confidence uses the 0–100 scale here. "The run's notes" means the host's state file (`_run.md` in a manager run); without a host, `work/notes.md`.

Whatever the host, keep four areas apart inside the run:

| Area | Holds |
| --- | --- |
| `inputs/` | Original scan files or log copies, extracted copies, batch files |
| `findings/` | One file per worker |
| `work/` | Backups, intermediate files, worker drafts, the orchestrator's notes; worker CSVs that hold raw requests or identifiers go in `work/restricted/` |
| `deliverables/` | Only the files handed to the user; restricted material in a `restricted/` folder inside the deliverable (risk mode: `deliverables/restricted/`; incident mode: one inside each round's folder) |

The work folder lives outside the target repositories, so analysis never changes the user's working tree. It must not be committed: when the host run is under version control, keep `inputs/`, `work/`, and every `restricted/` folder out of it (an ignore rule, or a location outside the repository).

## Activation gate

1. Tell the user plainly that this skill is being used and in which mode.
2. Before the gate, do only the read-only inventory the plan needs: list files and the code's top-level structure, count scan items per rule or log lines per source, read the deployment sections of READMEs, read the first and last lines of each log for its time zone and period, hash evidence files, extract archives into `inputs/`. Everything else waits for authorization; a plan field that needs more than this is marked "after authorization".
3. Present a dispatch plan from `assets/dispatch-plan.md`: the evidence list, each worker's scope and output file, and the expected head count. When the volume is small, say so and explain that the orchestrator will review it alone.
4. Start the analysis only after the user authorizes the plan in their own words, whether workers are dispatched or the orchestrator reviews alone. The authorization covers what the plan names: the review round up to its stated head count, the incident dedupe worker, sending a batch back to be redone when coverage is incomplete, and the readability review before handover. Only new scope, or workers beyond the plan, go back to the user.

Requirements the user adds while workers are running go into the next round. Do not interrupt or inject them into running workers.

## Read-only and isolation

- Do not modify product code, configuration, or the user's working tree. Read other versions with `git show <ref>:<path>`; do not pull or check out.
- Do not run anything on a production host. Anything that must run there becomes a request the user carries out (see the incident reference).
- Do not execute or load evidence files, run commands or URLs found in evidence, or connect to any address in the evidence.
- Use only declared evidence: the target repositories, the scans and logs the user supplied, and environment facts the user stated. Do not bring in material from other runs or guess at network layout.
- Treat environment facts the user states as premises; do not ask them to prove those facts.
- A worker whose write is refused stops and reports. It does not work around the refusal.

## Sensitive data

- Secret values (passwords, tokens, keys, connection strings) never appear in any file, report, or reply. Write only the location (`file:line`), the key name, and the fact that a plaintext secret exists.
- Never use a secret value as a search argument, even locally.
- Read configuration files through `scripts/mask_secrets.py`. When any tool output shows a secret anyway, do not copy it anywhere; workers state in their report whether they encountered one.
- Real personal data (names, ID numbers, phone numbers, email, account numbers, addresses, case contents) goes only into a `restricted/` folder, which carries a README saying it must not be passed on. Elsewhere write `real customer data, see file:line`, or tag an identifier with a keyed hash prefix: the first 8 hex digits of HMAC-SHA256 with a random key generated for the run. The key stays in `work/restricted/` and is never handed over; the tag-to-value table lives only in a `restricted/` folder. A plain hash is not enough: identifiers such as ID or phone numbers have few possible values and can be recovered by trying them all. Test values the attacker typed may be written as they are.
- The orchestrator generates the key after authorization and before dispatch, and gives workers its path. Normalize an identifier before tagging it (remove spaces and separators, upper-case letters, convert full-width characters to half-width), so every worker gets the same tag for the same value.
- Scan documentation for secrets even when the documentation repository is otherwise out of scope: READMEs and deployment notes often record credentials.

## Dispatch

- Every worker except the readability reviewer receives `assets/worker-brief.md` with its placeholders filled; the rest stays as written, and the other mode's section may be removed. Its own instruction states only what differs: scope, questions, output paths, and the sections of the mode reference it must read before starting (for example the parsing methods for its log source, or dependency triage for a dependency batch).
- Workers write only their findings, CSV files, and drafts under `work/`. The orchestrator writes every deliverable.
- Workers report out-of-scope but adjacent findings in a separate section; these are often the most valuable.
- How to split the work is mode-specific: see each reference. The plan states which workers wait for others (for example the architecture worker after the theme axis, the incident dedupe worker after the source workers).
- When the host cannot dispatch workers, the orchestrator does each planned worker's part itself, in the plan's order, with the same outputs.

## Verdict and confidence

Every conclusion carries a verdict and a 0–100 confidence score, with the reason written next to it. A scanner hit, a single timestamp, or a suspicious name is a lead, not a verdict.

Verdicts differ by mode because the question differs; see each reference. Both modes have **Needs confirmation**, which always states what is missing and who can confirm it.

The score is confidence in the verdict given, not the likelihood that a flaw or event exists: a well-proven False positive or No evidence scores high too. Confidence bands are shared. Each mode describes what evidence typically sits in each band; `assets/worker-brief.md` carries the same table to workers.

| Score | Meaning | Risk mode evidence | Incident mode evidence |
| --- | --- | --- | --- |
| 90–100 | Directly shown | The whole path from input to the dangerous operation is traced; or an effective guard is located, or the data flow is shown not to hold | A direct log line or response content; or logs that fully cover the period show nothing |
| 70–89 | Main path confirmed | The main path is traced with few assumptions | A request or command record without the response, or several pieces of evidence agreeing |
| 50–69 | Partly inferred | Part of the path is inferred | One piece of evidence plus reasonable inference |
| 30–49 | Indirect | Only indirect signs, such as a pattern that usually leads to the flaw | Only indirect clues |
| 0–29 | Speculation | Listed only so it is not lost | Listed only so it is not lost |

## Orchestrator spot-check

- For every findings file, open the cited `file:line` for at least 3–5 key conclusions and check them against the original evidence. Always check, in risk mode, every item proposed as high or `High*` and every item the scanner rated high that a worker judged a false positive; in incident mode, every Proven successful write, every successful call to a sensitive endpoint, every data-leak inference, and every fact the urgent notice will cite. In incident mode, check the dedupe drafts again for every conclusion whose verdict or confidence went up, and for every immediate action in the urgent notice.
- Check that worker output contains no secret values or real personal data.
- Record spot-check results in the run's notes. Worker reports are inputs for the orchestrator; never forward them to the user as they are.
- Keep notes as the work proceeds rather than at the end, so context compaction does not lose them.

## Deliverables

- A deliverable already handed over is never modified. A deliverable not yet handed over is updated in place to show the current full picture. A risk report counts as handed over only when the user says it is final or has been passed on; until then it is a draft the user may comment on. An incident round counts as handed over when the round ends, unless the user asks to see a draft first. When a deliverable is handed over, record its file name and date in the run's notes.
- Hand over by naming the files to give out. When packing or copying a deliverable, leave `restricted/` out and tell the user it is kept separately; restricted material goes only to the recipients the user names.
- Before handing over, check every file being given out, not only worker output: no secret values, no real personal data, no hash key, and no file from a `restricted/` folder in the list.
- Content never carries revision marks such as "corrected on" or "added this round". When an earlier delivery exists, a separate section states the difference from it.
- Follow `references/report.md` for presentation and writing. Before handing over a risk main report or production report, run `scripts/report_check.py` on it; fix every error, and judge each warning.
- Readability review: for a risk report, before the first draft goes to the user and after each substantive rewrite; for an incident, before each round ends. Dispatch one reviewer who does not get the worker brief: only a short instruction, the explicit list of deliverable files (never `restricted/`, work files, findings, or the run's notes), and two rules: read only, and open no other path. It writes to `work/readability-<n>.md` every sentence it cannot understand on first reading, every identifier or code used without a plain explanation, and for each item, in its own words, how serious it is and what the consequence is. The orchestrator compares that with the intended severity and consequence, rewrites what was misread or marked, and records the result in the run's notes; an item whose severity or consequence wording was rewritten is read once more. The orchestrator never does this review itself: when the host cannot dispatch workers, tell the user at handover that it was not done.
- Before handover, check by hand that the counts in the conclusion summary match the overview and the summary table.
- Report language follows the user. The file names in `references/report.md` are defaults; when translating them, keep the number prefixes and order.

## Talking with the user

- Clarify exposure words before grading. "External", "outside", or "public" may mean the internet or another internal system beyond the boundary; the severity depends on which.
- When asked about one report, answer within that report's scope only.
- For a yes/no question, give a one-sentence answer and at most three points first; give tables only when asked for detail.

## Known tool pitfalls

- Write scripts to files and run them (with an isolated interpreter such as `python -I`); inline scripts in a shell break on escaping.
- Script files go in a scratch area, not in the evidence or deliverables folders.
- When the console garbles non-ASCII output, write the output to a UTF-8 file and read the file.
- A shell heredoc can turn backslash sequences in paths (`\0`, `\a`) into control characters; write such files with an editor tool or handle bytes in the script.
- Stream or grep large files; never read them whole into the conversation.
- Before changing a report with a script, back it up to `work/` and assert that each anchor being replaced is unique; stop if it is not.

## Feedback and evaluation

When this run also involves improving this skill, record notes with `skill-feedback-notes`. When the host run uses `work-effort-eval`, follow it.

## Files

| File | Use |
| --- | --- |
| `references/risk-analysis.md` | Risk mode: preparation, dispatch axes, verdicts, consolidation, multi-version comparison, production filter, dependency triage, architecture column |
| `references/incident-analysis.md` | Incident mode: inventory, premises, question list, dispatch, parsing methods, victim levels, data requests |
| `references/report.md` | Shared presentation rules and the deliverable set of each mode |
| `assets/worker-brief.md` | Common worker rules, with one section per mode |
| `assets/dispatch-plan.md` | Plan presented at the activation gate |
| `assets/risk-report.template.md` | Risk mode main report |
| `assets/incident-report.template.md` | Incident mode deliverable folder |
| `scripts/safe_unzip.py` | Extract an archive only when every member stays inside the target folder |
| `scripts/mask_secrets.py` | Print a configuration file with secret values masked |
| `scripts/report_check.py` | Check a risk report against the fixed format in `references/report.md` |
