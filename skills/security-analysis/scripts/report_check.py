"""Check a deliverable against references/report.md.

Usage:
  python -I report_check.py <file.md>                 risk report: all checks
  python -I report_check.py <file.md> --general       any other md deliverable: general checks only
  python -I report_check.py <file.html>               html (short version): general checks on its text
  options: --root <folder>      the delivery folder links must stay in (default: the file's folder)
           --dump-text <out>    also write the file's plain text to <out>, for the pre-handover scan;
                                <out> must be outside the delivery folder. For html the text comes
                                in two parts: what the page shows, then what it does not show
                                (title, comments, attribute values, style and script text); scan both.
                                An existing <out> is overwritten.

Reads only; never changes the report.

General checks, on every file:
  G1. References to sections (§3, §3.2, section 3, 第三節, 第 3 章, 3.2 節) must match a numbered
      heading of the same file (3, 3.2, 第三節, Section 3:, 第 4.2 節); a parent number such as §3
      also matches 3.1. A reference preceded, within 30 characters, by another file's name
      (x.md, x.html), by the detailed version, main report, or previous delivery, or by an
      outside standard (RFC, ASVS, ISO, NIST, OWASP, PCI, CWE, CIS, ...) is skipped, because it
      points elsewhere, and so is one followed by "of", "in", or "from" and such a name
      (section 3 of RFC 7231). Code blocks (fenced or indented) and inline code are skipped.
      Known limits: headings numbered with Roman numerals or 壹貳參 are not recognized, and the
      parser is a heuristic, not a full markdown parser; judge an odd result by reading the file.
  G2. Links (markdown links and images, reference definitions, html href and src) must stay in
      the delivery: a relative target must exist inside --root with the same letter case;
      file: URLs and absolute paths are errors. Web links, linked or bare, to private
      addresses, localhost, or single-label hosts are warnings (they usually point to
      back-office systems the reader cannot reach). Links into restricted/ are warnings: the
      short version goes out without it. javascript: and similar active links are errors.
      Messages hide user names, passwords, and query values found in links.
  G3. html only: no script, event attributes (onclick=...), frames, objects, embeds, or meta
      refresh; images, stylesheets, and fonts (src, srcset, poster, link href, CSS url() and
      @import) come from data: URIs, never from other files or the web, so the file stands alone.
  G4. Warnings, to be judged by a person: process internals (run paths, findings or work
      folders, worker or round codes) and revision marks.

Risk report checks, unless --general or html:
  1. Every summary-table ID has exactly one detail section, and every detail section
     has a summary-table row.
  2. Status emoji, severity, and name of the detail heading, and the detail's confidence
     and production status, agree with the summary row.
  3. Every status emoji used is in the report's legend, and the legend uses only the
     standard set.
  4. Overview counts (severity x status) equal the counts computed from the summary
     table, each row's total equals its cells, every row has as many cells as the header,
     and each severity has one row.
     A total row (Total, 合計) must equal the column sums.
  5. The summary table is sorted by severity (High, High*, Medium, Low, Info), then by
     production status (not fixed, partly fixed, cannot tell, fixed, no such code), then
     by ID (R-9 before R-10). A severity or production value the script does not know
     (it knows English and Chinese) gets a warning and is left out of the order check.
  6. Each summary row has as many cells as the header; confidence is a number from 0 to
     100; the scanner severity cell is "—", one level, or several "<level> <count>" joined
     by 、 or , (levels Critical/嚴重, High/高, Medium/中, Low/低, Info/資訊); only the
     cell's format is checked.

Structure it relies on, independent of the report's language:
  - Legend: a table whose first column holds only status emoji.
  - Summary table: the first table whose first header cell is "ID" (keep it literal;
    編號 is also accepted). The other columns are found by header, in any order, so
    localized headers work: production (Production, 正式機), confidence (Confidence,
    信心), scanner severity (a header with scan, tool, 掃描, or 工具, or a severity word
    after other text, such as "<tool name> 等級"), severity (Severity, Level, 等級, 嚴重度 alone),
    status (Status, 狀態; else the column holding only emoji), name (Name, 名稱).
    Notes in parentheses, such as 狀態（開發版）, are ignored. Without a recognized
    header, status, name, and severity fall back to the second, third, and fourth
    columns; the other columns are required.
  - Overview: a table whose header cells, between the first and the last, are all
    status emoji; the first column is severity, the last is the total.
  - Details: headings "### <emoji> <ID> <severity> — <name>", whose severity and name must
    equal the summary's (the dash may be —, –, -, or －, with or without spaces; a name
    may start with [Development Only], in both places). A name that looks like code
    (backticks, "name()", dotted or snake_case names, camelCase or PascalCase, paths,
    weakness category numbers) gets a warning, in the heading and in the summary table;
    product names such as iPhone can match, so judge each warning. Right below the
    heading, a bullet list starts with four "- <label>: <value>" lines, whatever the
    labels' language: confidence, confidence basis, production, development. The
    confidence's first number must equal the summary's; the production value must equal
    the summary's production cell. Backticks and bold are ignored.
Exit code 0 when no errors, 1 when there are errors, 2 for wrong usage (unknown option, bad
--dump-text target). Standard library only.
"""
import collections
import html.parser
import ipaddress
import os
import re
import socket
import sys
import unicodedata
import urllib.parse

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


