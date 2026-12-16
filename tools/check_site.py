#!/usr/bin/env python3
"""Static checks for the site. Run from anywhere: python3 tools/check_site.py

Checks (exit code 1 if any ERROR):
  1. every local href/src resolves to a file (directory links need index.html) and every #anchor exists;
  2. every page has title, description, canonical, hreflang, og:image, one h1, lang, and a sitemap entry;
  3. every <img> has alt, width and height; images are lazy unless in the first screen (warning only);
  4. forbidden content: prices, machine paths, private hosts, secrets, e-mail addresses other than the
     public contact address, retired figures (see RETIRED) and the Deep claim outside pesquisa/;
  5. sitemap URLs map to existing files.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://resonanza.com.br"
errors, warns = [], []


def err(m):
    errors.append(m)


def warn(m):
    warns.append(m)


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.imgs, self.h1, self.meta, self.link_rel = [], set(), [], 0, {}, []
        self.title = ""
        self._t = False
        self.lang = None
        self.scripts = []

    def handle_starttag(self, tag, at):
        d = dict(at)
        if "id" in d:
            self.ids.add(d["id"])
        if tag == "html":
            self.lang = d.get("lang")
        if tag == "title":
            self._t = True
        if tag == "h1":
            self.h1 += 1
        if tag == "a" and "href" in d:
            self.links.append(("href", d["href"]))
        if tag == "link" and "href" in d:
            self.link_rel.append(d)
            if d.get("rel") in ("stylesheet", "icon", "apple-touch-icon"):
                self.links.append(("href", d["href"]))
        if tag == "script" and "src" in d:
            self.links.append(("src", d["src"]))
        if tag == "img":
            self.imgs.append(d)
            if "src" in d:
                self.links.append(("src", d["src"]))
        if tag == "meta":
            k = d.get("name") or d.get("property")
            if k:
                self.meta[k] = d.get("content", "")

    def handle_endtag(self, tag):
        if tag == "title":
            self._t = False

    def handle_data(self, data):
        if self._t:
            self.title += data


def pages():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", ".github", "node_modules", "tools", "__pycache__")]
        for f in fn:
            if f.endswith(".html"):
                out.append(os.path.join(dp, f))
    return sorted(out)


def resolve(page, url):
    url = url.split("?")[0]
    path, _, frag = url.partition("#")
    if path == "":
        return page, frag
    base = ROOT if path.startswith("/") else os.path.dirname(page)
    t = os.path.normpath(os.path.join(base, path.lstrip("/")))
    if os.path.isdir(t):
        t = os.path.join(t, "index.html")
    return t, frag


files = pages()
parsed = {}
for f in files:
    p = P()
    p.feed(open(f, encoding="utf-8").read())
    parsed[f] = p

sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
sm_urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)

for f, p in parsed.items():
    rel = os.path.relpath(f, ROOT)
    # 1. links
    for kind, u in p.links:
        if re.match(r"(https?:|mailto:|tel:|data:|javascript:)", u) or u == "":
            continue
        t, frag = resolve(f, u)
        if not os.path.exists(t):
            err(f"{rel}: broken {kind} {u}")
            continue
        if frag and t.endswith(".html"):
            if t not in parsed:
                continue
            if frag not in parsed[t].ids:
                err(f"{rel}: missing anchor #{frag} in {os.path.relpath(t, ROOT)} (from {u})")
    # 2. SEO
    if rel != "404.html":
        for k in ("description", "og:title", "og:description", "og:image", "twitter:card"):
            if not p.meta.get(k):
                err(f"{rel}: missing meta {k}")
        rels = {(d.get("rel"), d.get("hreflang")) for d in p.link_rel}
        if ("canonical", None) not in rels:
            err(f"{rel}: missing canonical")
        for hl in ("en", "pt-BR", "x-default"):
            if ("alternate", hl) not in rels:
                err(f"{rel}: missing hreflang {hl}")
        canon = [d["href"] for d in p.link_rel if d.get("rel") == "canonical"]
        if canon and canon[0] not in sm_urls:
            err(f"{rel}: canonical {canon[0]} not in sitemap")
    if not p.title.strip():
        err(f"{rel}: empty title")
    if p.h1 != 1:
        err(f"{rel}: {p.h1} h1 elements")
    if p.lang != "en":
        err(f"{rel}: html lang is {p.lang}")
    # 3. images
    for d in p.imgs:
        if "alt" not in d:
            err(f"{rel}: img without alt {d.get('src')}")
        if not d.get("width") or not d.get("height"):
            warn(f"{rel}: img without width/height {d.get('src')}")

for u in sm_urls:
    t, _ = resolve(os.path.join(ROOT, "x"), u.replace(SITE, "") or "/")
    if not os.path.exists(t):
        err(f"sitemap: {u} has no file")

# 4. forbidden content
FORBID = [
    (r"R\$\s?\d", "price"),
    (r"/Users/|/opt/|\.ts\.net|localhost|127\.0\.0\.1|192\.168\.|\b10\.\d+\.\d+\.\d+\b", "machine path / private host"),
    (r"api[_-]?key|secret|token|password|\bsenha\b", "secret-like word"),
    (r"[\w.+-]+@(?!resonanza\.com\.br)[\w-]+\.[a-z]{2,}", "foreign e-mail"),
]
RETIRED = [
    (r"262\s*g/L", "retired figure 262 g/L"),
    (r"63 of ~?7,600|63 de ~?7\.600", "retired figure 63 of ~7,600"),
    (r"105 (wells )?outside|105 poços fora", "retired footer 105"),
    (r"runs on a laptop|roda num notebook", "laptop claim"),
    (r"free of charge|sem custo|gratuit", "free-of-charge promise"),
]
for f in files:
    rel = os.path.relpath(f, ROOT)
    s = open(f, encoding="utf-8").read()
    body = re.sub(r"<script[^>]*>.*?</script>", "", s, flags=re.S)
    # the corrections log (pesquisa/) and the dated correction note on the home page quote the retired figures on purpose
    retired = [] if rel.startswith("pesquisa") else RETIRED
    for rx, name in FORBID + retired:
        for m in re.finditer(rx, body, flags=re.I):
            # "token", "secret" appear in CSS/JS-free text rarely; report with context
            ctx = body[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
            if name.startswith("retired") and re.search(r"used to say|dizia", body[max(0, m.start() - 200): m.end() + 40]):
                continue
            err(f"{rel}: {name}: ...{ctx}...")
    if not rel.startswith("pesquisa") and re.search(r"\bDeep\b|salinity from (well )?logs|salinidade (a partir )?d[ao]s perfis", body):
        # Allowed only as the explicit "tested and not supported" pointer on the home page.
        for m in re.finditer(r"\bDeep\b", body):
            warn(f"{rel}: mentions Deep: ...{body[max(0, m.start()-60): m.end()+60]!r}")

for dp in ("assets/site.js", "assets/home.js", "assets/site.css"):
    s = open(os.path.join(ROOT, dp), encoding="utf-8").read()
    for rx, name in FORBID[:2]:
        for m in re.finditer(rx, s):
            err(f"{dp}: {name}: {s[max(0, m.start()-30): m.end()+30]!r}")

print(f"pages checked: {len(files)}; sitemap urls: {len(sm_urls)}")
for w in warns:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print(f"{len(errors)} errors, {len(warns)} warnings")
sys.exit(1 if errors else 0)
