#!/usr/bin/env python3
"""Rewrite the patch list of README.md (between the PATCHES markers) from patches/topics.

  python3 tools/patch-table.py          rewrite README.md
  python3 tools/patch-table.py --check  fail if README.md is out of date
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import series

out = []
for t in series.load():
    out.append(f"### {t['title']}\n\n{t['what']}\n\n| Patch | Applies to |\n|---|---|")
    for p in t["patches"]:
        out.append(f"| [{p['subject']}](patches/{p['file']}) | {p['scope']} |")
    out.append("")
block = "<!-- PATCHES -->\n" + "\n".join(out) + "<!-- /PATCHES -->"

path = os.path.join(series.HERE, "README.md")
s = open(path, encoding="utf-8").read()
new = re.sub(r"<!-- PATCHES -->.*<!-- /PATCHES -->", lambda m: block, s, flags=re.S)
if "--check" in sys.argv:
    sys.exit(0 if new == s else "README.md patch list is out of date: run tools/patch-table.py")
open(path, "w", encoding="utf-8", newline="\n").write(new)