def norm(e):
    return e.replace(VS, "").strip()


FIRST_NUMBER = re.compile(r"^\s*(\d{1,3})")
PLACEHOLDER = re.compile(r"`<[^`]*>`")
# Severity order of the summary table; the overview may also list High* on its own row.
SEVERITY_RANK = {
    "high": 0, "高": 0, "high*": 1, "高*": 1, "medium": 2, "中": 2, "low": 3, "低": 3,
    "info": 4, "information": 4, "informational": 4, "資訊": 4, "资讯": 4, "信息": 4,
}
# Production status order within one severity.
PRODUCTION_RANK = {
    "not fixed": 0, "未修": 0, "未修正": 0,
    "partly fixed": 1, "partially fixed": 1, "部分修正": 1,
    "cannot tell": 2, "無法判斷": 2, "无法判断": 2,
    "fixed": 3, "已修": 3, "已修正": 3,
    "no such code": 4, "無此程式": 4, "无此程序": 4, "无此代码": 4,
}
SCANNER_RANK = {
    "critical": 0, "嚴重": 0, "严重": 0, "high": 1, "高": 1, "medium": 2, "中": 2, "low": 3, "低": 3,
    "info": 4, "information": 4, "informational": 4, "資訊": 4, "资讯": 4, "信息": 4,
}
NO_SCANNER = {"—", "–", "-", "－"}
SCANNER_PART = re.compile(r"^(.+?)(?:\s*(\d+))?$")
# Summary columns are found by header; ID stays literal, the rest may be localized.
# The first pattern that matches a header decides its column; parenthesized notes are ignored.
SEVERITY_HEADER = r"(severity|level|等級|等级|嚴重度|严重度)"
HEADER_KINDS = [
    ("production", re.compile(r"production|\bprod\b|正式", re.I)),
    ("confidence", re.compile(r"confidence|信心|置信", re.I)),
    ("scanner", re.compile(r"scan|tool|掃描|扫描|工具", re.I)),
    ("severity", re.compile(r"^(risk\s+|風險|风险)?" + SEVERITY_HEADER + "$", re.I)),
    ("scanner", re.compile(r"\S\s*" + SEVERITY_HEADER + "$", re.I)),
    ("status", re.compile(r"status|狀態|状态", re.I)),
    ("name", re.compile(r"name|title|名稱|名称|標題|标题", re.I)),
]
# Without a recognized header, the first columns keep their old fixed places.
FALLBACK_COLUMNS = {"status": 1, "name": 2, "severity": 3}
REQUIRED_COLUMNS = ("status", "name", "severity", "production", "scanner", "confidence")
HEADING_REST = re.compile(r"^(\S+?)\s*[—–\-－]+\s*(\S.*)$")
CODE_LIKE = re.compile(
    r"`|\w\(\)|\b(CWE|CVE)-\d+|\bA\d{2}:\d{4}\b|\b[a-z]+[A-Z]\w*\b|\b[A-Z][a-z0-9]+[A-Z]\w*|"
    r"\b[A-Za-z_]\w+\.[A-Za-z_]\w+|\b[A-Za-z0-9]+_\w+|/\w+/",
    re.ASCII,
)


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


def header_kind(h):
    h = re.sub(r"\s*[(（][^)）]*[)）]\s*", "", clean(h)).strip()
    return next((kind for kind, rx in HEADER_KINDS if rx.search(h)), None)


