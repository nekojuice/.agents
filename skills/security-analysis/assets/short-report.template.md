# Short version (md)

One file, following `references/report.md` §4. Keep the section for the mode in use and delete the other. Use general field names only. No `file:line`, no raw logs, no aliases; personal data is masked by `references/report.md` §1.5, secret values never appear, and IP addresses are written in full.

Keep the timeline summary to at most 10 rows.

In the reader-question table, write "Not affected" only for No evidence when the logs fully cover the period; otherwise write "Cannot tell" and say in the sentence what is missing. For "Can it still be exploited", Affected means it still can. Card colors are words, not emoji.

## Incident mode

```markdown
# <incident> — short report

**Confidential: not to be passed on beyond the named recipients.**
Report date <YYYY-MM-DD>, version v<N>. Data queried at <time>. Based on <evidence>; compared with <baseline>.

<What this file covers and how it relates to the detailed version, in one sentence.>

## At a glance

| Affected records (red) | People (red) | Data changed (yellow) | Actions done (green) |
| --- | --- | --- | --- |
| <n> (<exact / upper bound / estimate>) | <n> (<...>) | <n> | <n> of <m> |

<One paragraph of conclusion: what happened, when, how serious, and what must happen now.>

| Question | Affected? | Verdict (confidence) | In one sentence |
| --- | --- | --- | --- |
| What happened | <Affected / Not affected / Cannot tell> | <verdict (confidence)> | <answer> |
| When | — | <verdict (confidence)> | Damage from <time> to <time>, peak <time>; still going on: <yes / no / cannot tell> |
| How many affected, what was taken | <Affected / Not affected / Cannot tell> | <verdict (confidence)> | <answer> |
| Host or system compromised | <Affected / Not affected / Cannot tell> | <verdict (confidence)> | <answer, with the logs checked and the period they cover> |
| Can it still be exploited | <Affected / Not affected / Cannot tell> | <verdict (confidence)> | <answer> |
| Who must do what | — | — | <answer> |

### Do now

1. <action> — <who>

## Impact by data source

| Data source | Records | Cases | People | Count is |
| --- | --- | --- | --- | --- |
| <source> | <n> | <n> | <n> | <exact / upper bound / estimate> |

### Data read

| What | How much | When | Verdict (confidence) |
| --- | --- | --- | --- |
| <kind of data; personal data masked> | <n> | <period> | <...> |

### Data changed

| What | How much | When | Restored | Verdict (confidence) |
| --- | --- | --- | --- | --- |
| <kind of data> | <n> | <period> | <yes / no / unknown> | <...> |

## Actions

| Action | Status | Urgency | Who |
| --- | --- | --- | --- |
| <action> | <done / in progress / to do> | <P0–P3> | <team> |

## Attack path

1. <step, in plain words>
2. <step>

| Entry point | What it allowed | Closed |
| --- | --- | --- |
| <entry, in plain words> | <...> | <yes / no / unknown> |

## Timeline summary

| Time | Event | Result |
| --- | --- | --- |
| <local time> | <what happened> | <succeeded / failed> |

## Where the evidence is

| Question | Section of the detailed version |
| --- | --- |
| <question> | <file and section, or "left out on purpose: reason"> |
```

## Risk mode

```markdown
# <project or system> — security risk summary

**Confidential: not to be passed on beyond the named recipients.**
Report date <YYYY-MM-DD>, version v<N>. Code and scans as of <date>; compared with <baseline>.

<What this file covers and how it relates to the detailed version, in one sentence.>

## At a glance

Items not fixed in production (production value other than Fixed and No such code):

| High (red) | High* (red) | Medium (yellow) | Low (green) |
| --- | --- | --- | --- |
| <n> | <n> | <n> | <n> |

<One paragraph of conclusion: the worst that can happen, in plain words, and what to do first.>

| Question | In one sentence |
| --- | --- |
| What is the worst that can happen | <answer> |
| How many items are not fixed, per severity | <answer> |
| What to do first | <answer> |
| Who is responsible | <answer> |

## Actions

| Action | Status | Severity | Who |
| --- | --- | --- | --- |
| <action> | <done / in progress / to do> | <High / High* / Medium / Low> | <team> |

## Where the evidence is

| Question | Section of the detailed version |
| --- | --- |
| <question> | <section> |
```
