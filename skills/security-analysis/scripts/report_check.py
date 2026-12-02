"""Check a risk report against the fixed format in references/report.md.

Usage: python -I report_check.py <report.md>

Reads only; never changes the report. Checks:
  1. Every summary-table ID has exactly one detail section, and every detail section
     has a summary-table row.
  2. Status emoji, severity, verdict, confidence, and priority agree between the summary
     row and the detail section.
  3. Every status emoji used is in the report's legend, and the legend uses only the
     standard set.
  4. Overview counts (severity x status) equal the counts computed from the summary
     table, each row's total equals its cells, every row has as many cells as the header,
     and each severity has one row.
     A total row (Total, 合計) must equal the column sums.
  5. Warnings, to be judged by a person: process internals (run paths, findings or
     work folders, worker or round codes) and revision marks.

Structure it relies on, independent of the report's language:
  - Legend: a table whose first column holds only status emoji.
  - Summary table: the first table whose first header cell is "ID" (keep it literal;
    編號 is also accepted); columns in order
    ID, status, name, severity, ...
  - Overview: a table whose header cells, between the first and the last, are all
    status emoji; the first column is severity, the last is the total.
  - Details: headings "### <emoji> <ID> <severity> — <name>", whose severity must equal the
    summary's (the dash may be —, –, -, or －, with or without spaces); a name that looks
    like code (backticks, "name()", dotted or snake_case names, camelCase or PascalCase,
    paths, weakness category numbers) gets a warning, in the heading and in the summary
    table, and so does a heading name that differs from the summary's. Product names
    such as iPhone can match; judge each warning. The fourth bullet should be the
    scenario. The first bullet "- <label>: <severity>",
    where only the first word is compared, so "High, reason" or "High (reason)" both work;
    the second and third bullets are the verdict and the confidence, compared with the
    summary's "Verdict (confidence)" cell. The first later bullet whose value starts with
    P0-P3 is compared with the summary's priority column. Backticks and bold are ignored.
Exit code 0 when no errors, 1 otherwise. Standard library only.
"""
import collections
import re
import sys

STATUS = ["✅", "🛠️", "🟡", "❌", "⏸️", "❓"]
VS = "️"
ID_HEADERS = {"ID", "編號", "编号"}
TOTAL_ROWS = {"total", "sum", "合計", "總計", "合计", "总计"}
INTERNALS = re.compile(
    r"(_runs[/\\]|\.manager[/\\]|\bfindings[/\\]|\bwork[/\\]|\bstaging[/\\]|"
    r"\bworker\s+[A-Z]\d*\b|\bworker\s+\d+\b|\b[A-Z]\d{1,2}\s+worker\b|\bround\s*\d+\b|第\s*\d+\s*輪)",
    re.I | re.ASCII,
)
REVISION = re.compile(
    r"(<\s*\d{1,2}[-/]\d{1,2}\s*(新增|修正|更正|更新)\s*>|\[(新增|修正|更正|更新)\]|"
    r"本輪(新增|修正|更正)|\d{1,2}[-/]\d{1,2}\s*(更正|修正)|\b(corrected|added|updated) (on|in round)\b)",
    re.I,
)
SEVERITY_WORD = re.compile(r"^\**\s*([^\s,，(（—–;；:：*]+\*?)")


def norm(e):
    return e.replace(VS, "").strip()


VERDICT_CELL = re.compile(r"^(?P<label>.+?)\s*[(（]\s*(?P<conf>\d{1,3})\s*[)）]\s*$")
FIRST_NUMBER = re.compile(r"^\s*(\d{1,3})")
PRIORITY = re.compile(r"^(P[0-3])\b")
PLACEHOLDER = re.compile(r"`<[^`]*>`")
HEADING_REST = re.compile(r"^(\S+?)\s*[—–\-－]+\s*(\S.*)$")
CODE_LIKE = re.compile(
    r"`|\w\(\)|\b(CWE|CVE)-\d+|\bA\d{2}:\d{4}\b|\b[a-z]+[A-Z]\w*\b|\b[A-Z][a-z0-9]+[A-Z]\w*|"
    r"\b[A-Za-z_]\w+\.[A-Za-z_]\w+|\b[A-Za-z0-9]+_\w+|/\w+/",
    re.ASCII,
)
LOCATION_LIKE = re.compile(r"^[\w./\\-]+:\d+")


def clean(text):
    return text.replace("`", "").replace("**", "").replace("\\", "").strip()


def plain(cell):
    return cell.replace("*", "").strip() if cell.startswith("**") else cell.strip()


def emoji_like(cell):
    c = norm(cell)
    return 0 < len(c) <= 3 and not any(ch.isascii() for ch in c) and not any(ch.isalnum() for ch in c)