def summary_columns(hdr, rows):
    """Map column kinds to indexes by header; status falls back to an all-emoji column."""
    cols = {}
    for k, h in enumerate(hdr[1:], 1):
        kind = header_kind(h)
        if kind and kind not in cols:
            cols[kind] = k
    if "status" not in cols:
        emoji_cols = [k for k in range(1, len(hdr))
                      if rows and all(k < len(r) and emoji_like(r[k]) for _, r in rows)]
        if emoji_cols:
            cols["status"] = emoji_cols[0]
    for kind, k in FALLBACK_COLUMNS.items():
        if kind not in cols and k < len(hdr) and k not in cols.values():
            cols[kind] = k
    return cols


def scanner_value(cell):
    """The highest level in a scanner severity cell ("—", "High", "Critical 1、High 20"),
    None for "—", or an error message."""
    c = clean(cell)
    if c in NO_SCANNER:
        return None, None
    best = None
    for part in re.split(r"\s*[、,，]\s*", c):
        m = SCANNER_PART.match(part)
        rank = SCANNER_RANK.get(m.group(1).strip().lower()) if m else None
        if rank is None:
            return None, f"'{part}' is not a scanner level or '<level> <count>'"
        best = rank if best is None else min(best, rank)
    return best, None


def id_key(rid):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", rid)]


def parse(text):
    """Tables, and detail headings with the value lines of the bullet list right below each."""
    tables, headings = [], []
    lines = [l.rstrip("\r") for l in text.split("\n")]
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
            # (line, status, ID, rest of heading, value lines); values are what follows the label
            current = (i + 1, norm(m.group(1)), m.group(2), m.group(3).strip(), [])
            headings.append(current)
        elif current and line.strip():
            b = re.match(r"^\s*[-*+]\s+(.*)$", line)
            if b:
                v = re.split(r"[:：]", b.group(1), maxsplit=1)
                current[4].append(clean(v[1]) if len(v) > 1 else None)
            else:
                current = None
        if re.match(r"^#{1,4}\s", line) and not m:
            current = None
        i += 1
    return tables, headings


