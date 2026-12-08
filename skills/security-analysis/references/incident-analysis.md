# Incident mode

Logs from an incident period: answer what the attacker did, what succeeded, what data was taken, and what else must be requested, then deliver a report.

Typical evidence: web server access logs (often W3C extended format), application logs, application error logs, and database tables where the application logs its requests, sometimes with request and response bodies. Optional host evidence: command history from a compromised host, operating-system event logs. Typical architecture: several forwarding layers, such as a reverse proxy or WAF, a front-end site that forwards requests, and a back-end API.

## 1. Preparation

### 1.1 Evidence list

List the evidence before reading any of it in full:

| File | Host role | Type | Lines | Time zone | Period covered |
| --- | --- | --- | --- | --- | --- |
| `<evidence>/<host>/<file>` | Back-end API | Web server access log | `<n>` | UTC | `<start–end>` |
| `<evidence>/<host>/<file>` | Front-end site | Application log | `<n>` | Local | `<start–end>` |

- Web server access logs are often in UTC. Convert to local time, and note that one UTC day file spans two local dates.
- Record each host's own address in its log and its main client addresses, to see who forwards to whom.
- Hash every evidence file and record the hashes in the evidence list. With many files, list them grouped by source with counts and periods, and put the per-file hashes in a manifest file whose path the list cites.

### 1.2 Environment premises

Confirm with the user and write them as section 0 of the plan:

- Whether environments are isolated and whether they may reuse the same addresses. If they may, an address in one environment does not identify the same host in another.
- Whether each environment is internet-facing, and whether the attack may have hit several environments.
- Facts that can rule a hypothesis out directly: authorized scan or test schedules, and normal working hours.
- Who may run tests in each environment, and when. Production usually has no internal testing, so traffic there is rarely a colleague's test.
- The usual service regions of the system's customers, given by the user. The agent never assumes them.
- Environment facts the user states (permissions, reachability) are premises, not open questions.

### 1.3 Question list

Each question names its main source; workers answer these.

| # | Question | Main source |
| --- | --- | --- |
| 1 | Did any write endpoint (upload, create, update, delete) return 2xx? | Back-end access log |
| 2 | Where did back-end requests come from: which forwarder, which network? | Back-end client addresses |
| 3 | What did the attacker do on the front end: entry point, paths, user agent, times, forwarded or not? | Front-end access and application logs |
| 4 | Can the real source address be found (forwarded-for headers)? | Front-end application log |
| 5 | Did sensitive endpoints (personal data, identity documents, accounts, one-time codes) succeed? | Back-end access and error logs |
| 6 | Any web shell, executable upload or access, or known IOC hit? | All |
| 7 | Do actions recorded elsewhere (for example a command history aimed at this environment) have matching entries here? | Command history and access logs |
| 8 | Which customer data may have leaked? | Inference, §3.6 |

Adapt the list to the incident; keep one main source per question, except questions marked cross-source. A question about a period or an event that needs several sources is marked cross-source, with its sources listed. Each of those source workers answers it in its own section, within its own source; the dedupe worker and the orchestrator combine the sections into one answer.

## 2. Dispatch

One worker per evidence source; each writes a findings file and a CSV of attacker requests.

| Worker | Reads | Does | Writes |
| --- | --- | --- | --- |
| Front end | Front-end access and application logs | Every attacker request; forwarding targets and upstream results; real source address; IOC hits; unexpected client addresses | `findings/<front-end>.md`, `work/restricted/front-end-attacker.csv` |
| Back end | Back-end access and error logs | Every write request in the attack period and its status; client address classes; sensitive endpoint results; error log matched to access log line by line | `findings/<back-end>.md`, `work/restricted/back-end-attacker.csv` |
| Database log | Exported database log tables | Every attacker request with what it sent and what the response returned, read directly (§3.12); whether long fields were cut; response values compared with normal traffic (§3.13) | `findings/<database-log>.md`, `work/restricted/database-log.csv` |
| Cross-check | Other sources' command history and access logs | For each action aimed at this environment, find the matching access entry (±3 minutes, path or port matching): matched, not matched, or not covered by the logs | `findings/<cross-check>.md`, `work/restricted/cross-check.csv` |
| Dedupe and draft | The other workers' outputs and earlier deliveries | Classify every conclusion as new, strengthened, corrected, or already delivered; combine each cross-source question's sections; draft the deliverable files | `work/restricted/dedupe.csv`, drafts in `work/drafts/` |

