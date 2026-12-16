#!/usr/bin/env python3
"""Copy the site into a folder that opens straight from disk (file://), with no server.

GitHub Pages serves directory links (servicos/) by itself; file:// does not, so in the copy every
local link that points to a directory is rewritten to <dir>/index.html. The repository is not touched.
usage: python3 tools/make_preview.py /path/to/Preview-folder
"""
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]
SKIP = {".git", ".github", "tools", "__pycache__", ".claude", "CNAME", "404.html"}

if os.path.exists(out):
    shutil.rmtree(out)
os.makedirs(out)
for name in sorted(os.listdir(ROOT)):
    if name in SKIP:
        continue
    src = os.path.join(ROOT, name)
    dst = os.path.join(out, name)
    (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, dst)


def fix(m):
    attr, url = m.group(1), m.group(2)
    if re.match(r"(https?:|mailto:|tel:|data:|#|/)", url):
        return m.group(0)
    path, sep, rest = url.partition("#")
    q = ""
    if "?" in path:
        path, q = path.split("?", 1)
        q = "?" + q
    if path == "" or path.endswith("/"):
        path += "index.html"
        return f'{attr}="{path}{q}{sep}{rest}"'
    return m.group(0)


n = 0
for dp, _, fn in os.walk(out):
    for f in fn:
        if f.endswith(".html"):
            p = os.path.join(dp, f)
            s = open(p, encoding="utf-8").read()
            s2 = re.sub(r'(href)="([^"]*)"', fix, s)
            if s2 != s:
                open(p, "w", encoding="utf-8").write(s2)
                n += 1
print(f"preview written to {out} ({n} pages with rewritten directory links)")