def risk_checks(text):
    tables, headings = parse(text)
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
    cols = summary_columns(summary[1], rows) if summary else {}
    for kind in REQUIRED_COLUMNS:
        if summary and kind not in cols:
            errors.append(f"line {summary[0]}: summary table has no {kind} column (headers: {', '.join(summary[1])})")
    if summary and any(kind not in cols for kind in REQUIRED_COLUMNS):
        # Without every column the row and detail checks would only repeat this error.
        return errors, warnings, f"{len(rows)} summary row(s) not checked, {len(headings)} detail section(s)"
    items = {}
    names = {}
    confidences = {}
    production = {}
    order = []
    for ln, r in rows:
        if len(r) != len(summary[1]):
            errors.append(f"line {ln}: summary row has {len(r)} cells, header has {len(summary[1])}")
            if len(r) <= max(cols.values()):
                continue
        rid = r[0]
        st, sev = norm(r[cols["status"]]), clean(r[cols["severity"]])
        if rid in items:
            errors.append(f"line {ln}: duplicate ID {rid} in summary table")
        items[rid] = (ln, st, sev)
        names[rid] = r[cols["name"]]
        if CODE_LIKE.search(PLACEHOLDER.sub("", r[cols["name"]])):
            warnings.append(f"line {ln}: {rid} summary name looks like code or an identifier: {r[cols['name']][:80]}")
        if st not in KNOWN:
            errors.append(f"line {ln}: {rid} status '{r[cols['status']]}' is not a standard status emoji")
        elif legend and st not in legend:
            errors.append(f"line {ln}: {rid} status {r[cols['status']]} is not in the legend")
        conf = FIRST_NUMBER.match(clean(r[cols["confidence"]]))
        if not conf or clean(r[cols["confidence"]]) != conf.group(1) or int(conf.group(1)) > 100:
            errors.append(f"line {ln}: {rid} confidence should be a number from 0 to 100, found '{r[cols['confidence']]}'")
        confidences[rid] = int(conf.group(1)) if conf else None
        prod = clean(r[cols["production"]])
        production[rid] = prod
        _, scan_error = scanner_value(r[cols["scanner"]])
        if scan_error:
            errors.append(f"line {ln}: {rid} scanner severity cell: {scan_error}; write '—', a level, or levels with counts joined by 、 or ,")
        srank, prank = SEVERITY_RANK.get(sev.lower()), PRODUCTION_RANK.get(prod.lower())
        if srank is None:
            warnings.append(f"line {ln}: {rid} severity '{sev}' is not a known level; its order is not checked")
        if prank is None:
            warnings.append(f"line {ln}: {rid} production status '{prod}' is not a known value; its order is not checked")
        order.append((ln, rid, srank, prank))
    for (_, prid, ps, pp), (ln, rid, s, p) in zip(order, order[1:]):
        if None in (ps, pp, s, p):
            continue
        if (s, p, id_key(rid)) < (ps, pp, id_key(prid)):
            errors.append(f"line {ln}: {rid} is out of order after {prid}; sort by severity, then production status, then ID")

    seen = collections.Counter(h[2] for h in headings)
    for hln, st, rid, rest, fields in headings:
        if rid not in items:
            errors.append(f"line {hln}: detail section {rid} has no summary-table row")
            continue
        ln, sst, ssev = items[rid]
        hm = HEADING_REST.match(clean(rest))
        if not hm:
            errors.append(f"line {hln}: {rid} heading should read '<emoji> <ID> <severity> — <name>', found '{rest}'")
        else:
            if hm.group(1) != ssev:
                errors.append(f"line {hln}: {rid} heading severity '{hm.group(1)}' differs from summary '{ssev}'")
            if CODE_LIKE.search(PLACEHOLDER.sub("", rest)):
                warnings.append(f"line {hln}: {rid} name looks like code or an identifier; say what can happen in plain words: {hm.group(2)[:80]}")
            if clean(hm.group(2)) != clean(names.get(rid, "")):
                errors.append(f"line {hln}: {rid} name differs from the summary table: '{clean(hm.group(2))[:60]}' vs '{clean(names.get(rid, ''))[:60]}'")
        if seen[rid] > 1:
            errors.append(f"line {hln}: {rid} has {seen[rid]} detail sections")
        if st != sst:
            errors.append(f"line {hln}: {rid} status differs: summary {sst}, detail {st}")
        if legend and st not in legend:
            errors.append(f"line {hln}: {rid} detail status is not in the legend")
        if len(fields) < 4 or not all(fields[:4]):
            errors.append(f"line {hln}: {rid} detail should start with four '<label>: <value>' lines: confidence, confidence basis, production, development")
            continue
        dconf = FIRST_NUMBER.match(fields[0])
        if confidences.get(rid) is not None and (not dconf or int(dconf.group(1)) != confidences[rid]):
            errors.append(f"line {hln}: {rid} confidence differs: summary {confidences[rid]}, detail first line '{fields[0]}'")
        if fields[2] != production.get(rid):
            errors.append(f"line {hln}: {rid} production status differs: summary '{production.get(rid)}', detail third line '{fields[2]}'")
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
    return errors, warnings, f"{len(items)} item(s), {len(headings)} detail section(s)"


# ---------------------------------------------------------------- general checks