KNOWN = {norm(s) for s in STATUS}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse(text):
    tables, headings, bullets_after = [], [], {}
    lines = text.splitlines()
    in_code = False
    i = 0
    current = None
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|\s*:?-", lines[i + 1]):
            hdr = cells(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                rows.append((j + 1, cells(lines[j])))
                j += 1
            tables.append((i + 1, hdr, rows))
            i = j
            continue
        m = re.match(r"^#{2,4}\s+(\S+)\s+([A-Za-z][\w.-]*-\d+)\s+(.*)$", line)
        if m and emoji_like(m.group(1)):
            current = (i + 1, norm(m.group(1)), m.group(2))
            headings.append(current + (m.group(3).strip(),))
        elif current:
            bullets_after.setdefault(current[2], [])
            b = re.match(r"^\s*[-*]\s+[^:：]+[:：]\s*(.+)$", line)
            if b:
                bullets_after[current[2]].append(clean(b.group(1)))
        if re.match(r"^#{1,4}\s", line) and not m:
            current = None
        i += 1
    return tables, headings, bullets_after


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    try:
        text = open(argv[0], encoding="utf-8-sig").read()
    except OSError as e:
        print(f"ERROR cannot read {argv[0]}: {e.strerror}")
        return 1
    tables, headings, bullets = parse(text)
    errors, warnings = [], []

    legend = set()
    for ln, hdr, rows in tables:
        if rows and all(emoji_like(r[0]) for _, r in rows):
            legend = {norm(r[0]) for _, r in rows}
            for extra in sorted(legend - KNOWN):
                errors.append(f"line {ln}: legend has a non-standard status {extra}")
            break
    if not legend:
        errors.append("no status legend found (a table whose first column holds only status emoji)")

    summary = next(((ln, hdr, rows) for ln, hdr, rows in tables if hdr and plain(hdr[0]) in ID_HEADERS), None)
    if not summary:
        errors.append('no summary table found (first header cell "ID", kept literally in every language)')
        rows = []
    else:
        rows = summary[2]
    items = {}
    verdicts = {}
    priorities = {}
    names = {}
    for ln, r in rows:
        if len(r) < 4:
            errors.append(f"line {ln}: summary row has fewer than 4 columns")
            continue
        rid, st, sev = r[0], norm(r[1]), clean(r[3])
        if rid in items:
            errors.append(f"line {ln}: duplicate ID {rid} in summary table")
        items[rid] = (ln, st, sev)
        vc = VERDICT_CELL.match(clean(r[5])) if len(r) > 5 else None
        if not vc:
            errors.append(f"line {ln}: {rid} verdict cell should read 'Verdict (confidence)', found '{r[5] if len(r) > 5 else ''}'")
        verdicts[rid] = (vc.group("label"), int(vc.group("conf"))) if vc else None
        names[rid] = r[2]
        if CODE_LIKE.search(PLACEHOLDER.sub("", r[2])):
            warnings.append(f"line {ln}: {rid} summary name looks like code or an identifier: {r[2][:80]}")
        pm = PRIORITY.match(clean(r[6])) if len(r) > 6 else None
        priorities[rid] = pm.group(1) if pm else None
        if st not in KNOWN:
            errors.append(f"line {ln}: {rid} status '{r[1]}' is not a standard status emoji")
        elif legend and st not in legend:
            errors.append(f"line {ln}: {rid} status {r[1]} is not in the legend")

    seen = collections.Counter(h[2] for h in headings)
    for hln, st, rid, rest in headings:
        if rid not in items:
            errors.append(f"line {hln}: detail section {rid} has no summary-table row")
            continue
        hm = HEADING_REST.match(clean(rest))
        if not hm:
            errors.append(f"line {hln}: {rid} heading should read '<emoji> <ID> <severity> — <name>', found '{rest}'")
        else:
            if hm.group(1) != items[rid][2]:
                errors.append(f"line {hln}: {rid} heading severity '{hm.group(1)}' differs from summary '{items[rid][2]}'")
            if CODE_LIKE.search(PLACEHOLDER.sub("", rest)):
                warnings.append(f"line {hln}: {rid} name looks like code or an identifier; say what can happen in plain words: {hm.group(2)[:80]}")
            if clean(hm.group(2)) != clean(names.get(rid, "")):
                warnings.append(f"line {hln}: {rid} name differs from the summary table: '{clean(hm.group(2))[:60]}' vs '{clean(names.get(rid, ''))[:60]}'")
        hfields = bullets.get(rid, [])
        if len(hfields) < 4 or LOCATION_LIKE.match(hfields[3]):
            warnings.append(f"line {hln}: {rid} fourth field should be the scenario in plain words")
        if seen[rid] > 1:
            errors.append(f"line {hln}: {rid} has {seen[rid]} detail sections")
        ln, sst, ssev = items[rid]
        if st != sst:
            errors.append(f"line {hln}: {rid} status differs: summary {sst}, detail {st}")
        fields = bullets.get(rid, [])
        dsev = fields[0] if fields else None
        word = SEVERITY_WORD.match(dsev) if dsev else None
        if dsev is None:
            errors.append(f"line {hln}: {rid} detail has no field list")
        elif not word or word.group(1) != ssev:
            errors.append(f"line {hln}: {rid} severity differs: summary '{ssev}', detail first field '{dsev}'")
        sv = verdicts.get(rid)
        if sv and len(fields) >= 3:
            dverdict = re.split(r"[,，;；(（—–]", fields[1])[0].strip()
            dconf = FIRST_NUMBER.match(fields[2])
            if dverdict != sv[0]:
                errors.append(f"line {hln}: {rid} verdict differs: summary '{sv[0]}', detail second field '{fields[1]}'")
            if not dconf or int(dconf.group(1)) != sv[1]:
                errors.append(f"line {hln}: {rid} confidence differs: summary {sv[1]}, detail third field '{fields[2]}'")
        elif sv:
            errors.append(f"line {hln}: {rid} detail needs severity, verdict, and confidence as its first three fields")
        sp = priorities.get(rid)
        dp = next((m.group(1) for m in (PRIORITY.match(f) for f in fields[3:]) if m), None)
        if sp and dp and sp != dp:
            errors.append(f"line {hln}: {rid} priority differs: summary {sp}, detail {dp}")
        elif sp and not dp:
            warnings.append(f"line {hln}: {rid} detail has no priority field (P0-P3)")
        if legend and st not in legend:
            errors.append(f"line {hln}: {rid} detail status is not in the legend")
    for rid, (ln, _, _) in items.items():
        if rid not in seen:
            errors.append(f"line {ln}: {rid} has no detail section")

    computed = collections.Counter((sev, st) for _, st, sev in items.values())
    by_sev = collections.Counter(sev for _, _, sev in items.values())
    overview_found = False
    for ln, hdr, orows in tables:
        mids = [norm(h) for h in hdr[1:-1]]
        if len(hdr) < 3 or not mids or not all(m in KNOWN for m in mids):
            continue
        overview_found = True
        for st in sorted({st for _, st, _ in items.values()} - set(mids)):
            errors.append(f"line {ln}: overview has no column for status {st}, used in the summary table")
        body = [(rln, r) for rln, r in orows if plain(r[0]).lower() not in TOTAL_ROWS]
        totals = [(rln, r) for rln, r in orows if plain(r[0]).lower() in TOTAL_ROWS]
        sevs = {plain(r[0]) for _, r in body}
        for sev, n in collections.Counter(plain(r[0]) for _, r in body).items():
            if n > 1:
                errors.append(f"line {ln}: overview has {n} rows for severity '{sev}'")
        for rln, r in orows:
            if len(r) != len(hdr):
                errors.append(f"line {rln}: overview row has {len(r)} cells, header has {len(hdr)}")
        orows = [(rln, r) for rln, r in orows if len(r) == len(hdr)]
        body = [(rln, r) for rln, r in body if len(r) == len(hdr)]
        totals = [(rln, r) for rln, r in totals if len(r) == len(hdr)]
        sums = [0] * len(hdr[1:])
        for rln, r in body:
            sev = plain(r[0])
            try:
                nums = [int(plain(x)) for x in r[1:]]
            except ValueError:
                errors.append(f"line {rln}: overview row '{sev}' has a non-number cell")
                continue
            sums = [a + b for a, b in zip(sums, nums)]
            want_total = by_sev[sev] + (by_sev[sev + "*"] if sev + "*" not in sevs else 0)
            if sum(nums[:-1]) != nums[-1]:
                errors.append(f"line {rln}: overview row '{sev}' total {nums[-1]} != sum of its cells {sum(nums[:-1])}")
            if nums[-1] != want_total:
                errors.append(f"line {rln}: overview row '{sev}' total {nums[-1]}, summary table has {want_total}")
            for st, n in zip(mids, nums[:-1]):
                want = computed[(sev, st)] + (computed[(sev + "*", st)] if sev + "*" not in sevs else 0)
                if n != want:
                    errors.append(f"line {rln}: overview {sev} x {st} is {n}, summary table gives {want}")
        for rln, r in totals:
            try:
                nums = [int(plain(x)) for x in r[1:]]
            except ValueError:
                errors.append(f"line {rln}: overview total row has a non-number cell")
                continue
            if nums != sums:
                errors.append(f"line {rln}: overview total row {nums} != column sums {sums}")
        for sev, n in by_sev.items():
            if n and sev not in sevs and sev.rstrip("*") not in sevs:
                errors.append(f"line {ln}: overview has no row for severity '{sev}' ({n} item(s) in summary table)")
        break
    if items and not overview_found:
        errors.append("no overview count table found (header: severity, status emoji..., total)")

    in_code = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if INTERNALS.search(line):
            warnings.append(f"line {n}: possible process internals: {line.strip()[:100]}")
        if REVISION.search(line):
            warnings.append(f"line {n}: possible revision mark: {line.strip()[:100]}")

    for e in errors:
        print("ERROR", e)
    for w in warnings:
        print("WARN ", w)
    print(f"{len(items)} item(s), {len(headings)} detail section(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    if warnings:
        print("Warnings are pattern matches: judge each one; note false matches in the run's notes.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