Request CSVs keep raw paths and query strings, which can contain real customer identifiers, so they stay in the work area at the path the dispatch assigns (the paths above are defaults) and never go into findings or deliverables. Findings files and drafts use hash tags instead.

Plan only the source workers whose evidence exists; without host evidence there is no cross-check worker. The dedupe worker starts only after the plan's other workers finish and the orchestrator has spot-checked them. The orchestrator writes the deliverable folder from the drafts.

Findings file structure for every incident worker: a short summary; then one section per assigned question number, each with the answer in one plain sentence that states the consequence, the verdict, the confidence, and the evidence as `file:line`; then "Out of scope but adjacent"; then what was covered, what was not and why, and whether a secret or personal data appeared in tool output, and what kind.

CSV columns:

```text
front end / back end: LocalTime,UtcTime,Source,Line,Method,Path,Query,Status,TimeTaken,UserAgent,ClientAddress,Reason,Confidence[,ErrorLogLine]
database log:        LocalTime,UtcTime,Source,Line,Method,Path,Query,Status,ClientAddress,RequestSummary,ResponseSummary,Truncated,Reason,Confidence
cross-check:          SourceLine,LocalTime,Command,Target,LogMatch,MatchLine,Status,Conclusion
```

`RequestSummary` and `ResponseSummary` say in words what the request sent and the response returned, never a secret value.

The dedupe worker drafts the README's background from earlier rounds. Before handing the drafts back, it checks that each event has the same verdict, confidence, and numbers in every file.

### Verdicts

| Verdict | Meaning |
| --- | --- |
| Proven | The log shows it happened. With a request but no response content, write "Proven (request)" |
| Inferred | Several pieces of evidence point to it, without direct proof |
| No evidence | The available logs cannot decide it |
| Needs confirmation | State what is missing and who can confirm it |

Verdict and confidence go together. Inferred never scores above 89: 90 or more means direct evidence, which makes the verdict Proven. The confidence of No evidence is how sure you are that the available logs truly cannot decide it; logs that fully cover the period and show nothing score high.

Attacker requests are never identified by time alone: normal traffic runs in the same period. Combine user agent, path pattern, parameter values, and status codes, and write the basis.

A status code proves the response, not the business result. Write the level the evidence reaches: the request was seen; the upstream response is confirmed (§3.3); the business result is confirmed (application transaction records, database records, files on the host); the data content is confirmed (response content). A write or a leak is Proven only at the level that shows it; below that it is Proven (request) or Inferred, and the missing level goes to data requests.

## 3. Parsing methods

These are methods, not scripts: log formats and architectures differ per project, so write the script for the evidence at hand.

### 3.1 W3C extended format

- Take column positions from the `#Fields:` header; never hard-code them. A file may rewrite its header mid-way, so re-read it whenever it appears.
- Skip other `#` lines and blank lines; split data lines on spaces.
- Lower-case paths before comparing: attackers often send both cases.

### 3.2 User-agent fingerprints

- Group by user agent: count, time range, representative paths, confidence.
- Forged user agents (outdated versions, missing parts, a bare `Mozilla/5.0`) and script clients (HTTP libraries, command-line tools) are leads; a bare user agent needs matching paths before it decides anything.
- Count normal customers' calls to the same endpoint as a baseline, so anomalies stand out.

### 3.3 Front-end forwarding to back-end access log