CN_DIGITS = {"〇": 0, "零": 0, "一": 1, "二": 2, "兩": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_NUM = "〇零一二兩三四五六七八九十百"
SECTION_REFS = [
    re.compile(r"§\s*(\d+(?:\.\d+)*)"),
    re.compile(r"\bsections?\s+(\d+(?:\.\d+)*(?:\s*(?:and|or|&)\s*\d+(?:\.\d+)*)*)", re.I),
    re.compile(r"第\s*(\d+(?:\.\d+)*|[" + CN_NUM + r"]+)\s*[節章]"),
    re.compile(r"(?<![\d.第])(?<!第 )(\d+(?:\.\d+)+)\s*節"),
]
ELSEWHERE = re.compile(
    r"[\w.-]+\.(md|html?)\b|SKILL\b|詳細版|主報告|前次|上一?次交付|detailed version|main report|previous delivery|"
    r"\b(RFC|ASVS|ISO|IEC|NIST|SP|OWASP|PCI|DSS|CWE|CIS|GDPR|HIPAA|FIPS)\b",
    re.I,
)
HEADING_NUMBER = [
    re.compile(r"^(?:§|sections?|章節)?\s*(\d+(?:\.\d+)*)(?=[.、:：)\s]|$)", re.I),
    re.compile(r"^第\s*(\d+(?:\.\d+)*)\s*[節章]"),
    re.compile(r"^第?\s*([" + CN_NUM + r"]+)\s*[、.節章:：\s]"),
]
MD_LINK = re.compile(
    r"!?\[[^\]]*\]\(\s*(<[^>]*>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)"
)
MD_REFDEF = re.compile(r"^\s{0,3}\[(?!\^)[^\]]+\]:\s*<?(\S+?)>?(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*$")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
REFDEF_TARGET = re.compile(r"^(?:[A-Za-z][\w+.-]*:|[./#]|[\w%~.-]+(?:[/\\][\w.%~-]+)*\.[A-Za-z][A-Za-z0-9]{0,7}(?:[?#]\S*)?$)")
MD_AUTOLINK = re.compile(r"<((?:https?|file|ftp)://[^>\s]+)>", re.I)
BARE_URL = re.compile(r"(?<![(<\"'=])\b((?:https?|ftp)://[^\s<>()\"']+)", re.I)
RAW_ATTR = re.compile(r"\b(?:href|src)\s*=\s*[\"']([^\"']*)[\"']", re.I)
WIN_ABS = re.compile(r"^(?:[A-Za-z]:[\\/]|\\\\)")
CSS_URL = re.compile(r"url\(\s*([\"']?)(.*?)\1\s*\)|@import\s+([\"'])(.*?)\3", re.I | re.S)
ACTIVE_SCHEMES = ("javascript:", "vbscript:", "data:text/html", "data:application/xhtml", "data:text/javascript")
AFTER_REF = re.compile(r"\s*(?:of|in|from)\b", re.I)


def active(v):
    """Browsers trim leading and trailing spaces and controls, and drop tabs and newlines anywhere,
    so java&#9;script: still runs."""
    return re.sub(r"[\t\n\r]", "", v).strip("".join(map(chr, range(33)))).lower().startswith(ACTIVE_SCHEMES)


def srcset_urls(v):
    """The URLs of a srcset; a data: URI may contain commas, so split as browsers do."""
    urls, i = [], 0
    while i < len(v):
        while i < len(v) and (v[i].isspace() or v[i] == ","):
            i += 1
        j = i
        while j < len(v) and not v[j].isspace():
            j += 1
        url = v[i:j]
        if url.endswith(","):
            url = url.rstrip(",")
        else:
            depth = 0
            while j < len(v) and not (v[j] == "," and depth == 0):
                depth = max(0, depth + {"(": 1, ")": -1}.get(v[j], 0))
                j += 1
        if url:
            urls.append(url)
        i = j
    return urls


def cn_to_int(s):
    if s.isdigit():
        return int(s)
    if not s or any(ch not in CN_DIGITS and ch not in "十百" for ch in s):
        return None
    total, cur = 0, 0
    for ch in s:
        if ch == "百":
            total += (cur or 1) * 100
            cur = 0
        elif ch == "十":
            total += (cur or 1) * 10
            cur = 0
        else:
            cur = CN_DIGITS[ch]
    return total + cur


def norm_number(s):
    s = unicodedata.normalize("NFKC", s)
    if re.fullmatch(r"\d+(?:\.\d+)*", s):
        return ".".join(str(int(p)) for p in s.split("."))
    n = cn_to_int(s)
    return str(n) if n is not None else None


def heading_numbers(headings):
    nums = set()
    for h in headings:
        h = unicodedata.normalize("NFKC", h).strip().replace("`", "").replace("*", "")
        first = h.split(None, 1)
        if first and not any(c.isalnum() for c in first[0]) and len(first) > 1:
            h = first[1]
        for rx in HEADING_NUMBER:
            m = rx.match(h)
            if m:
                n = norm_number(m.group(1))
                if n:
                    nums.add(n)
                break
    return nums


def safe_url(t):
    """Hide user info, path parameters, the query, and the fragment, so a check never prints a
    credential found in a link. A token in the path itself is still printed."""
    t = re.sub(r"(//)[^/?#\s]*@", r"\1***@", t)
    t = re.sub(r"(;[^=;/?#\s]+=)[^;/?#\s]+", r"\1***", t)
    t = re.sub(r"\?[^#\s]*", "?***", t)
    t = re.sub(r"#.+", "#***", t)
    return t[:100]


def md_structure(text):
    lines, headings, links = [], [], []
    fence, prev, indented, in_list = None, "", False, False
    for n, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        if fence is None and line.strip():
            if LIST_ITEM.match(line):
                in_list = True
            elif not re.match(r"^( {2,}|\t)", line):
                in_list = False
        if fence is None and not in_list and re.match(r"^( {4}|\t)", line) and (not prev.strip() or indented):
            indented = True
            prev = line
            continue
        indented = False
        if (fence is None and re.match(r"^\s{0,3}(=+|-+)\s*$", line) and prev.strip()
                and not LIST_ITEM.match(prev) and not prev.lstrip().startswith(("|", ">"))):
            headings.append(prev.strip())
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if m:
            if fence is None:
                fence = m.group(1)[0]
                prev = ""
                continue
            if m.group(1)[0] == fence:
                fence = None
                prev = ""
                continue
        if fence:
            continue
        prev = line
        lines.append((n, line))
        m = re.match(r"^\s{0,3}#{1,6}\s+(.*)$", line)
        if m:
            headings.append(m.group(1))
        code_free = re.sub(r"`[^`]*`", "", line)
        for m in MD_LINK.finditer(code_free):
            links.append((n, m.group(1).strip("<>"), "link"))
        for rx in (MD_AUTOLINK, RAW_ATTR):
            for m in rx.finditer(code_free):
                links.append((n, m.group(1), "link"))
        stripped = MD_LINK.sub("", MD_AUTOLINK.sub("", code_free))
        for m in BARE_URL.finditer(stripped):
            links.append((n, m.group(1), "bare"))
        m = MD_REFDEF.match(code_free)
        if m and REFDEF_TARGET.match(m.group(1)):
            links.append((n, m.group(1), "link"))
    return lines, headings, links


class HtmlText(html.parser.HTMLParser):
    BLOCK = {"p", "div", "section", "article", "header", "footer", "li", "tr", "br", "table", "main", "nav",
             "h1", "h2", "h3", "h4", "h5", "h6", "figcaption", "ol", "ul", "pre", "blockquote", "dt", "dd", "hr"}
    HIDDEN = {"style", "title", "script", "noscript", "template"}
    CODE = {"code", "pre", "kbd", "samp"}
    FRAMES = {"iframe", "frame", "frameset", "object", "embed", "applet"}
    EMBED_ATTRS = {"src", "srcset", "poster", "data", "xlink:href", "background", "lowsrc", "dynsrc"}
    LINK_TAGS = {"a", "area"}
    URL_ATTRS = EMBED_ATTRS | {"href", "action", "formaction", "codebase", "cite", "ping"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = [[]]          # visible text, one list of pieces per line
        self.code_flags = [False]  # whether the line is inside code
        self.hidden = []           # title, comments, attribute values, style and script text
        self.links, self.errors = [], []
        self.headings, self._heading = [], None
        self._hidden_depth, self._code_depth = 0, 0

    def newline(self):
        if any(p.strip() for p in self.lines[-1]):
            self.lines.append([])
            self.code_flags.append(self._code_depth > 0)

    def handle_starttag(self, tag, attrs):
        self._tag(tag, attrs)
        if tag in self.HIDDEN:
            self._hidden_depth += 1
        if tag in self.CODE:
            self._code_depth += 1
        if tag in self.BLOCK:
            self.newline()
        if tag in ("td", "th"):
            self.lines[-1].append(" | ")
        if re.fullmatch(r"h[1-6]", tag):
            self._heading = []

    def handle_startendtag(self, tag, attrs):
        self._tag(tag, attrs)
        if tag in self.BLOCK:
            self.newline()

    def _tag(self, tag, attrs):
        n = self.getpos()[0]
        if tag == "script":
            self.errors.append(f"line {n}: html contains a script; the short version has none")
        if tag in self.FRAMES:
            self.errors.append(f"line {n}: html contains <{tag}>; the short version embeds no frames or objects")
        a = {k.lower(): (v or "") for k, v in attrs}
        for k, v in a.items():
            if k.startswith("on"):
                self.errors.append(f"line {n}: html event attribute {k}= runs script; remove it")
            if v and not v.lower().startswith("data:"):
                self.hidden.append(v)
            if k in self.URL_ATTRS and active(v):
                self.errors.append(f"line {n}: {k}= holds active content ({v.strip()[:20]}…); remove it")
        if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
            self.errors.append(f"line {n}: html meta refresh redirects or reloads the page; remove it")
        if tag == "input" and a.get("type", "").lower() == "image" and a.get("src"):
            self.links.append((n, a["src"], "embed"))
        for k in self.EMBED_ATTRS:
            if k in a and a[k]:
                values = srcset_urls(a[k]) if k == "srcset" else [a[k]]
                for v in values:
                    self.links.append((n, v, "embed"))
        if "href" in a and a["href"]:
            self.links.append((n, a["href"], "link" if tag in self.LINK_TAGS else "embed"))
        if "style" in a:
            self.css(n, a["style"])

    def css(self, n, text):
        for m in CSS_URL.finditer(text):
            target = m.group(2) if m.group(2) is not None else m.group(4)
            self.links.append((n, target or "", "embed"))

    def handle_endtag(self, tag):
        if tag in self.HIDDEN and self._hidden_depth:
            self._hidden_depth -= 1
        if tag in self.CODE and self._code_depth:
            self._code_depth -= 1
        if re.fullmatch(r"h[1-6]", tag) and self._heading is not None:
            self.headings.append("".join(self._heading).strip())
            self._heading = None
        if tag in self.BLOCK:
            self.newline()

    def handle_data(self, data):
        if self._hidden_depth:
            self.hidden.append(data)
            if self.lasttag == "style":
                self.css(self.getpos()[0], data)
            return
        text = re.sub(r"\s+", " ", data)
        self.lines[-1].append(text)
        if self._code_depth:
            self.code_flags[-1] = True
        if self._heading is not None:
            self._heading.append(text)

    def handle_comment(self, data):
        self.hidden.append(data)

    def visible(self):
        return ["".join(p).strip() for p in self.lines]


def private_host(host):
    if not host:
        return False
    h = host.strip("[]")
    try:
        ip = ipaddress.ip_address(h)
        return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
    except ValueError:
        pass
    if re.fullmatch(r"[\d.]+", h):
        try:
            ip = ipaddress.ip_address(socket.inet_aton(h))
            return ip.is_private or ip.is_loopback or ip.is_link_local
        except OSError:
            return False
    return h.lower() == "localhost" or h.lower().endswith(".localhost") or "." not in h


def same_case_exists(full, root_real):
    """True when every path component below the root exists with exactly this case.
    Takes the path as written, not resolved: resolving on Windows returns the case on disk."""
    rel = os.path.relpath(full, root_real)
    cur = root_real
    for part in rel.replace("\\", "/").split("/"):
        if part in ("", "."):
            continue
        try:
            names = os.listdir(cur)
        except OSError:
            return False
        if part not in names:
            return False
        cur = os.path.join(cur, part)
    return True


def inside(path, root):
    a, b = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(root))
    try:
        return os.path.commonpath([a, b]) == b
    except ValueError:
        return False


def check_link(n, target, kind, base, root, is_html, errors, warnings):
    t = target.strip()
    if not t or t.startswith("#"):
        return
    low = t.lower()
    if active(t):
        errors.append(f"line {n}: link holds active content: {t[:20]}…")
        return
    if low.startswith("data:"):
        return
    if low.startswith(("mailto:", "tel:")):
        return
    if is_html and kind == "embed":
        errors.append(f"line {n}: html loads '{safe_url(t)}' from outside the file; embed it as a data: URI")
        return
    parsed = urllib.parse.urlsplit(t)
    if parsed.scheme in ("http", "https", "ftp"):
        if private_host(parsed.hostname):
            warnings.append(f"line {n}: link to an internal address the reader may not reach: {safe_url(t)}")
        return
    if kind == "bare":
        return
    if parsed.scheme == "file" or WIN_ABS.match(t) or t.startswith("/"):
        errors.append(f"line {n}: link to a path outside the delivery: {safe_url(t)}")
        return
    if parsed.scheme and len(parsed.scheme) > 1:
        warnings.append(f"line {n}: link with an unusual scheme: {safe_url(t)}")
        return
    path = urllib.parse.unquote(parsed.path)
    if not path:
        return
    full = os.path.realpath(os.path.join(base, path))
    root_real = os.path.realpath(root)
    if not inside(full, root_real):
        errors.append(f"line {n}: link leaves the delivery folder: {safe_url(t)}")
    elif not os.path.exists(full) or not same_case_exists(os.path.abspath(os.path.join(base, path)), os.path.abspath(root)):
        errors.append(f"line {n}: link to a file that is not in the delivery (names are case-sensitive for recipients): {safe_url(t)}")
    elif "restricted" in os.path.relpath(full, root_real).replace("\\", "/").split("/"):
        warnings.append(f"line {n}: link into restricted/; recipients of the short version do not get it: {safe_url(t)}")


def general_checks(lines, headings, links, base, root, is_html):
    errors, warnings = [], []
    nums = heading_numbers(headings)
    refs = 0
    for n, line in lines:
        text = unicodedata.normalize("NFKC", line if is_html else html.unescape(line))
        code = [c.span() for c in re.finditer(r"`[^`]*`", text)]
        for rx in SECTION_REFS:
            for m in rx.finditer(text):
                if any(a <= m.start() < b for a, b in code):
                    continue
                refs += 1
                if ELSEWHERE.search(text[max(0, m.start() - 30):m.start()]):
                    continue
                after = re.split(r"[.;。；!?！？](?:\s|$)", text[m.end():m.end() + 30])[0]
                if AFTER_REF.match(after) and ELSEWHERE.search(after):
                    continue
                for num in re.findall(r"\d+(?:\.\d+)*", m.group(1)) or [m.group(1)]:
                    want = norm_number(num)
                    if want is None:
                        continue
                    if want not in nums and not any(x.startswith(want + ".") for x in nums):
                        errors.append(f"line {n}: reference to section {num} ({m.group(0).strip()}) but the file has no such heading")
    for n, target, kind in links:
        check_link(n, target, kind, base, root, is_html, errors, warnings)
    for n, line in lines:
        m = INTERNALS.search(line)
        if m:
            warnings.append(f"line {n}: possible process internals: {m.group(0)}")
        m = REVISION.search(line)
        if m:
            warnings.append(f"line {n}: possible revision mark: {m.group(0)}")
    return errors, warnings, f"{refs} section reference(s), {len(links)} link(s)"


def main(argv):
    args, opts, i = [], {}, 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__)
            return 0
        if a == "--general":
            opts["general"] = True
        elif a in ("--root", "--dump-text"):
            if i + 1 >= len(argv):
                print(f"ERROR {a} needs a value")
                return 2
            opts[a[2:]] = argv[i + 1]
            i += 1
        elif a.startswith("-"):
            print(f"ERROR unknown option {a}")
            return 2
        else:
            args.append(a)
        i += 1
    if len(args) != 1:
        print(__doc__)
        return 2
    path = args[0]
    try:
        text = open(path, encoding="utf-8-sig", newline="").read()
    except OSError as e:
        print(f"ERROR cannot read {path}: {e.strerror}")
        return 1
    except UnicodeDecodeError:
        print(f"ERROR {path} is not UTF-8")
        return 1
    base = os.path.dirname(os.path.abspath(path))
    root = os.path.abspath(opts.get("root", base))
    is_html = path.lower().endswith((".html", ".htm"))
    errors, warnings, summary = [], [], []

    if is_html:
        p = HtmlText()
        p.feed(text)
        p.close()
        vis = p.visible()
        lines = [(k, l) for k, (l, code) in enumerate(zip(vis, p.code_flags), 1) if l and not code]
        visible_text = "\n".join(l for l in vis if l)
        hidden = [re.sub(r"\s+", " ", h).strip() for h in p.hidden if h and h.strip()]
        plain_text = visible_text + "\n\n----- not shown on the page: title, comments, attribute values, style and script text -----\n" + "\n".join(hidden) + "\n"
        headings, links = p.headings, p.links
        errors += p.errors
        note = " (line numbers: html source for tags and links, extracted text for section references)"
    else:
        plain_text = text
        lines, headings, links = md_structure(text)
        note = ""

    if "dump-text" in opts:
        out = os.path.abspath(opts["dump-text"])
        if inside(out, root) or (os.path.exists(out) and os.path.samefile(out, path)):
            print("ERROR --dump-text must write outside the delivery folder and not over the input file")
            return 2
        if os.path.isdir(out):
            print(f"ERROR --dump-text needs a file name, not a folder: {out}")
            return 2
        if not os.path.isdir(os.path.dirname(out)):
            print(f"ERROR the folder for --dump-text does not exist: {os.path.dirname(out)}")
            return 2
        with open(out, "w", encoding="utf-8") as f:
            f.write(plain_text)

    if not is_html and not opts.get("general"):
        e, w, s = risk_checks(text)
        errors += e
        warnings += w
        summary.append(s)
    e, w, s = general_checks(lines, headings, links, base, root, is_html)
    errors += e
    warnings += w
    summary.append(s)

    for e in errors:
        print("ERROR", e)
    for w in warnings:
        print("WARN ", w)
    print(f"{', '.join(summary)}, {len(errors)} error(s), {len(warnings)} warning(s){note}")
    if warnings:
        print("Warnings are pattern matches: judge each one; note false matches in the run's notes.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
