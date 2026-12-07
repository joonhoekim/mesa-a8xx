#!/usr/bin/env python3
"""Build the static site: one page per patch (message, notes, highlighted diff) and an index.

  python3 tools/site.py [OUTDIR]        default OUTDIR: _site

Sources: patches/*.patch, notes/NNNN.md (optional), the GROUPS table in patch-table.py.

notes/NNNN.md is plain paragraphs (with `code` and blank-line breaks) shown above the diff.
A paragraph that starts with a line

  @ path/to/file.c | text

is instead attached under the first line of that file's diff that contains `text`.
The build fails when the anchor is not found, so notes cannot drift from the patches.
"""
import glob, html, importlib.util, os, re, sys

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "_site"))
spec = importlib.util.spec_from_file_location("pt", os.path.join(here, "tools", "patch-table.py"))
src = open(spec.origin, encoding="utf-8").read().split("\nhere = ")[0]
ns = {}
exec(src, ns)
GROUPS, SCOPE = ns["GROUPS"], ns["SCOPE"]
REPO = "https://github.com/joonhoekim/mesa-a8xx"
BASE = open(os.path.join(here, "BASE")).read().strip()
esc = html.escape

CSS = """
:root{--bg:#fbfaf7;--fg:#1d1f21;--mut:#666c73;--line:#e2dfd8;--card:#fff;--acc:#0b6e6e;
--add:#e6f4ea;--addm:#bfe3c9;--del:#fbe9e7;--delm:#f3c4bf;--hunk:#eef1f6;--note:#fff7da;--noteb:#e2c35c;
--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#15171a;--fg:#e4e2dd;--mut:#9aa0a6;--line:#2c3036;--card:#1c1f23;
--acc:#5fc9c1;--add:#12301f;--addm:#1f5234;--del:#3a1b1b;--delm:#6a2c2c;--hunk:#20262f;--note:#33290f;--noteb:#8a7226}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
header.top{border-bottom:1px solid var(--line);padding:14px 24px;display:flex;gap:18px;align-items:baseline;flex-wrap:wrap}
header.top b{font-size:17px}header.top span{color:var(--mut);font-size:14px}
main{max-width:1060px;margin:0 auto;padding:28px 24px 80px}
h1{font-size:28px;line-height:1.25;margin:0 0 10px}h2{font-size:20px;margin:38px 0 6px}
p{margin:0 0 14px;max-width:74ch}.mut{color:var(--mut)}
code{font:0.9em var(--mono);background:var(--hunk);padding:1px 5px;border-radius:4px}
pre.msg{font:14px/1.55 var(--mono);white-space:pre-wrap;background:var(--card);border:1px solid var(--line);
border-radius:8px;padding:16px 18px;margin:0 0 20px;overflow-x:auto}
.tag{display:inline-block;font-size:12px;border:1px solid var(--line);border-radius:99px;padding:1px 9px;
color:var(--mut);margin-left:8px;vertical-align:middle;white-space:nowrap}
ul.patches{list-style:none;padding:0;margin:8px 0 0;border:1px solid var(--line);border-radius:8px;background:var(--card)}
ul.patches li{padding:9px 14px;border-top:1px solid var(--line);display:flex;gap:14px;align-items:baseline}
ul.patches li:first-child{border-top:0}ul.patches .n{font:13px var(--mono);color:var(--mut)}
ul.patches .st{margin-left:auto;font:12px var(--mono);color:var(--mut);white-space:nowrap}
.note{background:var(--note);border-left:3px solid var(--noteb);padding:10px 14px;margin:0 0 16px;border-radius:0 6px 6px 0}
.note p:last-child{margin:0}
.file{border:1px solid var(--line);border-radius:8px;margin:0 0 22px;overflow:hidden;background:var(--card)}
.file>h3{margin:0;padding:8px 14px;font:13px var(--mono);border-bottom:1px solid var(--line);
display:flex;gap:10px;position:sticky;top:0;background:var(--card)}
.file>h3 .st{margin-left:auto;color:var(--mut)}
.diff{overflow-x:auto}
table.d{border-collapse:collapse;font:13px/1.5 var(--mono);width:100%}
table.d td{padding:0 10px;white-space:pre;vertical-align:top}
table.d td.ln{color:var(--mut);text-align:right;user-select:none;width:1%;padding:0 8px;opacity:.75}
tr.a td{background:var(--add)}tr.a td.ln{background:var(--addm)}
tr.r td{background:var(--del)}tr.r td.ln{background:var(--delm)}
tr.h td{background:var(--hunk);color:var(--mut)}
tr.nt td{padding:8px 12px;white-space:normal;font:15px/1.55 system-ui,sans-serif;background:var(--note);
border-left:3px solid var(--noteb)}tr.nt p{margin:0 0 8px}tr.nt p:last-child{margin:0}
.k{color:#8250df}.c{color:var(--mut);font-style:italic}.s{color:#0a7d4f}
@media(prefers-color-scheme:dark){.k{color:#c9a0ff}.s{color:#7fd6a4}}
nav.pn{display:flex;justify-content:space-between;gap:20px;margin:34px 0 0;font-size:15px}
nav.pn a{max-width:46%}
"""

