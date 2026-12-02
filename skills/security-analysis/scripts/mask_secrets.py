"""Print configuration files with secret values masked.

Usage: python -I mask_secrets.py <file> [<file> ...]

Each line is printed with its line number. A secret value is replaced by
<MASK len=N empty=BOOL>; surrounding quotes are kept.

Masked by key name (password, secret, token, key, credential, salt, signature,
certificate, auth, connection string...):
  - JSON pairs with string or number values, several per line
  - INI / .env / properties / YAML single-line values (key=value, key: value)
  - YAML block strings (key: | or key: >) on the following indented lines
  - name/value pairs split over two lines (- name: X_PASSWORD / value: ...)
  - every child value under a YAML parent key that looks secret (secrets:)
  - a JSON value on the line after a secret key, and every string or number in a
    JSON array under a secret key, on one line or several
  - list items (- value) under a YAML parent key that looks secret
  - XML attributes, key="X" value="..." pairs, <value> following a secret name,
    and element text such as <Password>...</Password>
  - the password part of connection strings, quoted or not, and of user:pass@ URLs
Masked by value shape, whatever the key:
  - URL query parameters whose name looks secret (token, sig, key, code...)
  - Bearer tokens, JWTs, common API-key prefixes, PEM private-key blocks
Keys that only describe a secret (expiry, URL, name, enabled, length) are left
alone. UTF-16 files are detected by BOM or NUL bytes; a file whose encoding cannot
be determined is refused rather than printed.

Known gaps: values spread over lines in other ways, secrets inside free text,
binary formats. Masking is pattern-based: review the output before quoting it.
Standard library only.
"""
import re
import sys

SECRET = re.compile(
    r"(pass(word|wd|phrase)?|pwd|(?:^|[_.\-])pw(?:$|[_.\-])|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|"
    r"\bkey\b|key$|cred|salt|sign(ature|ing)?|cert|auth|hash|connection[_-]?string|conn[_-]?str)",
    re.I,
)
DESCRIPTIVE = re.compile(
    r"(expir\w*|minutes|seconds|ttl|url|uri|endpoint|enabled?|name|length|type|path|issuer|audience)$", re.I
)

# By value shape
PEM_BEGIN = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
PEM_END = re.compile(r"-----END [A-Z ]*PRIVATE KEY-----")
JWT = re.compile(r"\beyJ[\w-]{5,}\.[\w-]{5,}\.[\w-]{5,}")
PREFIXED = re.compile(
    r"\b(?:sk_live_|sk_test_|rk_live_|sk-|ghp_|gho_|ghs_|github_pat_|glpat-|xox[abprs]-|AKIA|ASIA|AIza)[\w-]{8,}"
)
BEARER = re.compile(r"(\b(?:Bearer|Basic)\s+)([\w\-.~+/=]{8,})", re.I)
QUERY = re.compile(
    r"([?&;][^=&\s\"'#]*?(?:token|sig|signature|secret|key|password|pwd|code|auth)[^=&\s\"'#]*=)([^&;\s\"'#<]+)",
    re.I,
)

