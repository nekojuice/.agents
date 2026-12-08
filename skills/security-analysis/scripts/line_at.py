"""Print a line by number, or the numbers of lines that match, counting lines by LF only.

Usage:
  python -I line_at.py <file> <line> [-C <n>] [--width <n>] [--encoding <name>]
  python -I line_at.py <file> --find <regex> [--max <n>] [--encoding <name>]
  python -I line_at.py <file> --count

Lines are numbered from 1 and split only on LF (0x0A), reading the file as bytes. A lone CR
inside a field does not start a new line, unlike text-mode readers in many tools and editors.
This is the line-number rule every worker and the orchestrator use, so a file:line cited by
one is found by the other. UTF-16 and UTF-32 are not supported: such an --encoding is refused,
and so is a file that starts with their byte-order mark; convert those files to UTF-8 first.

  <line>     print that line, with -C lines of context before and after (default 0). Each
             printed line is cut to --width characters (default 200) and says how many bytes
             the whole line has; a trailing CR is dropped, other control characters, including
             a lone CR, are shown as visible symbols, and invisible format or direction
             characters as <U+XXXX>.
  --find     print only the numbers of matching lines, never their content, so personal data
             or secrets in a matching line are not printed. A trailing CR is removed before
             matching, so $ works on CRLF files. Stops after --max matches (default 1000) and
             says so. Only the first 1 MiB of each line is searched; a note says how many
             lines were longer.
  --count    print the number of lines.

Reads only; reads the file in chunks, so large files and very long lines are fine.
Standard library only.
Exit code 0 on success, 1 when the line does not exist or the file cannot be read, 2 on usage
errors (including an unknown --encoding or a bad regex).
"""
import argparse
import codecs
import re
import sys
import unicodedata

CHUNK = 1 << 20
KEEP = 1 << 20
CONTROL = {i: 0x2400 + i for i in range(32) if i != 9}
CONTROL[0x7F] = 0x2421
BIDI = {0x061C, 0x200E, 0x200F, 0x2028, 0x2029} | set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))


def lines(f):
    """Yield (first KEEP bytes of the line, whole length in bytes), splitting on LF only."""
    buf, total = bytearray(), 0
    while True:
        chunk = f.read(CHUNK)
        if not chunk:
            break
        start = 0
        while True:
            i = chunk.find(b"\n", start)
            piece = chunk[start:] if i < 0 else chunk[start:i + 1]
            room = KEEP - len(buf)
            if room > 0:
                buf += piece[:room]
            total += len(piece)
            if i < 0:
                break
            yield bytes(buf), total
            buf, total = bytearray(), 0
            start = i + 1
    if total:
        yield bytes(buf), total


def visible(ch):
    o = ord(ch)
    if o in CONTROL:
        return chr(CONTROL[o])
    if 0x80 <= o <= 0x9F or o in BIDI or unicodedata.category(ch) == "Cf":
        return f"<U+{o:04X}>"
    return ch


def strip_eol(raw):
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if raw.endswith(b"\r"):
        raw = raw[:-1]
    return raw


def show(raw, total, encoding, width):
    text = strip_eol(raw).decode(encoding, errors="replace")
    out = "".join(visible(c) for c in text[:width])
    if len(text) > width or total > len(raw):
        out += f" … [line is {total} bytes]"
    return out


def main(argv):
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("file", nargs="?")
    p.add_argument("line", nargs="?", type=int)
    p.add_argument("-C", type=int, default=0)
    p.add_argument("--width", type=int, default=200)
    p.add_argument("--encoding", default="utf-8")
    p.add_argument("--find")
    p.add_argument("--max", type=int, default=1000)
    p.add_argument("--count", action="store_true")
    p.add_argument("-h", "--help", action="store_true")
    try:
        a = p.parse_args(argv)
    except SystemExit:
        return 2
    modes = (a.line is not None) + bool(a.find) + a.count
    if a.help or not a.file or modes != 1 or a.C < 0 or a.width < 1 or a.max < 1:
        print(__doc__)
        return 0 if a.help else 2
    try:
        name = codecs.lookup(a.encoding).name
    except LookupError:
        print(f"ERROR unknown encoding {a.encoding}")
        return 2
    if name.startswith(("utf-16", "utf-32")):
        print("ERROR UTF-16 and UTF-32 cannot be split on LF bytes; convert the file to UTF-8 first")
        return 2
    rx = None
    if a.find:
        try:
            rx = re.compile(a.find)
        except re.error as e:
            print(f"ERROR bad regex: {e}")
            return 2
    try:
        f = open(a.file, "rb")
    except OSError as e:
        print(f"ERROR cannot read {a.file}: {e.strerror}")
        return 1
    with f:
        head = f.read(4)
        f.seek(0)
        if head.startswith((b"\xff\xfe", b"\xfe\xff")) or head in (b"\x00\x00\xfe\xff",):
            print(f"ERROR {a.file} starts with a UTF-16 or UTF-32 mark; convert it to UTF-8 first")
            return 1
        if a.count:
            print(sum(1 for _ in lines(f)))
            return 0
        if rx:
            hits, long_lines = 0, 0
            for n, (raw, total) in enumerate(lines(f), 1):
                if total > len(raw):
                    long_lines += 1
                if rx.search(strip_eol(raw).decode(a.encoding, errors="replace")):
                    hits += 1
                    print(n)
                    if hits >= a.max:
                        print(f"stopped after {a.max} matches")
                        break
            print(f"{hits} matching line(s)", file=sys.stderr)
            if long_lines:
                print(f"note: {long_lines} line(s) longer than 1 MiB were searched only in their first 1 MiB", file=sys.stderr)
            return 0
        if a.line < 1:
            print("ERROR line numbers start at 1")
            return 1
        lo, hi = max(1, a.line - a.C), a.line + a.C
        found = False
        for n, (raw, total) in enumerate(lines(f), 1):
            if n < lo:
                continue
            if n > hi:
                break
            if n == a.line:
                found = True
            mark = ">" if n == a.line else " "
            print(f"{mark}{n}: {show(raw, total, a.encoding, a.width)}")
        if not found:
            print(f"ERROR {a.file} has fewer than {a.line} lines")
            return 1
        return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