KW = re.compile(r"\b(if|else|for|while|do|return|break|continue|switch|case|default|struct|static|const|"
                r"bool|void|unsigned|int|uint32_t|uint64_t|uint8_t|uint16_t|float|double|true|false|NULL|"
                r"fn|let|mut|pub|impl|match|use|unsafe|self|Self|Some|None|Ok|Err|enum|union|typedef|sizeof|"
                r"inline|goto|def|import|from|in|not|and|or|None|True|False)\b")
TOK = re.compile(r"(/\*.*?\*/|//.*$|#\s*\w+|\"(?:[^\"\\]|\\.)*\")")


def hl(code):
    """Light highlighting of one line: comments, strings, keywords."""
    res = []
    pos = 0
    for m in TOK.finditer(code):
        res.append(KW.sub(lambda k: f'<span class="k">{k.group(0)}</span>', esc(code[pos:m.start()])))
        t = m.group(0)
        cls = "s" if t.startswith('"') else ("k" if t.startswith("#") else "c")
        res.append(f'<span class="{cls}">{esc(t)}</span>')
        pos = m.end()
    res.append(KW.sub(lambda k: f'<span class="k">{k.group(0)}</span>', esc(code[pos:])))
    return "".join(res)


def para(text):
    t = esc(text.strip())
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return "".join(f"<p>{p}</p>" for p in re.split(r"\n\s*\n", t) if p.strip())


def parse(path):
    s = open(path, encoding="utf-8").read()
    head, rest = s.split("\n---\n", 1)
    hdr, body = head.split("\n\n", 1)
    subj = re.sub(r"\n ", " ", re.search(r"^Subject: \[PATCH\] (.*(?:\n .*)*)", hdr, re.M).group(1))
    date = re.search(r"^Date: \w+, (\d+ \w+ \d+)", hdr, re.M).group(1)
    lines = body.rstrip("\n").split("\n")
    while lines and re.match(r"^(Signed-off-by|Assisted-by): ", lines[-1]):
        lines.pop()
    files = []
    for chunk in re.split(r"^diff --git ", rest, flags=re.M)[1:]:
        cl = chunk.split("\n")
        name = cl[0].split(" b/", 1)[1]
        new = any(l.startswith("new file mode") for l in cl[:4])
        i = next(k for k, l in enumerate(cl) if l.startswith("@@"))
        rows, a, b = [], 0, 0
        for l in cl[i:]:
            if l.startswith("-- ") and rows:
                break
            if l.startswith("@@"):
                m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", l)
                a, b = int(m.group(1)), int(m.group(2))
                rows.append(("h", "", "", l))
            elif l.startswith("+"):
                rows.append(("a", "", b, l[1:])); b += 1
            elif l.startswith("-"):
                rows.append(("r", a, "", l[1:])); a += 1
            elif l.startswith("\\"):
                continue
            else:
                rows.append(("x", a, b, l[1:])); a += 1; b += 1
        while rows and rows[-1][0] == "x" and rows[-1][3] == "":
            rows.pop()
        files.append({"name": name, "new": new, "rows": rows,
                      "add": sum(r[0] == "a" for r in rows), "del": sum(r[0] == "r" for r in rows)})
    return {"subject": subj, "date": date, "body": "\n".join(lines).rstrip(), "files": files,
            "file": os.path.basename(path)}


def notes_for(n):
    p = os.path.join(here, "notes", f"{n:04d}.md")
    intro, anchored = [], []
    if os.path.exists(p):
        for blk in re.split(r"\n\s*\n", open(p, encoding="utf-8").read().strip()):
            m = re.match(r"@ (\S+) \| (.+)\n([\s\S]+)", blk)
            if m:
                anchored.append((m.group(1), m.group(2).strip(), m.group(3)))
            elif blk.strip():
                intro.append(blk)
    return intro, anchored