# By key
CONN_PASSWORD = re.compile(r"((?<=[;\"',])\s*(?:password|pwd)\s*=\s*)(?!<MASK)(\"[^\"]*\"|'[^']*'|[^;\"'<>\s]*)", re.I)
URL_PASSWORD = re.compile(r"(://[^:/@\s]+:)(\S+)(@[^@\s]*)")
JSON_PAIR = re.compile(r'"(?P<key>[^"]+)"(?P<mid>\s*:\s*)(?P<val>"(?:[^"\\]|\\.)*"|-?\d[\d.eE+-]*)')
KV = re.compile(
    r"^(?P<pre>\s*(?:-\s+)?(?:export\s+)?(?P<key>[\w.\-]+)\s*[=:]\s*)"
    r"(?P<val>\"[^\"]*\"|'[^']*'|[^\r\n]*?)(?P<post>\s+#.*)?$"
)
NAME_ONLY = re.compile(r"^\s*-?\s*name\s*[:=]\s*[\"']?(?P<name>[\w.\-]+)[\"']?\s*$", re.I)
VALUE_LINE = re.compile(r"^(?P<pre>\s*-?\s*value\s*[:=]\s*)(?P<val>.*?)\s*$", re.I)
XML_ATTR = re.compile(r'(?P<key>[\w.\-:]+)(?P<eq>\s*=\s*)"(?P<val>[^"]*)"')
XML_NAMED = re.compile(r'\b(?:key|name)\s*=\s*"(?P<name>[^"]*)"', re.I)
XML_VALUE_ATTR = re.compile(r'(\bvalue\s*=\s*")([^"]*)(")', re.I)
XML_ELEMENT = re.compile(r"<(?P<tag>[\w.\-:]+)(?P<attrs>[^<>]*)>(?P<val>[^<]*)</(?P=tag)>")
XML_VALUE_ELEMENT = re.compile(r"(<value[^<>]*>)([^<]*)(</value>)", re.I)
JSON_ARRAY_START = re.compile(r'"(?P<key>[^"]+)"\s*:\s*\[')
JSON_SCALAR = re.compile(r'"(?:[^"\\]|\\.)*"|-?\d[\d.eE+-]*')
LIST_ITEM = re.compile(r"^(?P<pre>\s*-\s+)(?P<val>.+?)\s*$")
JSON_KEY_ONLY = re.compile(r'^\s*"(?P<key>[^"]+)"\s*:\s*$')
JSON_VALUE_ONLY = re.compile(r'^(?P<pre>\s*)(?P<val>"(?:[^"\\]|\\.)*"|-?\d[\d.eE+-]*)(?P<post>,?\s*)$')
BLOCK_MARKERS = ("|", ">", "|-", ">-", "|+", ">+")


def mask(value):
    return f"<MASK len={len(value)} empty={value == ''}>"


