#!/usr/bin/env python3
"""Turn the approved post texts into article JSON (tools/artigos/<slug>.json) and carousel slides (assets/artigos/).

Source: <posts>/pN/post.md, section "Página institucional ResonAnza, EN/PT"; slides pN/{en,pt}-slideK.png.
usage: python3 tools/ingest_articles.py /path/to/posts
Nothing is invented: paragraphs are copied as written; only HTML escaping, list and formula markup are added.
"""
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = sys.argv[1]
SLUGS = {
    1: "do-dado-publico-a-decisao-de-campo",
    2: "hidroquimica-historica-brasileira",
    3: "formacao-acu-modelo-espacial",
    4: "engenharia-da-orquestra",
    5: "quando-os-dados-contrariam-hipoteses",
}
DATE = "2026-12-16"


def section(text, lang):
    m = re.search(r"## Página institucional ResonAnza, %s[^\n]*\n(.*?)(?=\n## )" % lang, text, re.S)
    return m.group(1).strip()


def render(block):
    paras = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()]
    paras = [p for p in paras if not p.startswith("#")]  # hashtags are for LinkedIn only
    first = paras[0]
    out, i = [], 1
    for p in paras[1:]:
        lines = p.split("\n")
        if "\n" in p and all(l.startswith("•") for l in lines[1:]):
            head = html.escape(lines[0])
            items = "".join(f"<li>{html.escape(l[1:].strip())}</li>" for l in lines[1:])
            out.append(f"<p>{head}</p><ul>{items}</ul>")
        elif re.match(r"^(error \(%\)|erro \(%\)) =", p):
            out.append(f'<p class="eq">{html.escape(p)}</p>')
        elif re.match(r"^(Sources|Fontes):", p):
            out.append(f'<p class="src">{html.escape(p)}</p>')
        else:
            out.append(f"<p>{html.escape(p).replace(chr(10), '<br>')}</p>")
    return html.escape(first), "".join(out), first


for n, slug in SLUGS.items():
    txt = open(os.path.join(POSTS, f"p{n}", "post.md"), encoding="utf-8").read()
    en, pt = section(txt, "EN"), section(txt, "PT")
    ae, be, fe = render(en)
    ap, bp, fp = render(pt)
    def desc(lead, body):
        first = re.split(r"(?<=[.!?])\s+", body.split("\n\n")[1].strip())[0] if "\n\n" in body else ""
        t = (lead + " " + first).strip()
        return t if len(t) <= 220 else t[:217].rsplit(" ", 1)[0] + "..."
    data = {"abstract_en": ae, "abstract_pt": ap, "body_en": be, "body_pt": bp,
            "description_en": desc(fe, en), "description_pt": desc(fp, pt), "date": DATE}
    os.makedirs(os.path.join(ROOT, "tools", "artigos"), exist_ok=True)
    with open(os.path.join(ROOT, "tools", "artigos", slug + ".json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    d = os.path.join(ROOT, "assets", "artigos", slug)
    os.makedirs(d, exist_ok=True)
    for lang in ("en", "pt"):
        for k in range(1, 7):
            src = os.path.join(POSTS, f"p{n}", f"{lang}-slide{k}.png")
            subprocess.run(["cwebp", "-quiet", "-q", "78", "-resize", "720", "900", src, "-o", os.path.join(d, f"{lang}-{k}.webp")], check=True)
print("ok")
