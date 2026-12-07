"""The patch series and its topics, shared by the tools.

patches/NNNN-*.patch are applied in file order. The numbers only give the order and
change when a patch is inserted; notes and site pages refer to a patch by its id.

patches/topics lists every patch once, in apply order, grouped by topic:

  ## Title
  One line saying what the topic does.
  id | subject of the patch
  id | subject of the patch | applies to

The subject has to match the patch file exactly, so rewording a patch fails here
and the id (and with it notes/ID.md and the page address) stays as it is.
"""
import glob, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch_files():
    """[(number, file name, path, subject)] in apply order."""
    res = []
    for f in sorted(glob.glob(os.path.join(HERE, "patches", "*.patch"))):
        s = open(f, encoding="utf-8").read()
        m = re.search(r"^Subject: \[PATCH\] (.*(?:\n .*)*)", s, re.M)
        res.append((int(os.path.basename(f)[:4]), os.path.basename(f), f, re.sub(r"\n ", " ", m.group(1))))
    return res


def load():
    """[{title, what, patches: [{id, n, file, path, subject, scope}]}], checked."""
    topics, err = [], []
    for line in open(os.path.join(HERE, "patches", "topics"), encoding="utf-8").read().split("\n"):
        line = line.strip()
        if not line or (line.startswith("#") and not line.startswith("## ")):
            continue
        if line.startswith("## "):
            topics.append({"title": line[3:], "what": None, "patches": []})
        elif not topics:
            raise SystemExit("patches/topics: a line comes before the first '## Title'")
        elif topics[-1]["what"] is None:
            topics[-1]["what"] = line
        else:
            parts = [x.strip() for x in line.split(" | ")]
            if len(parts) < 2 or not re.fullmatch(r"[a-z0-9-]+", parts[0]):
                raise SystemExit(f"patches/topics: bad line: {line}")
            topics[-1]["patches"].append({"id": parts[0], "subject": parts[1],
                                          "scope": parts[2] if len(parts) > 2 else ""})
    listed = [p for t in topics for p in t["patches"]]
    files = patch_files()
    ids = [p["id"] for p in listed]
    err += [f"id used twice: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if [p["subject"] for p in listed] != [f[3] for f in files]:
        a, b = [p["subject"] for p in listed], [f[3] for f in files]
        for k in range(max(len(a), len(b))):
            if k >= len(a) or k >= len(b) or a[k] != b[k]:
                err.append(f"position {k + 1}: topics has {a[k] if k < len(a) else None!r}, "
                           f"patches/ has {b[k] if k < len(b) else None!r}")
                break
    notes = {os.path.basename(f)[:-3] for f in glob.glob(os.path.join(HERE, "notes", "*.md"))} - {"index"}
    err += [f"notes/{n}.md has no patch" for n in sorted(notes - set(ids))]
    if err:
        raise SystemExit("patches/topics:\n  " + "\n  ".join(err))
    for p, f in zip(listed, files):
        p["n"], p["file"], p["path"] = f[0], f[1], f[2]
    return topics