def mask_keep_quotes(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[0] + mask(value[1:-1]) + value[0]
    return mask(value)


def is_secret_key(key):
    return bool(SECRET.search(key)) and not DESCRIPTIVE.search(key)


class Masker:
    def __init__(self):
        self.in_pem = False
        self.block_indent = None    # YAML block string under a secret key
        self.pending_value = False  # the next value line or <value> belongs to a secret name
        self.parent_indent = None   # YAML mapping under a secret parent key: mask every child value
        self.in_array = False       # JSON array under a secret key, spanning lines

    def line(self, line):
        if self.in_pem:
            if PEM_END.search(line):
                self.in_pem = False
                return line
            return mask(line.strip())
        begin = PEM_BEGIN.search(line)
        if begin:
            if PEM_END.search(line):
                return line[:begin.end()] + mask(line[begin.end():])
            self.in_pem = True
            rest = line[begin.end():]
            return line[:begin.end()] + (mask(rest) if rest.strip() else rest)

        if self.block_indent is not None:
            indent = len(line) - len(line.lstrip())
            if line.strip() and indent > self.block_indent:
                return line[:indent] + mask(line.strip())
            if line.strip():
                self.block_indent = None

        if self.pending_value:
            m = VALUE_LINE.match(line)
            if m:
                self.pending_value = False
                return m.group("pre") + mask_keep_quotes(m.group("val"))
            if XML_VALUE_ELEMENT.search(line):
                self.pending_value = False
                return XML_VALUE_ELEMENT.sub(lambda x: x.group(1) + mask(x.group(2)) + x.group(3), line)
            j = JSON_VALUE_ONLY.match(line)
            if j:
                self.pending_value = False
                return j.group("pre") + mask_keep_quotes(j.group("val")) + j.group("post")
            if line.strip():
                self.pending_value = False

        if self.in_array:
            end = line.find("]")
            head, tail = (line, "") if end < 0 else (line[:end], line[end:])
            self.in_array = end < 0
            return JSON_SCALAR.sub(lambda m: mask_keep_quotes(m.group(0)), head) + tail

        if self.parent_indent is not None:
            indent = len(line) - len(line.lstrip())
            if line.strip() and indent <= self.parent_indent:
                self.parent_indent = None
            elif line.strip():
                child = KV.match(line)
                if child and child.group("val") and "<MASK" not in child.group("val"):
                    if child.group("val").strip() in BLOCK_MARKERS:
                        return line
                    return child.group("pre") + mask_keep_quotes(child.group("val")) + (child.group("post") or "")
                item = LIST_ITEM.match(line)
                if item and "<MASK" not in item.group("val"):
                    return item.group("pre") + mask_keep_quotes(item.group("val"))
                return line

        line = JWT.sub(lambda m: mask(m.group(0)), line)
        line = PREFIXED.sub(lambda m: mask(m.group(0)), line)
        line = BEARER.sub(lambda m: m.group(1) + mask(m.group(2)), line)
        line = QUERY.sub(lambda m: m.group(1) + mask(m.group(2)), line)
        line = CONN_PASSWORD.sub(lambda m: m.group(1) + mask_keep_quotes(m.group(2)), line)
        line = URL_PASSWORD.sub(lambda m: m.group(1) + mask(m.group(2)) + m.group(3), line)

        if line.lstrip().startswith("<"):
            return self.xml(line)

        arr = JSON_ARRAY_START.search(line)
        if arr and is_secret_key(arr.group("key")):
            start = arr.end()
            end = line.find("]", start)
            body = line[start:] if end < 0 else line[start:end]
            self.in_array = end < 0
            rest = "" if end < 0 else line[end:]
            return line[:start] + JSON_SCALAR.sub(lambda m: mask_keep_quotes(m.group(0)), body) + rest

        if JSON_PAIR.search(line):
            def pair(m):
                if is_secret_key(m.group("key")) and "<MASK" not in m.group("val"):
                    return f'"{m.group("key")}"{m.group("mid")}{mask_keep_quotes(m.group("val"))}'
                return m.group(0)
            return JSON_PAIR.sub(pair, line)

        k = JSON_KEY_ONLY.match(line)
        if k:
            self.pending_value = is_secret_key(k.group("key"))
            return line

        n = NAME_ONLY.match(line)
        if n:
            self.pending_value = is_secret_key(n.group("name"))
            return line

        m = KV.match(line)
        if m and is_secret_key(m.group("key")):
            val = m.group("val")
            if "<MASK" in val:
                return line
            if val.strip() in BLOCK_MARKERS:
                self.block_indent = len(line) - len(line.lstrip())
                return line
            if val == "" and line.rstrip().endswith(":"):
                self.parent_indent = len(line) - len(line.lstrip())
                return line  # YAML parent key: its children are masked
            return m.group("pre") + mask_keep_quotes(val) + (m.group("post") or "")
        return line

    def xml(self, line):
        named = XML_NAMED.search(line)
        if named and is_secret_key(named.group("name")):
            if XML_VALUE_ATTR.search(line):
                line = XML_VALUE_ATTR.sub(lambda m: m.group(1) + mask(m.group(2)) + m.group(3), line)
            elif XML_VALUE_ELEMENT.search(line):
                line = XML_VALUE_ELEMENT.sub(lambda m: m.group(1) + mask(m.group(2)) + m.group(3), line)
            else:
                self.pending_value = True

        def element(m):
            if is_secret_key(m.group("tag")) and "<MASK" not in m.group("val"):
                return f'<{m.group("tag")}{m.group("attrs")}>{mask(m.group("val"))}</{m.group("tag")}>'
            return m.group(0)
        line = XML_ELEMENT.sub(element, line)

        def attr(m):
            if m.group("key").lower() in ("key", "name", "value"):
                return m.group(0)
            if is_secret_key(m.group("key")) and "<MASK" not in m.group("val"):
                return f'{m.group("key")}{m.group("eq")}"{mask(m.group("val"))}"'
            return m.group(0)
        return XML_ATTR.sub(attr, line)


def decode(raw):
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8", errors="replace")
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16", errors="replace")
    head = raw[:4096]
    if head and head.count(0) > len(head) // 4:
        even, odd = head[0::2].count(0), head[1::2].count(0)
        text = raw.decode("utf-16-le" if odd > even else "utf-16-be", errors="replace")
    else:
        text = raw.decode("utf-8", errors="replace")
    return None if "\x00" in text else text


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    status = 0
    for path in argv:
        print(f"===== {path}")
        try:
            with open(path, "rb") as f:
                text = decode(f.read())
        except OSError as e:
            print(f"SKIPPED: {e.strerror}")
            status = 1
            continue
        if text is None:
            print("REFUSED: encoding could not be determined; nothing printed")
            status = 1
            continue
        masker = Masker()
        for i, line in enumerate(text.splitlines(), 1):
            print(f"{i}: {masker.line(line)}")
    return status


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