def page(title, body, root=""):
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>'
            f'<link rel="stylesheet" href="{root}style.css">'
            f'<header class="top"><b><a href="{root}index.html">Mesa patches for Adreno 8xx compute</a></b>'
            f'<span>Turnip and rusticl on freedreno</span><span><a href="{REPO}">source</a></span></header>'
            f"<main>{body}</main></html>")


patches = {int(os.path.basename(f)[:4]): parse(f) for f in sorted(glob.glob(os.path.join(here, "patches", "*.patch")))}
group_of = {n: g for g in GROUPS for n in range(g[0], g[1] + 1)}
os.makedirs(os.path.join(out, "p"), exist_ok=True)
open(os.path.join(out, "style.css"), "w", encoding="utf-8", newline="\n").write(CSS)

for n, p in patches.items():
    intro, anchored = notes_for(n)
    g = group_of[n]
    b = [f'<p class="mut"><a href="../index.html#g{g[0]}">{esc(g[2])}</a> · patch {n} of {len(patches)}'
         f' · {p["date"]}</p><h1>{esc(p["subject"])}</h1>']
    if SCOPE.get(n):
        b.append(f'<p><span class="tag" style="margin:0">{esc(SCOPE[n])}</span></p>')
    b.append(f'<pre class="msg">{esc(p["body"])}</pre>')
    for t in intro:
        b.append(f'<div class="note">{para(t)}</div>')
    used = set()
    for f in p["files"]:
        b.append(f'<div class="file"><h3><span>{esc(f["name"])}</span>'
                 f'{"<span class=tag>new file</span>" if f["new"] else ""}'
                 f'<span class="st">+{f["add"]} −{f["del"]}</span></h3><div class="diff"><table class="d">')
        for kind, a, bb, text in f["rows"]:
            if kind == "h":
                b.append(f'<tr class="h"><td class="ln"></td><td class="ln"></td><td>{esc(text)}</td></tr>')
                continue
            cls = {"a": "a", "r": "r", "x": ""}[kind]
            sign = {"a": "+", "r": "−", "x": " "}[kind]
            b.append(f'<tr class="{cls}"><td class="ln">{a}</td><td class="ln">{bb}</td><td>{sign} {hl(text)}</td></tr>')
            for i, (fn, key, txt) in enumerate(anchored):
                if i not in used and f["name"].endswith(fn) and key in text and kind != "r":
                    used.add(i)
                    b.append(f'<tr class="nt"><td colspan="3">{para(txt)}</td></tr>')
        b.append("</table></div></div>")
    missing = [anchored[i][:2] for i in range(len(anchored)) if i not in used]
    if missing:
        sys.exit(f"notes/{n:04d}.md: anchor not found: {missing}")
    prev = f'<a href="{n-1:04d}.html">← {esc(patches[n-1]["subject"])}</a>' if n - 1 in patches else "<span></span>"
    nxt = f'<a href="{n+1:04d}.html">{esc(patches[n+1]["subject"])} →</a>' if n + 1 in patches else "<span></span>"
    b.append(f'<p class="mut">Patch file: <a href="{REPO}/blob/main/patches/{p["file"]}">{p["file"]}</a></p>')
    b.append(f'<nav class="pn">{prev}{nxt}</nav>')
    open(os.path.join(out, "p", f"{n:04d}.html"), "w", encoding="utf-8", newline="\n").write(
        page(p["subject"], "".join(b), "../"))

intro_md = open(os.path.join(here, "notes", "index.md"), encoding="utf-8").read() if os.path.exists(
    os.path.join(here, "notes", "index.md")) else ""
b = ["<h1>Mesa patches for Adreno 8xx compute</h1>", para(intro_md),
     f'<p class="mut">{len(patches)} patches on Mesa main at <code>{BASE[:12]}</code>. '
     f'<a href="{REPO}#build">How to build</a>.</p>']
for a, z, title, what in GROUPS:
    b.append(f'<h2 id="g{a}">{esc(title)}</h2><p class="mut">{esc(what).replace("`", "")}</p><ul class="patches">')
    for n in range(a, z + 1):
        p = patches[n]
        add = sum(f["add"] for f in p["files"]); rem = sum(f["del"] for f in p["files"])
        tag = f'<span class="tag">{esc(SCOPE[n])}</span>' if SCOPE.get(n) else ""
        b.append(f'<li><span class="n">{n:04d}</span><span><a href="p/{n:04d}.html">{esc(p["subject"])}</a>{tag}</span>'
                 f'<span class="st">+{add} −{rem}</span></li>')
    b.append("</ul>")
open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="\n").write(page("Mesa patches for Adreno 8xx compute", "".join(b)))
print(f"{len(patches)} patch pages in {out}")