- If the front-end application log records forwarding targets (an HTTP client's outgoing request line), take the method and path.
- Match back-end access lines whose client address is the forwarder on the key "UTC second + method + lower-case path", allowing ±1 second when needed. One second may hold several identical requests, so allow one-to-many. When the candidates differ in status, or normal traffic shares the key, keep the whole candidate set and cap the confidence at 69.
- Only a match supports "the upstream returned 200"; the front end's own 200 does not.

### 3.4 Error log to access log

- A failing call leaves an exception in the error log (missing field, wrong path). A 2xx in the access log with no matching exception supports that the handler returned without an exception; it does not prove the business result (background jobs, errors caught without logging).
- Exception messages often contain server paths, which help locate where a write landed.
- Error log entries may carry another request's body; match on time and path together.

### 3.5 Write behavior

- List every attacker POST, PUT, PATCH, and DELETE with 2xx.
- Look for upload → list → delete sequences; writes minus deletes gives an upper bound on files left behind.
- Access logs do not record uploaded file names, and success leaves no error entry, so the names and locations of written files are Needs confirmation, to be checked on the host.
- A single-page-app fallback returns 200 for paths that do not exist; that is not evidence a file exists.

### 3.6 Data leak inference: first-seen identifiers

Use this only when logs do not record response content; when they do, read the response directly (§3.12).

1. Find customer identifiers (case numbers, ID-number formats) in attacker requests with regular expressions; exclude the attacker's own test values.
2. For each identifier, check whether it appeared in normal traffic before the attacker first used it.
3. Find the first 2xx of each list-type endpoint, and check whether real identifiers first appear in attacker requests shortly after it.
4. Closely following, and never seen in normal traffic before: infer that the list leaked.
5. In every worker output, write identifiers as a keyed hash prefix (SKILL.md, Sensitive data); original values and the key go only to the restricted folder.

### 3.7 What each user agent obtained

Take every attacker request that matched an upstream 200 (§3.3) and count "method + normalized path" per user agent. Normalize by replacing path segments that contain digits with `{id}`.

### 3.8 Protection in log-only mode

- When a protective component (WAF, allow-list, rate limit) has a log-only mode, count its warnings inside the attack period and in normal traffic.
- Use the warnings on normal traffic to estimate what switching to blocking would affect.
- Confirm which mode production runs from the deployed version's configuration, not the main line.

### 3.9 Source address

- Find which layer overwrites the forwarded-for header and which passes it on. Taking the first value can be forged by the client.
- When every client address is a proxy, the real source can only come from the proxy or WAF logs.
- Before relying on an address, confirm how the system obtains it: some systems prefer a forwarded header the client can fill in, and a load balancer or CDN can leave only internal addresses in the log. That decides how far the address can be trusted.

An address has three uses:

1. Chaining the requests of one address over a short time into one sequence of actions. Keep the window short: mobile networks and dynamic addresses pass one address to other people over longer periods. When a session, account, or token is available, chain by that instead.
2. A context signal. An address in the usual service regions only makes a judgment of normal behavior more credible. A foreign, VPN, or data-center address only means it is worth a second look; it is not suspicious by itself.
3. Once behavior is judged suspicious, the address goes on the list of suspicious sources, with a recommendation to block it.

An address cannot show that two events come from the same person: attackers switch addresses through relays. A foreign address cannot show that an action is illegitimate: customers may be abroad or use a VPN. Blocking single suspicious addresses is short-term containment; reports never recommend blocking a whole country or region.

### 3.10 Code evidence

- For a suspected flaw, read the deployed code with `git show <deployed-ref>:<path>`, not the working tree.
- Ignore line-ending differences when comparing.

### 3.11 Host evidence (optional)

- Collection on the host is done by the user or the operations team, read-only: export original files, record the host's time zone and boot time, hash every file into a manifest, then pack and hash the package.
- Prefer exporting originals for anything to be analyzed; for yes/no questions, ask for a one-line query run on the spot and its text output.

### 3.12 Database log with response content

- Read what the response returned to decide what the attacker obtained; this is direct evidence.
- Before relying on a long field, check whether it was cut: look for truncation marks and at the length distribution. Many values of exactly the same length point to a cut.
- Tell a cut made by the export tool from a limit in the application itself. An export cut can be fixed by exporting again; an application limit means the content was never stored in full.
- Write the result in the CSV's `Truncated` column, and state in the findings which fields were cut and by what.

### 3.13 Whether a response value is a secret

- Before concluding that a response leaked a secret, compare it with the same endpoint's responses in normal traffic. A value every normal response also carries is likely a fixed message.
- The worker stops there and marks a suspected secret Needs confirmation. The orchestrator, at spot-check, reads the deployed code (§3.10) to confirm where the value comes from.

### 3.14 Meaning of actions

- Rebuild the sequence of actions first, then compare it with the normal business flow.
- Behavior decides whether actions are suspicious; the address context only adjusts the confidence.
- Examples of suspicious meaning: operating on data that does not belong to the logged-in identity, enumerating other people's numbers, fake or test values in production, attack strings in requests, skipped steps of a flow, calls to internal or administrative endpoints, unusual frequency or hours.

| Behavior | Address context | Judgment |
| --- | --- | --- |
| Normal | Foreign or VPN | Not suspicious; note it only |
| Abnormal | Usual region | Still suspicious; the region does not lower it |
| Abnormal | Foreign or data center | Suspicious; confidence slightly higher |

### 3.15 Same actor

Whether two events come from the same person is judged only from traces of behavior, with a confidence score.

| Strength | Trace | Why |
| --- | --- | --- |
| Strong | Uses information only the earlier event could have obtained, such as an account, number, or token taken then | Outsiders do not know these values |
| Strong | Reuses the same hand-typed fake values or unusual strings | Made up by the person; coincidence is unlikely |
| Medium | Repeats the same rare path, the same parameter order, or the same typos | A personal habit, but it can be imitated |
| Medium | Continues earlier progress, such as resuming where the last attempt stopped | Must be read together with the timing |
| Weak | The same public tool signature, such as a scanner's default payload or a common user agent | Anyone using the same tool leaves it |

The report has one row per pair of events: shared traces, strength, confidence, and verdict. The verdict is at most Inferred. Only the table above is fixed; everything else is the analyst's judgment, with no added scoring rows or columns.

### 3.16 Scans from an unknown source

- "Vulnerability scan" implies authorization. Without a record of authorization, write "automated scanning attack or probing against production".
- A scan carrying attack strings is suspicious by the meaning of its actions (§3.14).
- Whether it was authorized is a separate item, Needs confirmation, naming who can confirm, such as the unit that manages scanning vendors.
- Using the same tool as a known authorized scan proves only the tool. Authorization is proven only by records: the scan schedule, or the source list a vendor provides.

### 3.17 Locating addresses

- By default, never call an external lookup service. Produce a list of addresses to look up and give it to a person.
- Look up addresses yourself only with a service the user names and authorizes.
- Results the user provides are premises.
- Record who looked an address up, with which service, and on which day. Keep only the country or region, because location databases are imprecise.
- Send only addresses already judged suspicious, never ordinary customers' addresses.

## 4. Victim levels

| Level | Meaning |
| --- | --- |
| L1 Operated | Commands ran on the target, or a query response is in evidence |
| L2 Connection attempted | Connection or login attempts, outcome unknown |
| L3 Credentials leaked and reachable | Valid credentials or keys leaked, and the target is reachable |
| L4 Credentials leaked, reachability unknown | Credentials leaked; network reachability unknown |
| L5 Only reconnoitered | Appears only in scan results, configuration files, or network enumeration |

## 5. Data requests

When evidence is missing, write what to request, from whom, and which question it answers. Group requests by the responsible team.

| Data | How | Note |
| --- | --- | --- |
| Access logs of every site on each host, plus the web server's own error logs | Export originals | From before the incident to the request date; check whether bytes sent are recorded |
| Application logs | Export originals | All levels, not only errors |
| Reverse proxy or WAF access logs | Export originals | The only source of real client addresses; confirm how forwarded-for is handled |
| Operating-system event logs | A one-line filter run on the spot, text output returned | Only for yes/no answers; export the period if something suspicious appears |
| File changes | A one-line query on the spot | Given folder and period; path, size, created and modified times |
| Database log tables | Export with full field length | Some export tools cut text fields at a default length; confirm the export keeps long fields whole, and record the row count |
| Account and transaction changes | Database query | Not in logs; requested separately |
| Leaked list | The data owner answers which records the attacker's requests could have returned, from audit records, a snapshot of that time, or a reviewed read-only query | Substitute when response content is not logged. Never replay the attacker's input. State the point in time the data reflects: current data does not show what was there during the attack |

Agree in advance how logs containing secrets or personal data are transferred and stored.

## 6. Delivery

Each round's delivery is handed over when the round ends, so each round is a new version folder per `deliverables-guide`; earlier folders are never changed. Corrections to an earlier delivery go into the new delivery's difference section in its `README.md`, not into the old folder. The folder layout is in `references/report.md`.

A correction found after handover that raises urgency, for example a sign that the attack may still be going on, goes out at once as a one-page supplementary notice. It is a new version folder of its own and does not wait for the next round.
