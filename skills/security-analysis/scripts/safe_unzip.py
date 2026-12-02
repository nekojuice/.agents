"""Extract a zip archive only when every member stays inside the target folder.

Usage: python -I safe_unzip.py [--max-bytes N] <archive.zip> <target-folder> [<archive.zip> <target-folder> ...]

Refuses an archive, extracting nothing from it, when:
  - the target folder exists and is not empty;
  - any member has an absolute path or drive letter, resolves outside the target,
    or is a symbolic link;
  - two members would land on the same path: the same name twice, or names that differ
    only in letter case (they would overwrite each other on a case-insensitive file system);
  - the total uncompressed size exceeds --max-bytes (default 2 GiB).
Members are extracted into a temporary folder beside the target, which becomes the
target only when every member was written; when extraction fails part-way, the
temporary folder is removed and the target is not created.
A missing, damaged, or encrypted archive is reported in one line and the next pair
is still processed. Exit code 0 when every archive was extracted, 1 otherwise.
Standard library only.
"""
import os
import shutil
import stat
import sys
import zipfile

DEFAULT_MAX = 2 * 1024 ** 3


def problems(zf, root, max_bytes):
    bad = []
    seen = {}
    total = 0
    for info in zf.infolist():
        name = info.filename
        total += info.file_size
        if stat.S_ISLNK(info.external_attr >> 16):
            bad.append((name, "symbolic link"))
            continue
        if name.startswith(("/", "\\")) or (len(name) > 1 and name[1] == ":"):
            bad.append((name, "absolute path"))
            continue
        dest = os.path.realpath(os.path.join(root, name))
        if os.path.commonpath([root, dest]) != root:
            bad.append((name, "outside target"))
            continue
        key = os.path.normcase(dest).lower()
        if key in seen:
            first, first_dir = seen[key]
            if not (first_dir and info.is_dir()):
                why = "duplicate of" if first.rstrip("/\\") == name.rstrip("/\\") else "differs only in case from"
                bad.append((name, f"{why} {first}"))
        else:
            seen[key] = (name, info.is_dir())
    if total > max_bytes:
        bad.append(("(archive)", f"uncompressed size {total} exceeds {max_bytes} bytes"))
    return bad


def extract(archive, target, max_bytes):
    root = os.path.realpath(target)
    if os.path.exists(root) and (not os.path.isdir(root) or os.listdir(root)):
        print(f"REFUSED {archive}: target {target} exists and is not an empty folder")
        return False
    try:
        with zipfile.ZipFile(archive) as zf:
            bad = problems(zf, root, max_bytes)
            if bad:
                print(f"REFUSED {archive}: {len(bad)} problem(s)")
                for name, why in bad[:20]:
                    print(f"  {why}: {name}")
                return False
            staging = f"{root}.partial-{os.getpid()}"
            try:
                os.makedirs(staging)
                zf.extractall(staging)
                if os.path.isdir(root):
                    os.rmdir(root)
                os.replace(staging, root)
            except BaseException:
                shutil.rmtree(staging, ignore_errors=True)
                print(f"FAILED {archive}: extraction stopped; {target} was not created")
                raise
            print(f"extracted {archive} -> {target} ({len(zf.infolist())} members)")
            return True
    except FileNotFoundError:
        print(f"SKIPPED {archive}: file not found")
    except zipfile.BadZipFile:
        print(f"SKIPPED {archive}: not a zip file or damaged")
    except (RuntimeError, OSError, ValueError) as e:
        print(f"SKIPPED {archive}: {e}")
    return False


def main(argv):
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    max_bytes = DEFAULT_MAX
    if argv[:1] == ["--max-bytes"] and len(argv) > 1:
        max_bytes = int(argv[1])
        argv = argv[2:]
    if not argv or len(argv) % 2:
        print(__doc__)
        return 2
    ok = [extract(a, t, max_bytes) for a, t in zip(argv[0::2], argv[1::2])]
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
