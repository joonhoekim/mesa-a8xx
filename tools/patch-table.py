#!/usr/bin/env python3
"""Rewrite the patch list of README.md (between the PATCHES markers) from patches/*.patch.

  python3 tools/patch-table.py          rewrite README.md
  python3 tools/patch-table.py --check  fail if README.md is out of date
"""
import glob, os, re, sys

# first patch, last patch, title, what the group does
GROUPS = [
    (1, 3, "Fixes", "Bugs that are independent of the rest."),
    (4, 6, "OpenCL fast math", "Honour `-cl-fast-relaxed-math` in division, sin and cos."),
    (7, 8, "Uniform global loads", "Load a value that every fiber reads from the same address once per wave."),
    (9, 9, "Local-size variants", "Compile an OpenCL kernel for the local size it is enqueued with."),
    (10, 10, "Buffer memory", "CPU reads of OpenCL buffers no longer go through write-combined memory."),
    (11, 11, "Adreno 840 scalar ALU", "A device setting."),
    (12, 14, "Private arrays and constant tables", "Keep small arrays and lookup tables out of memory."),
    (15, 16, "Run-time loop unrolling", "Unroll loops whose trip count is only known at run time."),
    (17, 17, "Signed division", "Divide by powers of two without a multiply."),
    (18, 20, "Compute dispatch order on a8xx", "Launch workgroups and work-items in linear order where that is faster."),
    (21, 22, "Loop strength reduction", "Replace integer multiplies by induction variables."),
    (23, 24, "ir3 code generation for compute", "Register pressure and SSBO loads at uniform addresses."),
    (25, 26, "Store forwarding", "A load after an if that stores in both branches takes the stored value."),
    (27, 31, "Texel-buffer reads", "Read OpenCL buffers nothing writes through the texture path, which caches them."),
    (32, 35, "More ir3, freedreno and rusticl changes", "Double wavesize, loop unrolling limit, predication, queue flushing."),
    (36, 39, "GPU clock while the CPU waits", "Tell the kernel when someone is blocked on a fence."),
]
SCOPE = {1: "fix", 2: "fix", 3: "a7xx and a8xx, fix", 11: "Adreno 840", 18: "a8xx", 19: "a8xx",
         20: "a8xx", 23: "a8xx", 32: "a8xx"}

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
subj = {}
for f in sorted(glob.glob(os.path.join(here, "patches", "*.patch"))):
    s = open(f, encoding="utf-8").read()
    m = re.search(r"^Subject: \[PATCH\] (.*(?:\n .*)*)", s, re.M)
    subj[int(os.path.basename(f)[:4])] = (re.sub(r"\n ", " ", m.group(1)), os.path.basename(f))
assert sorted(subj) == list(range(1, GROUPS[-1][1] + 1)), sorted(subj)

out = []
for a, b, title, what in GROUPS:
    out.append(f"### {title}\n\n{what}\n\n| # | Patch | Applies to |\n|---|---|---|")
    for n in range(a, b + 1):
        out.append(f"| {n:04d} | [{subj[n][0]}](patches/{subj[n][1]}) | {SCOPE.get(n, '')} |")
    out.append("")
block = "<!-- PATCHES -->\n" + "\n".join(out) + "<!-- /PATCHES -->"

p = os.path.join(here, "README.md")
s = open(p, encoding="utf-8").read()
new = re.sub(r"<!-- PATCHES -->.*<!-- /PATCHES -->", lambda m: block, s, flags=re.S)
if "--check" in sys.argv:
    sys.exit(0 if new == s else "README.md patch list is out of date")
open(p, "w", encoding="utf-8", newline="\n").write(new)
