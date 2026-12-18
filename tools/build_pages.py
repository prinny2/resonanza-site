#!/usr/bin/env python3
"""Builds the static sub-pages of the ResonAnza site and refreshes the shared header/footer in index.html.

English is the text in the HTML; Portuguese sits in data-pt attributes (the mechanism assets/site.js already uses).
Run from the repository root:  python3 tools/build_pages.py
The generated HTML is committed, so the site needs no build step on GitHub Pages.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://resonanza.com.br"
REF_PT, REF_EN = "16/12/2026", "16 Dec 2026"
EMAIL = "contato@resonanza.com.br"
WHATSAPP = "https://wa.me/5591992875776"
DATE_ISO = "2026-12-16"


def a(s):  # attribute-safe
    return html.escape(s, quote=True)


def T(en, pt, tag="span", cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-pt="{a(pt)}"{extra}>{en}</{tag}>'


def P(en, pt, cls="", extra=""):
    return T(en, pt, "p", cls, extra)


# ------------------------------------------------------------------ navigation
NAV = [
    ("frentes", "Areas of work", "Frentes", "index.html#frentes"),
    ("servicos", "Services", "Serviços", "servicos/"),
    ("pesquisa", "Research", "Pesquisa", "pesquisa/"),
    ("orquestra", "Orquestra", "Orquestra", "orquestra/"),
    ("casos", "Cases", "Casos", "casos/"),
    ("publicacoes", "Publications", "Publicações", "publicacoes/"),
    ("contato", "Contact", "Contato", "parcerias/"),
]


def href(path, depth):
    """Relative link from a page at `depth` to a site path. 'index.html#x' means the home page."""
    pre = "../" * depth
    if path.startswith("index.html"):
        return (pre + path[len("index.html"):]) if depth else path
    return pre + path


def header(depth, current=None):
    pre = "../" * depth
    home = pre or "./"
    links = "".join(
        f'<a href="{href(p, depth)}"{" aria-current=\"page\"" if k == current else ""} data-pt="{a(pt)}">{en}</a>'
        for k, en, pt, p in NAV
    )
    menu = "".join(
        f'<a href="{href(p, depth)}"{" aria-current=\"page\"" if k == current else ""} data-pt="{a(pt)}">{en}</a>'
        for k, en, pt, p in NAV
    )
    return f'''<header class="top">
 <div class="wrap">
  <a class="brand" href="{home}" aria-label="ResonAnza, home" data-pt-aria="ResonAnza, início"><img src="{pre}favicon.png" srcset="{pre}favicon.png 1x, {pre}logo.png 4x" alt="" width="32" height="32">Reson<span>Anza</span></a>
  <nav class="nav" aria-label="Sections" data-pt-aria="Seções">{links}</nav>
  <div class="tools">
   <button class="btn-i" id="lang" type="button" aria-label="Ver em português" data-pt-aria="View in English"><span class="l-en">EN</span><span aria-hidden="true">·</span><span class="l-pt">PT</span></button>
   <button class="btn-i" id="theme" type="button" aria-label="Switch light or dark theme" data-pt-aria="Alternar tema claro ou escuro">
    <svg class="ic-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
    <svg class="ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
   </button>
   <details class="menu" id="menu"><summary class="btn-i" aria-label="Menu" data-pt-aria="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></summary><nav class="menu-p" aria-label="Sections" data-pt-aria="Seções">{menu}</nav></details>
  </div>
 </div>
</header>'''


def footer(depth):
    pre = "../" * depth
    rows = "".join(
        f'<li><a href="{href(p, depth)}" data-pt="{a(pt)}">{en}</a></li>' for k, en, pt, p in NAV
    )
    return f'''<footer>
 <div class="wrap">
  <div class="foot-g">
   <div>
    <strong>ResonAnza</strong>
    {P("Applied geoscience intelligence for water, energy and well integrity. Brazilian company.", "Inteligência geocientífica aplicada à água, à energia e à integridade de poços. Empresa brasileira.")}
    {P(f"Figures carry a reference date: {REF_EN} (Orquestra records).", f"Os números trazem data de referência: {REF_PT} (registros da Orquestra).")}
   </div>
   <div><h2 data-pt="Navegação">Navigation</h2><ul>{rows}</ul></div>
   <div><h2 data-pt="Contato e dados">Contact and data</h2><ul>
    <li><a href="mailto:{EMAIL}" data-evt="contact_email" data-mail="gen">{EMAIL}</a></li>
    <li><a href="{WHATSAPP}" rel="noopener" data-evt="contact_whatsapp">WhatsApp</a></li>
    <li>{T("Public data: ANP and SIAGAS (Geological Survey of Brazil).", "Dados públicos: ANP e SIAGAS (Serviço Geológico do Brasil).")}</li>
    <li>{T("This site sets no cookies and stores no personal data. Typefaces load from Google Fonts.", "Este site não usa cookies e não guarda dados pessoais. As fontes tipográficas são carregadas do Google Fonts.")}</li>
   </ul></div>
  </div>
  <div class="foot-b"><span>© 2026 ResonAnza · Belém/PA, Brazil · CNPJ 67.046.121/0001-45</span><span>{T("Preliminary research is labelled as such throughout.", "Pesquisa preliminar é identificada como tal em todo o site.")}</span></div>
 </div>
</footer>'''


FIRST_PAINT = """<script>
// Theme and language before first paint (no flash).
(function(){try{var t=localStorage.getItem('rz-theme');if(t)document.documentElement.dataset.theme=t;
var q=/[?&]lang=pt/.test(location.search)?'pt':(/[?&]lang=en/.test(location.search)?'en':'');
var l=DEFAULT;if(l==='pt')document.documentElement.dataset.lang='pt';}catch(e){}})();
</script>"""
FP_SITE = FIRST_PAINT.replace("var l=DEFAULT;", "var l=q||localStorage.getItem('rz-lang')||'';")
# Articles open in English unless ?lang=pt asks for the Portuguese version.
FP_ART = FIRST_PAINT.replace("var l=DEFAULT;", "var l=q||'en';")


def cta_block(depth, heading_en, heading_pt, lead_en="", lead_pt=""):
    items = [
        ("demo", "cta_demo", "Request a demonstration", "Solicitar demonstração", "A guided walk through a worked example, with the maps and the source pages.", "Uma apresentação guiada de um exemplo concluído, com os mapas e as páginas de origem."),
        ("tech", "cta_avaliacao", "Request a technical assessment", "Solicitar avaliação técnica", "A short technical conversation on what the public record can and cannot say about your field.", "Uma conversa técnica curta sobre o que o registro público pode e não pode dizer sobre o seu campo."),
        ("prop", "cta_proposta", "Request a commercial proposal", "Solicitar proposta comercial", "Scope, deliverables and acceptance criteria for a pilot on one field.", "Escopo, entregas e critérios de aceitação para um piloto em um campo."),
        ("sci", "cta_parceria", "Propose a scientific partnership", "Propor parceria científica", "Independent validation, shared data and joint submissions with research institutions.", "Validação independente, dados compartilhados e submissões conjuntas com instituições de pesquisa."),
    ]
    cards = "".join(
        f'<div class="card">{P(de, dp)}<a class="btn {"p" if k == "demo" else "s"}" href="mailto:{EMAIL}" data-mail="{k}" data-evt="{ev}" data-pt="{a(pt)}">{en}</a></div>'
        for k, ev, en, pt, de, dp in items
    )
    lead = P(lead_en, lead_pt, "lead", ' style="margin-top:10px"') if lead_en else ""
    return f'''<section id="contato" aria-labelledby="ct-h" style="padding-top:0"><div class="wrap"><div class="cta-band card">
   {T(heading_en, heading_pt, "h2", "", ' id="ct-h"')}
   {lead}
   <div class="cta4">{cards}</div>
   {P(f"Each button opens an e-mail to {EMAIL} with a neutral template. No form is used and nothing is stored by this site. Prices and proposals are discussed in private.", f"Cada botão abre uma mensagem de e-mail para {EMAIL} com um modelo neutro. Não há formulário e o site não guarda nada. Preços e propostas são tratados em conversa privada.", "fix")}
  </div></div></section>'''


def head(depth, rel, title_en, title_pt, desc_en, desc_pt, schema, articles=False, noindex=False, og_type="website", locale_pt_alt=True):
    pre = "../" * depth
    url = f"{SITE}/{rel}"
    if rel and not rel.endswith("/"):
        url += "/"
    robots = '<meta name="robots" content="noindex,follow">\n' if noindex else ""
    alt_pt = f"{url}?lang=pt"
    og_title = title_en.split(" | ")[0]
    return f'''<!doctype html>
<html lang="en" data-pt-title="{a(title_pt)}" data-pt-desc="{a(desc_pt)}"{' data-articles=""' if articles else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title_en)}</title>
<meta name="description" content="{a(desc_en)}">
{robots}<meta name="theme-color" content="#04140f">
<meta name="color-scheme" content="dark light">
<link rel="icon" type="image/png" href="{pre}favicon.png">
<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="pt-BR" href="{alt_pt}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="ResonAnza">
<meta property="og:title" content="{a(og_title)}">
<meta property="og:description" content="{a(desc_en)}">
<meta property="og:image" content="{SITE}/og.jpg?v=2026-12-16">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="ResonAnza: applied geoscience intelligence for water, energy and well integrity, with the Açu aquifer maps">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(og_title)}">
<meta name="twitter:description" content="{a(desc_en)}">
<meta name="twitter:image" content="{SITE}/og.jpg?v=2026-12-16">
<script type="application/ld+json">
{json.dumps(schema, ensure_ascii=False)}
</script>
{FP_ART if articles else FP_SITE}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/site.css">
</head>'''


def breadcrumbs_schema(trail):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)
        ],
    }


def webpage_schema(rel, name, desc, trail):
    url = f"{SITE}/{rel}"
    if rel and not rel.endswith("/"):
        url += "/"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": url, "url": url, "name": name, "description": desc, "inLanguage": ["en", "pt-BR"],
             "isPartOf": {"@type": "WebSite", "name": "ResonAnza", "url": SITE + "/"},
             "publisher": {"@type": "Organization", "name": "ResonAnza", "url": SITE + "/"}},
            breadcrumbs_schema(trail),
        ],
    }


def page(rel, depth, current, title_en, title_pt, desc_en, desc_pt, body, name_en, trail_extra=None, **kw):
    trail = [("ResonAnza", SITE + "/")] + (trail_extra or []) + [(name_en, f"{SITE}/{rel}" + ("" if (not rel or rel.endswith("/")) else "/"))]
    schema = kw.pop("schema", None) or webpage_schema(rel, name_en, desc_en, trail)
    pre = "../" * depth
    out = head(depth, rel, title_en, title_pt, desc_en, desc_pt, schema, **kw)
    out += f'''
<body>
<a class="skip" href="#main" data-pt="Pular para o conteúdo">Skip to content</a>
{header(depth, current)}
<main id="main">
{body}
</main>
{footer(depth)}
<script src="{pre}assets/site.js" defer></script>
</body>
</html>
'''
    path = os.path.join(ROOT, rel, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(out)
    return path


def crumbs(depth, items):
    """items: list of (en, pt, path or None)"""
    parts = [f'<a href="{"../" * depth or "./"}" data-pt="Início">Home</a>']
    for en, pt, p in items:
        parts.append(f'<a href="{href(p, depth)}" data-pt="{a(pt)}">{en}</a>' if p else T(en, pt))
    return '<nav class="crumbs" aria-label="Breadcrumb" data-pt-aria="Trilha de navegação">' + " <span aria-hidden=\"true\">/</span> ".join(parts) + "</nav>"


def refdate(extra_en="", extra_pt=""):
    return f'<span class="refdate">{T("Reference date", "Data de referência")} <b>{REF_EN}</b></span>'.replace(
        f"<b>{REF_EN}</b>", f'<b data-pt="{REF_PT}">{REF_EN}</b>'
    )


def stage(kind, en, pt):
    return T(en, pt, "span", f"stage {kind}")


# ------------------------------------------------------------------ pages
def build_servicos():
    d = 1
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Services", "Serviços", None)])}
 {T("Services and deliverables", "Serviços e entregas", "span", "eyebrow", ' style="margin-top:18px"')}
 {T("What you can <em>contract</em>, and what each deliverable is.", "O que é possível <em>contratar</em> e o que cada entrega é.", "h1")}
 {P("Every deliverable is built from public records, keeps the source file and page of each value, and states its uncertainty. A pilot covers one field, with scope and acceptance criteria agreed before the work starts.", "Toda entrega parte de registros públicos, guarda o arquivo e a página de origem de cada valor e declara a incerteza. Um piloto cobre um campo, com escopo e critérios de aceitação acordados antes do início do trabalho.", "lead")}
 <p style="margin-top:16px">{refdate()}</p>
</div></section>

<section class="alt" id="entregas" aria-labelledby="e-h"><div class="wrap">
 <div class="sec-h">{T("Deliverables", "Entregas", "span", "eyebrow")}{T("Six deliverables, each with its limits.", "Seis entregas, cada uma com seus limites.", "h2", "", ' id="e-h"')}</div>
 <div class="g3">
  <article class="card feat"><span class="k" data-pt="Triagem">Screening</span>{T("Field screening report", "Relatório de triagem de campo", "h3")}
   {stage("ok", "Operational demonstration", "Demonstração operacional")}
   {P("A list of oil wells with a registered fresh-water well within 1 km, with the source and the distance of every pair, ordered for verification.", "Lista de poços de petróleo com poço de água doce cadastrado a até 1 km, com a fonte e a distância de cada par, ordenada para verificação.")}
   {P("Limit: proximity is a screening criterion, not evidence of contamination. About 10% of the pairs have approximate coordinates.", "Limite: proximidade é critério de triagem, não evidência de contaminação. Cerca de 10% dos pares têm coordenada aproximada.")}</article>
  <article class="card feat"><span class="k" data-pt="Mapa">Map</span>{T("Proximity map", "Mapa de proximidade", "h3")}
   {stage("ok", "Operational demonstration", "Demonstração operacional")}
   {P("A georeferenced map of the field showing abandoned wells and injection or disposal wells next to registered water wells.", "Mapa georreferenciado do campo com poços abandonados e poços de injeção ou descarte ao lado de poços de água cadastrados.")}
   {P("Limit: it shows where to look first, not what is wrong.", "Limite: mostra onde olhar primeiro, não o que está errado.")}</article>
  <article class="card feat"><span class="k" data-pt="Rastreabilidade">Traceability</span>{T("Well sheet", "Ficha por poço", "h3")}
   {stage("ok", "Operational demonstration", "Demonstração operacional")}
   {P("For each well: extracted formation tops, casing, cement, temperatures and water analyses, each with the original file and page.", "Para cada poço: topos de formação, revestimento, cimento, temperaturas e análises de água extraídos, cada um com o arquivo e a página originais.")}
   {P("Limit: a missing record is a documentation gap, not proof that the barrier is absent.", "Limite: registro ausente é lacuna de documentação, não prova de que a barreira não existe.")}</article>
  <article class="card feat"><span class="k" data-pt="Texto técnico">Technical text</span>{T("Preliminary hydrogeological technical note", "Nota técnica hidrogeológica preliminar", "h3")}
   {stage("val", "In validation", "Em validação")}
   {P("Method, data, cross-validation results and limitations for a basin or aquifer, written to be read by a technical reviewer.", "Método, dados, resultados da validação cruzada espacial e limitações para uma bacia ou aquífero, escrito para leitura por revisor técnico.")}
   {P("Limit: not peer reviewed; base and thickness are preliminary.", "Limite: sem revisão por pares; base e espessura são preliminares.")}</article>
  <article class="card feat"><span class="k" data-pt="Hidroquímica">Hydrochemistry</span>{T("Historical hydrochemistry report by field", "Laudo hidroquímico histórico por campo", "h3")}
   {stage("pre", "Extracted, under review", "Extraído, em revisão")}
   {P("Water analyses extracted from well folders, with ionic balance, source page and review status for each one.", "Análises de água extraídas das pastas de poço, com balanço iônico, página de origem e situação de revisão de cada uma.")}
   {P("Limit: formation-water candidates still lack geological review; samples exist only where wells were tested.", "Limite: os candidatos a água de formação ainda não têm revisão geológica; só há amostra onde houve teste de poço.")}</article>
  <article class="card feat"><span class="k" data-pt="Modelo">Model</span>{T("Açu top model with uncertainty", "Modelo do topo do Açu com incerteza", "h3")}
   {stage("val", "Top validated by spatial cross-validation; base preliminary", "Topo validado em validação cruzada espacial; base preliminar")}
   {P("A 1-km grid of the depth to the top of the Açu Formation, with a 90% prediction interval and a map of where one new measurement reduces uncertainty most.", "Grade de 1 km da profundidade do topo da Formação Açu, com intervalo de previsão de 90% e mapa de onde uma medição nova mais reduz a incerteza.")}
   {P("Limit: Potiguar Basin only; lowest confidence in the eastern gap; no public fault layer.", "Limite: somente Bacia Potiguar; menor confiança no vazio leste; sem camada pública de falhas.")}</article>
 </div>
 <div class="legend-st">{stage("ok", "Operational demonstration", "Demonstração operacional")} {stage("val", "In validation", "Em validação")} {stage("pre", "Extracted or preliminary", "Extraído ou preliminar")} {T("Stage labels are described on the research page.", "Os selos de estágio são explicados na página de pesquisa.")}</div>
</div></section>

<section id="piloto" aria-labelledby="p-h"><div class="wrap">
 <div class="sec-h">{T("Pilot", "Piloto", "span", "eyebrow")}{T("One field, a short timeframe, agreed criteria.", "Um campo, prazo curto, critérios acordados.", "h2", "", ' id="p-h"')}
  {P("A pilot tests the method on one field before anything larger is discussed. The scope, the deliverables and the acceptance criteria are written down first.", "O piloto testa o método em um campo antes de qualquer discussão maior. Escopo, entregas e critérios de aceitação são registrados primeiro.", "lead")}</div>
 <ol class="steps">
  <li class="card"><div>{T("Define the field and the question", "Definir o campo e a pergunta", "h3")}{P("Which field or area, which decision it supports, and which deliverables apply.", "Qual campo ou área, qual decisão ele apoia e quais entregas se aplicam.")}</div></li>
  <li class="card"><div>{T("Agree scope and acceptance criteria", "Acordar escopo e critérios de aceitação", "h3")}{P("What counts as a successful result, what is out of scope, and which of your own data, if any, will be used to check the output.", "O que conta como resultado bem-sucedido, o que fica fora do escopo e quais dados do cliente, se houver, serão usados para conferir o resultado.")}</div></li>
  <li class="card"><div>{T("Process and review", "Processar e revisar", "h3")}{P("Extraction from public records, cross-checks, and technical review of what the documents do and do not say.", "Extração dos registros públicos, conferências cruzadas e revisão técnica do que os documentos dizem e não dizem.")}</div></li>
  <li class="card"><div>{T("Deliver and discuss", "Entregar e discutir", "h3")}{P("The agreed deliverables with source and uncertainty, and a technical session to go through them.", "As entregas acordadas, com fonte e incerteza, e uma sessão técnica para percorrê-las.")}</div></li>
  <li class="card"><div>{T("Decide the next step", "Decidir o próximo passo", "h3")}{P("Continue, extend to other fields, or stop, with the evidence in hand.", "Continuar, estender a outros campos ou encerrar, com as evidências em mãos.")}</div></li>
 </ol>
</div></section>

<section class="alt" id="metodologia" aria-labelledby="m-h"><div class="wrap">
 <div class="sec-h">{T("Method", "Metodologia", "span", "eyebrow")}{T("From scanned page to mapped value, in five steps.", "Da página escaneada ao valor no mapa, em cinco passos.", "h2", "", ' id="m-h"')}</div>
 <div class="g4">
  <div class="card feat"><span class="num">1</span>{T("Public sources", "Fontes públicas", "h3")}{P("ANP well folders, logs and registries; SIAGAS water wells; published studies used as references.", "Pastas de poço, perfis e cadastros da ANP; poços de água do SIAGAS; estudos publicados usados como referência.")}</div>
  <div class="card feat"><span class="num">2</span>{T("Read and extract", "Ler e extrair", "h3")}{P("OCR of scanned pages, extraction of tops, casing, cement, temperatures and water analyses, with the source page kept.", "OCR das páginas escaneadas e extração de topos, revestimento, cimento, temperaturas e análises de água, com a página de origem guardada.")}</div>
  <div class="card feat"><span class="num">3</span>{T("Check", "Conferir", "h3")}{P("Ionic balance, unit checks, cross-reading of the original page, and a spatial cross-validation for models.", "Balanço iônico, conferência de unidades, releitura da página original e validação cruzada espacial espacial para os modelos.")}</div>
  <div class="card feat"><span class="num">4</span>{T("Label the origin", "Rotular a origem", "h3")}{P("Each number is marked measured, extracted, calculated or inferred.", "Cada número é marcado como medido, extraído, calculado ou inferido.")}</div>
 </div>
 <p style="margin-top:16px"><a href="../index.html#origin" data-pt="Ver os quatro selos de origem">See the four origin badges</a> · <a href="../pesquisa/" data-pt="Ver a página de pesquisa e limitações">See the research and limitations page</a></p>
</div></section>

<section id="aplicacoes" aria-labelledby="ap-h"><div class="wrap">
 <div class="sec-h">{T("Applications", "Aplicações", "span", "eyebrow")}{T("Where the deliverables are used.", "Onde as entregas são usadas.", "h2", "", ' id="ap-h"')}</div>
 <div class="g4">
  <div class="card feat">{T("Before plugging a well", "Antes de abandonar um poço", "h3")}{P("Which wells to check first, and what the file already documents about casing and cement.", "Quais poços verificar primeiro e o que o arquivo já documenta sobre revestimento e cimento.")}</div>
  <div class="card feat">{T("Before drilling for water", "Antes de furar para água", "h3")}{P("Where the aquifer top lies, how deep, and how sure the model is.", "Onde está o topo do aquífero, a que profundidade e com que segurança o modelo o estima.")}</div>
  <div class="card feat">{T("Licensing and oversight", "Licenciamento e fiscalização", "h3")}{P("A reproducible screening, with the origin of every number, as input to a technical review.", "Uma triagem reprodutível, com a origem de cada número, como insumo para a revisão técnica.")}</div>
  <div class="card feat">{T("Due diligence", "Avaliação de ativos", "h3")}{P("What the public record says about an onshore asset, and what is missing.", "O que o registro público diz sobre um ativo em terra e o que falta.")}</div>
 </div>
</div></section>

<section class="alt" id="diferenciais" aria-labelledby="df-h"><div class="wrap">
 <div class="sec-h">{T("Differentials", "Diferenciais", "span", "eyebrow")}{T("What is different about how we work.", "O que é diferente em como trabalhamos.", "h2", "", ' id="df-h"')}</div>
 <div class="g3">
  <div class="card feat">{T("Traceable to the page", "Rastreável até a página", "h3")}{P("Every extracted value carries its file and page. A reviewer can open the original.", "Todo valor extraído leva o arquivo e a página. O revisor pode abrir o original.")}</div>
  <div class="card feat">{T("Uncertainty is part of the result", "A incerteza faz parte do resultado", "h3")}{P("Models are tested by spatial cross-validation on whole 15-km blocks, and the interval is calibrated.", "Os modelos são testados fora da amostra em blocos inteiros de 15 km, e o intervalo é calibrado.")}</div>
  <div class="card feat">{T("Negative results stay on record", "Resultado negativo fica registrado", "h3")}{P("What did not hold up is published with the same visibility as what did.", "O que não se sustentou é publicado com a mesma visibilidade do que se sustentou.")}</div>
 </div>
 <div class="warn" style="margin-top:20px">{T("<b>What we do not do.</b> We do not issue conclusions of contamination, expert opinions or accredited laboratory results, and we do not replace field measurement. Our deliverables say where to look first and how sure the records allow us to be.", "<b>O que não fazemos.</b> Não emitimos conclusão de contaminação, parecer pericial nem resultado de laboratório acreditado, e não substituímos a medição em campo. Nossas entregas dizem onde olhar primeiro e com que segurança os registros permitem afirmar.")}</div>
</div></section>
{cta_block(d, "Choose how to start.", "Escolha como começar.")}
'''
    page("servicos", d, "servicos",
         "Services and deliverables | ResonAnza",
         "Serviços e entregas | ResonAnza",
         "Screening reports, proximity maps, well sheets, technical notes, historical hydrochemistry and Açu top models with uncertainty, built from public records. Pilots cover one field.",
         "Relatórios de triagem, mapas de proximidade, fichas por poço, notas técnicas, hidroquímica histórica e modelos do topo do Açu com incerteza, a partir de registros públicos. Pilotos cobrem um campo.",
         body, "Services and deliverables", trail_extra=None)


def build_pesquisa():
    d = 1
    tbl = lambda rows: "".join(
        f'<tr><td>{c1}</td><td>{c2}</td><td>{c3}</td><td>{c4}</td></tr>' for c1, c2, c3, c4 in rows
    )
    rows = [
        (T("Screening of mature fields (ANP × SIAGAS)", "Triagem de campos maduros (ANP × SIAGAS)"), stage("ok", "Operational demonstration", "Demonstração operacional"),
         T("1,303 wells within 1 km of a registered fresh-water well", "1.303 poços a até 1 km de poço de água doce cadastrado"),
         T("Ceiling, not a verdict: about 10% approximate coordinates; about 830 with a strict filter", "Teto, não veredito: cerca de 10% de coordenadas aproximadas; cerca de 830 com filtro rigoroso")),
        (T("Açu top model (Potiguar Basin)", "Modelo do topo do Açu (Bacia Potiguar)"), stage("val", "Top validated by spatial cross-validation", "Topo validado em validação cruzada espacial"),
         T("Median error 24 m in a spatial cross-validation", "Erro mediano de 24 m em validação cruzada espacial"),
         T("Not peer reviewed; lowest confidence in the eastern gap", "Sem revisão por pares; menor confiança no vazio leste")),
        (T("Açu base and thickness", "Base e espessura do Açu"), stage("pre", "Preliminary", "Preliminar"),
         T("Thickness median error 29 m (n = 280)", "Erro mediano da espessura 29 m (n = 280)"),
         T("Differs from published studies by −84 ± 58 m and +84 ± 94 m; median thickness 316 m vs ~500 m", "Difere de estudos publicados em −84 ± 58 m e +84 ± 94 m; espessura mediana 316 m contra ~500 m")),
        (T("Historical hydrochemistry", "Hidroquímica histórica"), stage("pre", "Extracted, under review", "Extraído, em revisão"),
         T("7,000 reports, 1,738 wells, 12 basins", "7.000 laudos, 1.738 poços, 12 bacias"),
         T("114 formation-water candidates without geological review", "114 candidatos a água de formação sem revisão geológica")),
        (T("Geothermal gradients", "Gradientes geotérmicos"), stage("pre", "Preliminary", "Preliminar"),
         T("2,910 wells after quality control", "2.910 poços após controle de qualidade"),
         T("Mostly raw or document-extrapolated temperatures; Horner correction in 12 wells", "Maioria de temperaturas cruas ou extrapoladas pelo documento; correção de Horner em 12 poços")),
        (T("Deep salinity from well logs", "Salinidade profunda por perfil de poço"), stage("neg", "Hypothesis tested, not supported", "Hipótese testada, não sustentada"),
         T("Does not beat a depth-only baseline (13 pairs in 11 wells)", "Não supera um baseline só por profundidade (13 pares em 11 poços)"),
         T("Paused; outside any offer", "Pausada; fora de qualquer oferta")),
    ]
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Research", "Pesquisa", None)])}
 {T("Research, validation and limitations", "Pesquisa, validação e limitações", "span", "eyebrow", ' style="margin-top:18px"')}
 {T("What is validated, what is preliminary, and what did not hold.", "O que está validado, o que é preliminar e o que não se sustentou.", "h1")}
 {P("This page is the public record of our evidence. Each line of work carries a stage, the result with its figure, and the limitation that goes with it. Preliminary research is never presented as a validated product.", "Esta página é o registro público da nossa evidência. Cada linha de trabalho traz um estágio, o resultado com o número e a limitação que o acompanha. Pesquisa preliminar nunca é apresentada como produto validado.", "lead")}
 <p style="margin-top:16px">{refdate()}</p>
</div></section>

<section class="alt" id="estagios" aria-labelledby="st-h"><div class="wrap">
 <div class="sec-h">{T("Stages", "Estágios", "span", "eyebrow")}{T("Each line of work, by maturity.", "Cada linha de trabalho, por maturidade.", "h2", "", ' id="st-h"')}</div>
 <div class="card tblw"><table class="tbl"><thead><tr><th scope="col" data-pt="Linha">Line</th><th scope="col" data-pt="Estágio">Stage</th><th scope="col" data-pt="Resultado">Result</th><th scope="col" data-pt="Limitação">Limitation</th></tr></thead><tbody>{tbl(rows)}</tbody></table></div>
</div></section>

<section id="acu" aria-labelledby="ac-h"><div class="wrap">
 <div class="sec-h">{T("Açu Formation", "Formação Açu", "span", "eyebrow")}{T("Cross-validation record, 8 Dec 2026 technical note.", "Registro da validação cruzada espacial, nota técnica de 08/12/2026.", "h2", "", ' id="ac-h"')}</div>
 <div class="g2">
  <div class="card feat"><h3 data-pt="Dados e grade">Data and grid</h3>
   <ul><li data-pt="Topo a partir de 451 poços; 280 com a base lida.">Top from 451 wells; 280 with the base recorded.</li><li data-pt="Grade de 1 km com 22.232 células.">1-km grid of 22,232 cells.</li><li data-pt="Validação cruzada espacial em blocos de 15 km, 5 dobras.">Spatial spatial cross-validation in 15-km blocks, 5 folds.</li></ul></div>
  <div class="card feat"><h3 data-pt="Resultados da validação cruzada espacial">Cross-validation results</h3>
   <ul><li data-pt="Erro mediano do topo: 24 m (krigagem com reforço) contra 27 m (krigagem ordinária).">Median error of the top: 24 m (kriging with reinforcement) vs 27 m (ordinary kriging).</li><li data-pt="Cobertura do intervalo nominal de 90%: 0,97 bruto, 0,89 calibrado.">Coverage of the nominal 90% interval: 0.97 raw, 0.89 calibrated.</li><li data-pt="Espessura (n = 280): erro mediano de 29 m. Preliminar.">Thickness (n = 280): median error 29 m. Preliminary.</li></ul></div>
  <div class="card feat"><h3 data-pt="Comparação com estudos publicados (preliminar)">Comparison with published studies (preliminary)</h3>
   <ul><li data-pt="Base: −84 ± 58 m contra 9 sondagens elétricas (CPRM/UFRN, 2007).">Base: −84 ± 58 m against 9 electrical soundings (CPRM/UFRN, 2007).</li><li data-pt="Base: +84 ± 94 m contra 7 poços do Apodi (ANA, 2010).">Base: +84 ± 94 m against 7 Apodi wells (ANA, 2010).</li><li data-pt="Espessura mediana do modelo: 316 m contra ~500 m (CPRM, 2012).">Median model thickness: 316 m vs ~500 m (CPRM, 2012).</li></ul></div>
  <div class="card feat"><h3 data-pt="Limitações">Limitations</h3>
   <ul><li data-pt="Menor confiança no vazio leste (João Câmara a Touros).">Lowest confidence in the eastern gap (João Câmara to Touros).</li><li data-pt="Não há camada pública de falhas: descontinuidades estruturais não entram no modelo.">There is no public fault layer: structural discontinuities are not in the model.</li><li data-pt="Revestimento ou cimento documentado abaixo do topo: 67 de 447 poços. Ausência de documento não é ausência física de barreira.">Casing or cement documented below the top: 67 of 447 wells. A missing document is not a physically missing barrier.</li></ul></div>
 </div>
</div></section>

<section class="alt" id="hidroquimica" aria-labelledby="hq-h"><div class="wrap">
 <div class="sec-h">{T("Historical hydrochemistry", "Hidroquímica histórica", "span", "eyebrow")}{T("From 7,000 reports to 114 candidates, and what is still open.", "De 7.000 laudos a 114 candidatos, e o que continua em aberto.", "h2", "", ' id="hq-h"')}</div>
 <div class="g4">
  <div class="card feat"><span class="num">7,000</span>{P("reports extracted, from 1,738 wells in 12 basins. Every value keeps its file and page.", "laudos extraídos, de 1.738 poços em 12 bacias. Cada valor guarda o arquivo e a página.")}{stage("pre", "Extracted", "Extraído")}</div>
  <div class="card feat"><span class="num">485</span>{P("close the ionic balance within 5% (without calculated sodium).", "fecham o balanço iônico em até 5% (sem sódio calculado).")}{stage("pre", "Calculated", "Calculado")}</div>
  <div class="card feat"><span class="num">234</span>{P("of those close within 0.1%. Sodium may have been calculated by difference: this is a hypothesis, not a fact.", "desses fecham em 0,1%. O sódio pode ter sido calculado por diferença: é hipótese, não fato.")}{stage("res", "Hypothesis", "Hipótese")}</div>
  <div class="card feat"><span class="num">114</span>{P("formation-water candidates, still without geological review. Six were refuted on the original page and removed.", "candidatos a água de formação, ainda sem revisão geológica. Seis foram desmentidos na página original e removidos.")}{stage("pre", "Under review", "Em revisão")}</div>
 </div>
 <div class="g2" style="margin-top:16px">
  <figure class="card fig2"><div class="on-paper"><img src="../assets/laudo-potiguar-3-fsj-3-rn.webp" width="600" height="640" loading="lazy" decoding="async" alt="Original page: Potiguar, well 3-FSJ-3-RN, Açu Formation, interval 650 to 651 m, test TFR-01, simplified conventional analysis, 456 mg/L total solids." data-pt-alt="Página original: Potiguar, poço 3-FSJ-3-RN, Formação Açu, intervalo de 650 a 651 m, teste TFR-01, análise convencional simplificada, 456 mg/L de sólidos totais."></div>
   {T("Potiguar, well 3-FSJ-3-RN, Açu Formation, 650–651 m, test TFR-01. Simplified conventional analysis, 456 mg/L total solids (mg/L and meq/L), charge balance +0.9%.", "Potiguar, poço 3-FSJ-3-RN, Formação Açu, 650–651 m, teste TFR-01. Análise convencional simplificada, 456 mg/L de sólidos totais (mg/L e meq/L), balanço de cargas +0,9%.", "figcaption")}</figure>
  <figure class="card fig2"><div class="on-paper"><img src="../assets/laudo-reconcavo-7-rcb-11-ba.webp" width="690" height="530" loading="lazy" decoding="async" alt="Original page: Recôncavo, well 7-RCB-11-BA, Catu Formation, interval 907.5 to 913.0 m, test TFR 1A, 240,715 mg/L total dissolved solids, density 1.1608." data-pt-alt="Página original: Recôncavo, poço 7-RCB-11-BA, Formação Catu, intervalo de 907,5 a 913,0 m, teste TFR 1A, 240.715 mg/L de sólidos totais dissolvidos, densidade de 1,1608."></div>
   {T("Recôncavo, well 7-RCB-11-BA, Catu Formation, 907.5–913.0 m, test TFR 1A. 240,715 mg/L total dissolved solids, density 1.1608, charge balance −0.04%.", "Recôncavo, poço 7-RCB-11-BA, Formação Catu, 907,5–913,0 m, teste TFR 1A. 240.715 mg/L de sólidos totais dissolvidos, densidade 1,1608, balanço de cargas −0,04%.", "figcaption")}</figure>
 </div>
</div></section>

<section id="geotermia" aria-labelledby="gt-h"><div class="wrap">
 <div class="sec-h">{T("Geothermal gradients", "Gradientes geotérmicos", "span", "eyebrow")}{T("Preliminary values, by basin.", "Valores preliminares, por bacia.", "h2", "", ' id="gt-h"')}
  {P("4,798 bottom-hole temperatures from 4,236 wells; 2,910 wells after quality control. Most values are raw or extrapolated by the document itself.", "4.798 temperaturas de fundo de 4.236 poços; 2.910 poços após o controle de qualidade. A maioria dos valores é crua ou extrapolada pelo próprio documento.", "lead")}</div>
 <div class="card tblw"><table class="tbl"><thead><tr><th scope="col" data-pt="Bacia ou região">Basin or region</th><th scope="col" data-pt="Gradiente (°C/km)">Gradient (°C/km)</th><th scope="col" data-pt="Estágio">Stage</th></tr></thead><tbody>
 <tr><td>Sergipe</td><td class="m">28.9</td><td>{stage("pre", "Preliminary", "Preliminar")}</td></tr>
 <tr><td>Alagoas</td><td class="m">28.1</td><td>{stage("pre", "Preliminary", "Preliminar")}</td></tr>
 <tr><td>Potiguar</td><td class="m">27.8</td><td>{stage("pre", "Preliminary", "Preliminar")}</td></tr>
 <tr><td>Recôncavo</td><td class="m">25.8</td><td>{stage("pre", "Preliminary", "Preliminar")}</td></tr>
 <tr><td data-pt="Espírito Santo">Espírito Santo</td><td class="m">25.6</td><td>{stage("pre", "Preliminary", "Preliminar")}</td></tr></tbody></table></div>
 {P("A Horner correction was possible in only 12 wells. The result is modest and is shown as such.", "A correção de Horner só foi possível em 12 poços. O resultado é modesto e é mostrado como tal.", "note-s")}
</div></section>

<section class="alt" id="hipoteses" aria-labelledby="hp-h"><div class="wrap">
 <div class="sec-h">{T("Hypothesis tested and not supported", "Hipótese testada e não sustentada", "span", "eyebrow")}{T("Deep salinity from well logs.", "Salinidade profunda por perfil de poço.", "h2", "", ' id="hp-h"')}</div>
 <div class="card feat" style="max-width:820px">
  {stage("neg", "Not supported · paused", "Não sustentada · pausada")}
  {P("We tried to read the salinity of deep water directly from well logs. The estimate does not beat a baseline that uses depth alone (13 pairs in 11 wells). The line is paused and is not part of any deliverable or offer. It is recorded here so that the negative result is as visible as the positive ones.", "Tentamos ler a salinidade da água profunda diretamente dos perfis de poço. A estimativa não supera um baseline que usa apenas a profundidade (13 pares em 11 poços). A linha está pausada e não faz parte de nenhuma entrega ou oferta. Ela fica registrada aqui para que o resultado negativo seja tão visível quanto os positivos.")}
 </div>
</div></section>

<section id="correcoes" aria-labelledby="cr-h"><div class="wrap">
 <div class="sec-h">{T("Corrections log", "Registro de correções", "span", "eyebrow")}{T("What we corrected, and when.", "O que corrigimos, e quando.", "h2", "", ' id="cr-h"')}</div>
 <div class="card tblw"><table class="tbl"><thead><tr><th scope="col" data-pt="Data">Date</th><th scope="col" data-pt="Antes">Before</th><th scope="col" data-pt="Depois">After</th></tr></thead><tbody>
  <tr><td class="m">15/12/2026</td><td data-pt="“63 de ~7.600, com revestimento e cimento”">“63 of ~7,600, with casing and cement”</td><td data-pt="67 de 447 poços com revestimento documentado abaixo do topo do Açu. A regra antiga tratava a base não lida como se fosse o topo, e o total incluía poços ainda não comparados.">67 of 447 wells with casing documented below the Açu top. The old rule treated an unread base as the top, and the total included wells not yet compared.</td></tr>
  <tr><td class="m">15–16/12/2026</td><td data-pt="Laudos de água na lista de candidatos">Water reports in the candidate list</td><td data-pt="Seis laudos desmentidos na página original foram removidos; restam 114 candidatos, sem revisão geológica.">Six reports refuted on the original page were removed; 114 candidates remain, without geological review.</td></tr>
  <tr><td class="m">16/12/2026</td><td data-pt="Exemplo de água de formação “262 g/L a 810 m”">Formation-water example “262 g/L at 810 m”</td><td data-pt="Substituído por dois laudos conferidos na página original: 3-FSJ-3-RN (456 mg/L) e 7-RCB-11-BA (240.715 mg/L).">Replaced by two reports checked on the original page: 3-FSJ-3-RN (456 mg/L) and 7-RCB-11-BA (240,715 mg/L).</td></tr>
  <tr><td class="m">16/12/2026</td><td data-pt="“105 poços fora do recorte do mapa”">“105 wells outside the map window”</td><td data-pt="118 poços fora do recorte do mapa.">118 wells outside the map window.</td></tr>
 </tbody></table></div>
</div></section>

<section class="alt" id="limites" aria-labelledby="lm-h"><div class="wrap">
 <div class="sec-h">{T("General limitations", "Limitações gerais", "span", "eyebrow")}{T("What any reader should keep in mind.", "O que todo leitor deve ter em mente.", "h2", "", ' id="lm-h"')}</div>
 <div class="g3">
  <div class="card feat">{T("Old documents", "Documentos antigos", "h3")}{P("Scanned pages read by OCR carry reading errors. Values are checked against the original page where we review them.", "Páginas escaneadas lidas por OCR carregam erros de leitura. Os valores são conferidos na página original onde há revisão.")}</div>
  <div class="card feat">{T("Documentation is not the physical well", "Documento não é o poço físico", "h3")}{P("A missing record does not mean a missing barrier, and a documented barrier does not prove it works.", "Registro ausente não significa barreira ausente, e barreira documentada não prova que funcione.")}</div>
  <div class="card feat">{T("Proximity is not contamination", "Proximidade não é contaminação", "h3")}{P("Distance orders the checking. Casing, cement and measurement decide.", "A distância ordena a verificação. Revestimento, cimento e medição decidem.")}</div>
  <div class="card feat">{T("Samples exist where wells were tested", "Há amostra onde houve teste", "h3")}{P("Hydrochemistry is not a basin average.", "A hidroquímica não é uma média da bacia.")}</div>
  <div class="card feat">{T("Not peer reviewed", "Sem revisão por pares", "h3")}{P("Results are published as technical notes. Independent validation is welcome.", "Os resultados são publicados como notas técnicas. Validação independente é bem-vinda.")}</div>
  <div class="card feat">{T("Four origin labels", "Quatro selos de origem", "h3")}{P("Measured, extracted, calculated, inferred. We do not mix them in one number.", "Medido, extraído, calculado, inferido. Não os misturamos em um mesmo número.")}</div>
 </div>
</div></section>
{cta_block(d, "Review the evidence with us.", "Revise a evidência conosco.", "Independent validation, questions about method, or a technical assessment of your field.", "Validação independente, perguntas sobre o método ou uma avaliação técnica do seu campo.")}
'''
    page("pesquisa", d, "pesquisa",
         "Research, validation and limitations | ResonAnza",
         "Pesquisa, validação e limitações | ResonAnza",
         "Public record of ResonAnza's evidence: what is validated, what is preliminary and what was tested and not supported, with figures, sources and a corrections log.",
         "Registro público da evidência da ResonAnza: o que está validado, o que é preliminar e o que foi testado e não se sustentou, com números, fontes e registro de correções.",
         body, "Research, validation and limitations")


def build_orquestra():
    d = 1
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Orquestra", "Orquestra", None)])}
 {T("Orquestra · own infrastructure", "Orquestra · infraestrutura própria", "span", "eyebrow", ' style="margin-top:18px"')}
 {T("The system that turns public records into traceable values.", "O sistema que transforma registros públicos em valores rastreáveis.", "h1")}
 {P("Orquestra is the infrastructure with which ResonAnza collects, reads, checks and models public geoscience records. This page describes what it does and what it holds. It does not describe how it is accessed.", "A Orquestra é a infraestrutura com que a ResonAnza coleta, lê, confere e modela registros públicos de geociência. Esta página descreve o que ela faz e o que contém. Não descreve como é acessada.", "lead")}
 <p style="margin-top:16px">{refdate()}</p>
</div></section>

<section class="alt" id="base" aria-labelledby="bs-h"><div class="wrap">
 <div class="sec-h">{T("What it holds", "O que ela contém", "span", "eyebrow")}{T("The public base, as of 16 Dec 2026.", "A base pública, em 16/12/2026.", "h2", "", ' id="bs-h"')}</div>
 <div class="g4">
  <div class="card feat"><span class="num">52,752</span>{P("ANP well folders processed by OCR.", "pastas de poço da ANP processadas por OCR.")}{T("Read from document", "Lido do documento", "span", "tag l")}</div>
  <div class="card feat"><span class="num">~20,500</span>{P("log files (well logs).", "arquivos de perfis de poço.")}{T("Read from document", "Lido do documento", "span", "tag l")}</div>
  <div class="card feat"><span class="num">31,363</span>{P("ANP wells in the registry.", "poços da ANP no cadastro.")}{T("Measured", "Medido", "span", "tag m")}</div>
  <div class="card feat"><span class="num">157,282</span>{P("SIAGAS water wells: 138,990 with conductivity, 97,681 fresh.", "poços de água do SIAGAS: 138.990 com condutividade, 97.681 doces.")}{T("Measured", "Medido", "span", "tag m")}</div>
 </div>
 {P("Also held: 4,798 bottom-hole temperatures from 4,236 wells (2,910 after quality control) and 7,000 water analyses from 1,738 wells. Sources are public: ANP and SIAGAS (Geological Survey of Brazil), plus published studies used as references.", "Também constam 4.798 temperaturas de fundo de 4.236 poços (2.910 após o controle de qualidade) e 7.000 análises de água de 1.738 poços. As fontes são públicas: ANP e SIAGAS (Serviço Geológico do Brasil), mais estudos publicados usados como referência.", "note-s")}
</div></section>

<section id="etapas" aria-labelledby="et-h"><div class="wrap">
 <div class="sec-h">{T("What it does", "O que ela faz", "span", "eyebrow")}{T("Six stages, each one repeatable.", "Seis etapas, cada uma repetível.", "h2", "", ' id="et-h"')}</div>
 <ol class="steps">
  <li class="card"><div>{T("Collect", "Coletar", "h3")}{P("Public registries and well folders are gathered and kept with their origin.", "Cadastros públicos e pastas de poço são reunidos e guardados com a origem.")}</div></li>
  <li class="card"><div>{T("Read", "Ler", "h3")}{P("Scanned pages are converted to text by OCR, keeping the source file and page.", "Páginas escaneadas são convertidas em texto por OCR, mantendo o arquivo e a página de origem.")}</div></li>
  <li class="card"><div>{T("Extract", "Extrair", "h3")}{P("Formation tops, casing, cement, temperatures and water analyses become structured values.", "Topos de formação, revestimento, cimento, temperaturas e análises de água viram valores estruturados.")}</div></li>
  <li class="card"><div>{T("Check", "Conferir", "h3")}{P("Unit checks, ionic balance and rereading of the original page, with human review of what the automatic checks cannot settle.", "Conferência de unidades, balanço iônico e releitura da página original, com revisão humana do que as checagens automáticas não resolvem.")}</div></li>
  <li class="card"><div>{T("Model and test out of sample", "Modelar e testar fora da amostra", "h3")}{P("Spatial models are tested on whole blocks hidden from the fit, and uncertainty is calibrated.", "Modelos espaciais são testados em blocos inteiros escondidos do ajuste, e a incerteza é calibrada.")}</div></li>
  <li class="card"><div>{T("Report", "Reportar", "h3")}{P("Maps, sheets and notes carry the origin label of every number, and the decision log records what was tested and what did not hold.", "Mapas, fichas e notas levam o selo de origem de cada número, e o registro de decisões anota o que foi testado e o que não se sustentou.")}</div></li>
 </ol>
</div></section>

<section class="alt" id="principios" aria-labelledby="pr-h"><div class="wrap">
 <div class="sec-h">{T("Principles", "Princípios", "span", "eyebrow")}{T("How it is built to be trusted.", "Como ela é construída para merecer confiança.", "h2", "", ' id="pr-h"')}</div>
 <div class="g3">
  <div class="card feat">{T("Public inputs", "Entradas públicas", "h3")}{P("The base is made of public records. Client data, when a client provides it, is used only for the agreed check.", "A base é feita de registros públicos. Dados do cliente, quando fornecidos, são usados apenas para a conferência acordada.")}</div>
  <div class="card feat">{T("Every value has an origin", "Todo valor tem origem", "h3")}{P("File, page and method are stored with the value, and four labels say whether it was measured, extracted, calculated or inferred.", "Arquivo, página e método ficam guardados com o valor, e quatro selos dizem se foi medido, extraído, calculado ou inferido.")}</div>
  <div class="card feat">{T("Negative results are recorded", "Resultados negativos são registrados", "h3")}{P("Decisions, corrections and paused lines are logged. See the research page.", "Decisões, correções e linhas pausadas são registradas. Veja a página de pesquisa.")}</div>
 </div>
 <p style="margin-top:16px"><a href="../pesquisa/" data-pt="Ver pesquisa, validação e limitações">See research, validation and limitations</a> · <a href="../artigos/engenharia-da-orquestra/" data-pt="Artigo: engenharia da Orquestra (em revisão)">Article: Orquestra engineering (under review)</a></p>
 <div class="warn" style="margin-top:20px">{T("<b>Scope of this description.</b> This page is a public description. It does not list hosts, addresses, credentials or internal tools, and Orquestra is not offered as an open access platform. What clients receive are the deliverables described on the services page.", "<b>Alcance desta descrição.</b> Esta página é uma descrição pública. Não lista servidores, endereços, credenciais nem ferramentas internas, e a Orquestra não é oferecida como plataforma de acesso aberto. O que os clientes recebem são as entregas descritas na página de serviços.")}</div>
</div></section>
{cta_block(d, "See it working on an example.", "Veja funcionando em um exemplo.")}
'''
    page("orquestra", d, "orquestra",
         "Orquestra: public description | ResonAnza",
         "Orquestra: descrição pública | ResonAnza",
         "Orquestra is the infrastructure ResonAnza uses to collect, read, check and model public well records, with the source file and page kept for every value.",
         "A Orquestra é a infraestrutura que a ResonAnza usa para coletar, ler, conferir e modelar registros públicos de poços, com o arquivo e a página de origem guardados para cada valor.",
         body, "Orquestra")


def build_casos():
    d = 1
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Cases", "Casos", None)])}
 {T("Demonstration cases", "Casos demonstrativos", "span", "eyebrow", ' style="margin-top:18px"')}
 {T("Worked examples built only from public data.", "Exemplos concluídos feitos apenas com dados públicos.", "h1")}
 {P("These cases are demonstrations that ResonAnza produced from public records, to show the deliverables. They are not work for a client and name no client.", "Estes casos são demonstrações que a ResonAnza produziu a partir de registros públicos, para mostrar as entregas. Não são trabalhos para cliente e não citam nenhum cliente.", "lead")}
 <p style="margin-top:16px">{refdate()}</p>
</div></section>

<section class="alt" id="triagem" aria-labelledby="c1-h"><div class="wrap">
 <div class="gap">
  <figure class="fig card mapa" style="margin:0"><img src="../assets/proximity-map.webp" width="976" height="900" loading="lazy" decoding="async" alt="Map of eastern Brazil with oil wells that have a registered fresh-water well within 1 km: abandoned wells in gold, injection or disposal wells in blue. Counts by state: Sergipe 657, Espírito Santo 199, Bahia 154, Rio Grande do Norte 99, Alagoas 76." data-pt-alt="Mapa do leste do Brasil com poços de petróleo que têm poço de água doce cadastrado a até 1 km: abandonados em dourado, de injeção ou descarte em azul. Contagem por estado: Sergipe 657, Espírito Santo 199, Bahia 154, Rio Grande do Norte 99, Alagoas 76."></figure>
  <div>
   {stage("ok", "Operational demonstration", "Demonstração operacional")}
   {T("Case 1 · Screening of mature onshore fields", "Caso 1 · Triagem de campos maduros em terra", "h2", "", ' id="c1-h" style="margin:12px 0"')}
   {P("<b>Question.</b> Which abandoned or injection wells lie within 1 km of a registered fresh-water well, and in what order should they be checked?", "<b>Pergunta.</b> Quais poços abandonados ou de injeção ficam a até 1 km de um poço de água doce cadastrado, e em que ordem conferi-los?")}
   {P("<b>Data and method.</b> ANP well registry crossed with SIAGAS. Fresh means up to 500 mg/L, estimated from conductivity. Pairs within 1 km. The “ceded” category (223 wells) is excluded because its meaning is undetermined.", "<b>Dados e método.</b> Cadastro de poços da ANP cruzado com o SIAGAS. Doce significa até 500 mg/L, estimado pela condutividade. Pares a até 1 km. A categoria “cedido” (223 poços) foi excluída por ter significado indeterminado.", "", ' style="margin-top:10px"')}
   {P("<b>Result.</b> 1,303 wells = 1,010 abandoned + 293 injection or disposal; 657 in Sergipe. Recôncavo: 143 (135 + 8). Potiguar: 101 abandoned. By state: SE 657, ES 199, BA 154, RN 99, AL 76, AM 60, MA 26, others 32. Also screened for water risk: 363 wells, 24 at level 1 (23 in Sergipe).", "<b>Resultado.</b> 1.303 poços = 1.010 abandonados + 293 de injeção ou descarte; 657 em Sergipe. Recôncavo: 143 (135 + 8). Potiguar: 101 abandonados. Por UF: SE 657, ES 199, BA 154, RN 99, AL 76, AM 60, MA 26, outros 32. Na triagem de risco hídrico: 363 poços triados, 24 de nível 1 (23 em SE).", "", ' style="margin-top:10px"')}
   <div class="callout">{T("<b>Limitation.</b> This is a screening ceiling: about 10% of the pairs have approximate coordinates, and a strict filter leaves about 830 wells. Proximity is not evidence of contamination. Level 1 is a screening result, not proven risk.", "<b>Limitação.</b> É um teto de triagem: cerca de 10% dos pares têm coordenada aproximada, e um filtro rigoroso deixa cerca de 830 poços. Proximidade não é evidência de contaminação. O nível 1 é resultado de triagem, não risco comprovado.")}</div>
   <p style="margin-top:12px">{T("Equivalent deliverables:", "Entregas equivalentes:", "strong")} <a href="../servicos/#entregas" data-pt="relatório de triagem, mapa de proximidade e ficha por poço">screening report, proximity map and well sheet</a>.</p>
  </div>
 </div>
</div></section>

<section id="acu" aria-labelledby="c2-h"><div class="wrap">
 {stage("val", "Top validated by spatial cross-validation; base preliminary", "Topo validado em validação cruzada espacial; base preliminar")}
 {T("Case 2 · Açu Formation, onshore Potiguar Basin", "Caso 2 · Formação Açu, Bacia Potiguar em terra", "h2", "", ' id="c2-h" style="margin:12px 0 20px"')}
 <figure class="fig card" style="margin:0 0 20px"><picture><source media="(max-width: 640px)" srcset="../assets/acu-infographic-mobile.webp" width="1080" height="1350"><img src="../assets/acu-infographic-1400.webp" srcset="../assets/acu-infographic-1400.webp 1400w, ../assets/acu-infographic.webp 3000w" sizes="(min-width: 1280px) 1160px, 100vw" width="3000" height="850" loading="lazy" decoding="async" alt="Three maps of the Açu aquifer in the Potiguar Basin: depth to the top, thickness (preliminary) and the 90% prediction interval of the top." data-pt-alt="Três mapas do aquífero Açu na Bacia Potiguar: profundidade do topo, espessura (preliminar) e intervalo de previsão de 90% do topo."></picture></figure>
 <div class="g2">
  <div class="card feat">{T("Question and data", "Pergunta e dados", "h3")}{P("Where is the top of the Açu, how deep, and how sure can we be? Tops read from 451 oil-well folders (280 with base), interpolated on a 1-km grid of 22,232 cells.", "Onde está o topo do Açu, a que profundidade e com que segurança? Topos lidos em 451 pastas de poços de petróleo (280 com base), interpolados numa grade de 1 km com 22.232 células.")}</div>
  <div class="card feat">{T("Result", "Resultado", "h3")}{P("Median error of the top 24 m in a spatial cross-validation (15-km blocks, 5 folds), against 27 m for ordinary kriging. Coverage of the 90% interval: 0.97 raw, 0.89 calibrated.", "Erro mediano do topo de 24 m em validação cruzada espacial (blocos de 15 km, 5 dobras), contra 27 m da krigagem ordinária. Cobertura do intervalo de 90%: 0,97 bruto, 0,89 calibrado.")}</div>
  <div class="card feat">{T("Limitation", "Limitação", "h3")}{P("Base and thickness are preliminary (thickness median error 29 m; differences from published studies of −84 ± 58 m and +84 ± 94 m). Lowest confidence in the eastern gap; no public fault layer.", "Base e espessura são preliminares (erro mediano da espessura de 29 m; diferenças de −84 ± 58 m e +84 ± 94 m em relação a estudos publicados). Menor confiança no vazio leste; sem camada pública de falhas.")}</div>
  <div class="card feat">{T("Documentation gap", "Lacuna de documentação", "h3")}{P("In 447 wells the file records where the Açu starts; in 67 it also documents casing or cement below that point. A missing record is not a missing barrier.", "Em 447 poços o arquivo registra onde começa o Açu; em 67 ele também documenta revestimento ou cimento abaixo desse ponto. Registro ausente não é barreira ausente.")}</div>
 </div>
 <p style="margin-top:14px">{T("Equivalent deliverable:", "Entrega equivalente:", "strong")} <a href="../servicos/#entregas" data-pt="modelo do topo do Açu com incerteza">Açu top model with uncertainty</a>.</p>
</div></section>

<section class="alt" id="hidroquimica" aria-labelledby="c3-h"><div class="wrap">
 {stage("pre", "Extracted, under review", "Extraído, em revisão")}
 {T("Case 3 · Two water reports, read back to the original page", "Caso 3 · Dois laudos de água, relidos na página original", "h2", "", ' id="c3-h" style="margin:12px 0 20px"')}
 <div class="g2">
  <figure class="card fig2"><div class="on-paper"><img src="../assets/laudo-potiguar-3-fsj-3-rn.webp" width="600" height="640" loading="lazy" decoding="async" alt="Original page of the water analysis of well 3-FSJ-3-RN, Potiguar Basin." data-pt-alt="Página original da análise de água do poço 3-FSJ-3-RN, Bacia Potiguar."></div>{T("Potiguar · 3-FSJ-3-RN · Açu Formation · 650–651 m · TFR-01. Simplified conventional analysis; 456 mg/L total solids; balance +0.9%.", "Potiguar · 3-FSJ-3-RN · Formação Açu · 650–651 m · TFR-01. Análise convencional simplificada; 456 mg/L de sólidos totais; balanço +0,9%.", "figcaption")}</figure>
  <figure class="card fig2"><div class="on-paper"><img src="../assets/laudo-reconcavo-7-rcb-11-ba.webp" width="690" height="530" loading="lazy" decoding="async" alt="Original page of the water analysis of well 7-RCB-11-BA, Recôncavo Basin." data-pt-alt="Página original da análise de água do poço 7-RCB-11-BA, Bacia do Recôncavo."></div>{T("Recôncavo · 7-RCB-11-BA · Catu Formation · 907.5–913.0 m · TFR 1A. 240,715 mg/L total dissolved solids; density 1.1608; balance −0.04%.", "Recôncavo · 7-RCB-11-BA · Formação Catu · 907,5–913,0 m · TFR 1A. 240.715 mg/L de sólidos totais dissolvidos; densidade 1,1608; balanço −0,04%.", "figcaption")}</figure>
 </div>
 {P("<b>Scale of the work.</b> 7,000 reports from 1,738 wells in 12 basins; 485 close the ionic balance within 5%; 234 of those within 0.1% (sodium possibly calculated by difference: a hypothesis); 114 formation-water candidates still without geological review. Six were refuted on the original page and removed.", "<b>Escala do trabalho.</b> 7.000 laudos de 1.738 poços em 12 bacias; 485 fecham o balanço iônico em até 5%; 234 desses em 0,1% (sódio possivelmente calculado por diferença: hipótese); 114 candidatos a água de formação ainda sem revisão geológica. Seis foram desmentidos na página original e removidos.", "note-s")}
 <p style="margin-top:14px">{T("Equivalent deliverable:", "Entrega equivalente:", "strong")} <a href="../servicos/#entregas" data-pt="laudo hidroquímico histórico por campo">historical hydrochemistry report by field</a>.</p>
</div></section>

<section id="geotermia" aria-labelledby="c4-h"><div class="wrap">
 <div class="heat">
  <figure class="fig card"><div class="paper"><img src="../assets/geothermal-1200.webp" srcset="../assets/geothermal-1200.webp 1200w, ../assets/geothermal.webp 1909w" sizes="(min-width: 1000px) 740px, 100vw" width="1909" height="1103" loading="lazy" decoding="async" alt="Map of onshore Brazil with 2,910 wells coloured by geothermal gradient and a table of gradients by basin." data-pt-alt="Mapa do Brasil em terra com 2.910 poços coloridos pelo gradiente geotérmico e uma tabela de gradientes por bacia. Rótulos em inglês."></div></figure>
  <div>
   {stage("pre", "Preliminary", "Preliminar")}
   {T("Case 4 · Geothermal gradients by basin", "Caso 4 · Gradientes geotérmicos por bacia", "h2", "", ' id="c4-h" style="margin:12px 0"')}
   {P("From 4,798 bottom-hole temperatures in 4,236 wells; 2,910 wells after quality control. Preliminary gradients: Sergipe 28.9, Alagoas 28.1, Potiguar 27.8, Recôncavo 25.8, Espírito Santo 25.6 °C/km.", "A partir de 4.798 temperaturas de fundo em 4.236 poços; 2.910 poços após o controle de qualidade. Gradientes preliminares: Sergipe 28,9, Alagoas 28,1, Potiguar 27,8, Recôncavo 25,8, Espírito Santo 25,6 °C/km.")}
   <div class="callout">{T("<b>Limitation.</b> Most values are raw or document-extrapolated; a Horner correction was possible in 12 wells only.", "<b>Limitação.</b> A maioria dos valores é crua ou extrapolada pelo documento; a correção de Horner só foi possível em 12 poços.")}</div>
  </div>
 </div>
</div></section>
{cta_block(d, "Want a case on your own field?", "Quer um caso no seu campo?")}
'''
    page("casos", d, "casos",
         "Demonstration cases | ResonAnza",
         "Casos demonstrativos | ResonAnza",
         "Worked examples made only from public data: screening of mature onshore fields, the Açu top model, historical water analyses and geothermal gradients.",
         "Exemplos concluídos feitos apenas com dados públicos: triagem de campos maduros em terra, modelo do topo do Açu, análises históricas de água e gradientes geotérmicos.",
         body, "Demonstration cases")


def build_parcerias():
    d = 1
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Partnerships and contact", "Parcerias e contato", None)])}
 {T("Partnerships and commercial contact", "Parcerias e contato comercial", "span", "eyebrow", ' style="margin-top:18px"')}
 {T("Four ways to talk to us.", "Quatro formas de falar conosco.", "h1")}
 {P("Choose the one that matches your question. Each opens an e-mail with a short template that asks for no personal data. We reply to each request by e-mail.", "Escolha a que corresponde à sua pergunta. Cada uma abre uma mensagem de e-mail com um modelo curto que não pede dado pessoal. Respondemos cada solicitação por e-mail.", "lead")}
</div></section>
{cta_block(d, "Start a conversation.", "Comece uma conversa.")}

<section class="alt" id="o-que-incluir" aria-labelledby="oi-h"><div class="wrap">
 <div class="sec-h">{T("What to include", "O que incluir", "span", "eyebrow")}{T("A good first message.", "Uma boa primeira mensagem.", "h2", "", ' id="oi-h"')}</div>
 <div class="g3">
  <div class="card feat">{T("Commercial and technical", "Comercial e técnico", "h3")}<ul><li data-pt="Organização e papel de quem pergunta.">Organisation and role of the person asking.</li><li data-pt="Campo, bacia ou área de interesse.">Field, basin or area of interest.</li><li data-pt="Decisão que a informação apoiaria.">Decision the information would support.</li><li data-pt="Entrega de interesse, se já souber.">Deliverable of interest, if known.</li></ul></div>
  <div class="card feat">{T("Scientific", "Científico", "h3")}<ul><li data-pt="Instituição ou grupo e linha de pesquisa.">Institution or group and research line.</li><li data-pt="Forma de colaboração: validação independente, base conjunta, submissão conjunta.">Form of collaboration: independent validation, shared dataset, joint submission.</li><li data-pt="Dados que cada parte traria.">Data each party would bring.</li></ul></div>
  <div class="card feat">{T("What we will not publish", "O que não publicaremos", "h3")}<ul><li data-pt="Preços e propostas, que são tratados em conversa privada.">Prices and proposals, which are handled in private.</li><li data-pt="Nomes de clientes ou de interessados.">Names of clients or prospects.</li><li data-pt="Dados que o interlocutor nos confie.">Data that a counterpart entrusts to us.</li></ul></div>
 </div>
</div></section>

<section id="parcerias" aria-labelledby="pa-h"><div class="wrap">
 <div class="sec-h">{T("Partnerships", "Parcerias", "span", "eyebrow")}{T("Where partners help most.", "Onde os parceiros ajudam mais.", "h2", "", ' id="pa-h"')}</div>
 <div class="g3">
  <div class="card feat">{T("Research institutions", "Instituições de pesquisa", "h3")}{P("Independent validation of the Açu model and of the hydrochemistry extraction, theses and dissertations on open questions, joint submissions to calls that require a research institution.", "Validação independente do modelo do Açu e da extração hidroquímica, teses e dissertações sobre perguntas em aberto, submissões conjuntas a editais que exigem uma instituição de pesquisa.")}</div>
  <div class="card feat">{T("Data custodians", "Custodiantes de dados", "h3")}{P("Cross-checking of public registries, such as the quality of well coordinates, with the results returned to the custodian.", "Conferência cruzada de cadastros públicos, como a qualidade das coordenadas de poços, com o retorno dos resultados ao custodiante.")}</div>
  <div class="card feat">{T("Operators and water managers", "Operadoras e gestores de água", "h3")}{P("Pilots on one field, using your own data only to check the output when you choose to provide it.", "Pilotos em um campo, usando dados do cliente apenas para conferir o resultado quando você optar por fornecê-los.")}</div>
 </div>
</div></section>

<section class="alt" id="canais" aria-labelledby="ca-h"><div class="wrap">
 <div class="sec-h">{T("Channels", "Canais", "span", "eyebrow")}{T("E-mail or WhatsApp.", "E-mail ou WhatsApp.", "h2", "", ' id="ca-h"')}</div>
 <div class="g2">
  <div class="card feat">{T("E-mail", "E-mail", "h3")}<p><a class="btn p" href="mailto:{EMAIL}" data-mail="gen" data-evt="contact_email">{EMAIL}</a></p></div>
  <div class="card feat">{T("WhatsApp", "WhatsApp", "h3")}<p><a class="btn s" href="{WHATSAPP}" rel="noopener" data-evt="contact_whatsapp">WhatsApp</a></p>{P("WhatsApp is available for first contact. Technical material is sent by e-mail.", "O WhatsApp está disponível para o primeiro contato. O material técnico segue por e-mail.")}</div>
 </div>
 {P("Belém/PA, Brazil · CNPJ 67.046.121/0001-45.", "Belém/PA · CNPJ 67.046.121/0001-45.", "note-s")}
</div></section>
'''
    page("parcerias", d, "contato",
         "Partnerships and commercial contact | ResonAnza",
         "Parcerias e contato comercial | ResonAnza",
         "Request a demonstration, a technical assessment, a commercial proposal or a scientific partnership with ResonAnza.",
         "Solicite uma demonstração, uma avaliação técnica, uma proposta comercial ou uma parceria científica com a ResonAnza.",
         body, "Partnerships and commercial contact")


# ------------------------------------------------------------------ publications
ARTICLES = [
    {
        "slug": "do-dado-publico-a-decisao-de-campo",
        "title_en": "From public data to field decision",
        "title_pt": "Do dado público à decisão de campo",
        "topic_en": "Screening of mature fields",
        "topic_pt": "Triagem de campos maduros",
    },
    {
        "slug": "hidroquimica-historica-brasileira",
        "title_en": "Brazilian historical hydrochemistry",
        "title_pt": "Hidroquímica histórica brasileira",
        "topic_en": "Hydrochemistry",
        "topic_pt": "Hidroquímica",
    },
    {
        "slug": "formacao-acu-modelo-espacial",
        "title_en": "The Açu Formation: a spatial model",
        "title_pt": "Formação Açu: um modelo espacial",
        "topic_en": "Hydrogeology",
        "topic_pt": "Hidrogeologia",
    },
    {
        "slug": "engenharia-da-orquestra",
        "title_en": "Orquestra engineering",
        "title_pt": "Engenharia da Orquestra",
        "topic_en": "Infrastructure",
        "topic_pt": "Infraestrutura",
    },
    {
        "slug": "quando-os-dados-contrariam-hipoteses",
        "title_en": "When the data contradict hypotheses",
        "title_pt": "Quando os dados contrariam hipóteses",
        "topic_en": "Validation and negative results",
        "topic_pt": "Validação e resultados negativos",
    },
]
# Final texts: tools/artigos/<slug>.json  ->  {"abstract_en","abstract_pt","body_en","body_pt","description_en","description_pt","date"}
# Without that file the page is generated as "content under review" and carries noindex.


def load_article_text(slug):
    p = os.path.join(ROOT, "tools", "artigos", slug + ".json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return None


def build_publicacoes():
    d = 1
    cards = ""
    for i, art in enumerate(ARTICLES, 1):
        txt = load_article_text(art["slug"])
        status = stage("ok", "Final text", "Texto final") if txt else stage("pre", "Content under review", "Conteúdo em revisão")
        cards += f'''<a class="card pub" href="../artigos/{art["slug"]}/" data-evt="pub_open"><span class="n">{i}</span>
   <div class="row">{T(art["topic_en"], art["topic_pt"], "span", "tag l")} {status}</div>
   {T(art["title_en"], art["title_pt"], "h3")}
   {P("Technical article, English with a Portuguese version.", "Artigo técnico, em inglês com versão em português.")}</a>'''
    pending = "" if all(load_article_text(x["slug"]) for x in ARTICLES) else '''<div class="notice" style="margin-top:22px"><span>''' + T("<b>Content under review.</b> Pages marked as such exist so that each article has a stable address. The text is published here only when it is final.", "<b>Conteúdo em revisão.</b> As páginas assim marcadas existem para que cada artigo tenha um endereço estável. O texto só é publicado aqui quando estiver final.") + "</span></div>"
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Publications", "Publicações", None)])}
 {T("Technical publications", "Publicações técnicas", "span", "eyebrow", ' style="margin-top:18px"')}
 {T("Articles with a permanent address.", "Artigos com endereço permanente.", "h1")}
 {P("Each article has its own link to cite and share. Articles are written in English with a Portuguese version, and state their data, method and limitations. Titles reflect the subject of each article.", "Cada artigo tem seu próprio link para citar e compartilhar. Os artigos são escritos em inglês, com versão em português, e informam dados, método e limitações. Os títulos refletem o assunto de cada artigo.", "lead")}
</div></section>
<section class="alt" id="lista" aria-labelledby="li-h"><div class="wrap">
 <div class="sec-h">{T("Library", "Biblioteca", "span", "eyebrow")}{T("Five articles.", "Cinco artigos.", "h2", "", ' id="li-h"')}</div>
 <div class="pubs">{cards}</div>
 {pending}
</div></section>
{cta_block(d, "Discuss an article or propose a review.", "Discuta um artigo ou proponha uma revisão.")}
'''
    schema = webpage_schema("publicacoes/", "Technical publications", "Technical articles by ResonAnza, in English with a Portuguese version.", [("ResonAnza", SITE + "/"), ("Technical publications", SITE + "/publicacoes/")])
    page("publicacoes", d, "publicacoes",
         "Technical publications | ResonAnza",
         "Publicações técnicas | ResonAnza",
         "Technical articles by ResonAnza on screening of mature fields, historical hydrochemistry, the Açu Formation, Orquestra and negative results, in English with a Portuguese version.",
         "Artigos técnicos da ResonAnza sobre triagem de campos maduros, hidroquímica histórica, Formação Açu, Orquestra e resultados negativos, em inglês com versão em português.",
         body, "Technical publications", schema=schema)


def build_article(art):
    d = 2
    slug = art["slug"]
    rel = f"publicacoes/{slug}"
    # the requested permanent address is /artigos/<slug>/ ; /publicacoes/ is the index
    rel = f"artigos/{slug}"
    txt = load_article_text(slug)
    title_en, title_pt = art["title_en"], art["title_pt"]
    url = f"{SITE}/{rel}/"
    final = bool(txt)
    desc_en = (txt or {}).get("description_en") or f"{title_en}. Technical article by ResonAnza. Content under review."
    desc_pt = (txt or {}).get("description_pt") or f"{title_pt}. Artigo técnico da ResonAnza. Conteúdo em revisão."
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "@id": url + "#article", "mainEntityOfPage": url, "url": url,
             "headline": title_en, "alternativeHeadline": title_pt, "description": desc_en,
             "inLanguage": "en", "availableLanguage": ["en", "pt-BR"],
             "creativeWorkStatus": "Published" if final else "Draft",
             "isAccessibleForFree": True,
             "author": {"@type": "Organization", "name": "ResonAnza", "url": SITE + "/"},
             "publisher": {"@type": "Organization", "name": "ResonAnza", "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/logo.png"}},
             "image": SITE + "/og.jpg",
             "dateModified": (txt or {}).get("date", DATE_ISO),
             **({"datePublished": txt["date"]} if txt and txt.get("date") else {})},
            breadcrumbs_schema([("ResonAnza", SITE + "/"), ("Technical publications", SITE + "/publicacoes/"), (title_en, url)]),
        ],
    }
    if final:
        sl = os.path.join(ROOT, "assets", "artigos", slug)
        gallery = ""
        if os.path.isdir(sl):
            imgs = "".join(
                f'<img src="../../assets/artigos/{slug}/en-{k}.webp" data-pt-src="../../assets/artigos/{slug}/pt-{k}.webp" width="720" height="900" loading="lazy" decoding="async" '
                f'alt="Carousel slide {k} of 6: {a(title_en)}" data-pt-alt="Slide {k} de 6 do carrossel: {a(title_pt)}">'
                for k in range(1, 7))
            gallery = (f'<div class="wrap" style="padding:0;margin-top:34px">{T("Summary in six slides", "Resumo em seis slides", "h2")}'
                       f'{P("The same content as the LinkedIn carousel. Each slide carries its own source and reference date.", "O mesmo conteúdo do carrossel do LinkedIn. Cada slide traz a própria fonte e a data de referência.", "note-s")}'
                       f'<div class="slides">{imgs}</div></div>')
        inner = (f'<div class="article">'
                 f'{T(txt["abstract_en"], txt["abstract_pt"], "p", "lead")}'
                 f'{T(txt["body_en"], txt["body_pt"], "div")}</div>' + gallery)
    else:
        inner = f'''<div class="notice" role="note"><span>{T("<b>Content under review.</b> The final text of this article is being reviewed and has not been published. This page reserves its permanent address. Nothing on it is a result.", "<b>Conteúdo em revisão.</b> O texto final deste artigo está em revisão e ainda não foi publicado. Esta página reserva o endereço permanente. Nada nela é resultado.")}</span></div>
 <div class="article">
  {T("Abstract", "Resumo", "h2")}
  {P("To be inserted after review.", "A inserir após a revisão.")}
  {T("Data, method and limitations", "Dados, método e limitações", "h2")}
  {P("Each article states its sources, the origin label of its numbers (measured, extracted, calculated, inferred), the reference date and the limitations of the result.", "Cada artigo informa as fontes, o selo de origem dos números (medido, extraído, calculado, inferido), a data de referência e as limitações do resultado.")}
 </div>'''
    share = f'''<div class="share"><a class="btn s" href="mailto:?subject={a(title_en)}&amp;body={SITE}/{rel}/" data-evt="article_share" data-pt="Compartilhar por e-mail">Share by e-mail</a><a class="btn s" href="../../publicacoes/" data-pt="Todas as publicações">All publications</a></div>'''
    body = f'''
<section class="ph"><div class="wrap">
 {crumbs(d, [("Publications", "Publicações", "publicacoes/"), (title_en, title_pt, None)])}
 {T("Technical article", "Artigo técnico", "span", "eyebrow", ' style="margin-top:18px"')}
 {T(title_en, title_pt, "h1")}
 <div class="meta">{T("ResonAnza", "ResonAnza")}<span>{T("English, with a Portuguese version", "Inglês, com versão em português")}</span><span>{T("Reference date", "Data de referência")}: <b data-pt="{REF_PT}">{REF_EN}</b></span>{stage("ok", "Final text", "Texto final") if final else stage("pre", "Content under review", "Conteúdo em revisão")}</div>
 {share}
</div></section>
<section class="alt" aria-label="Article" data-pt-aria="Artigo"><div class="wrap">
 {inner}
</div></section>
<section style="padding-top:0"><div class="wrap">
 {P("How to cite: ResonAnza. " + title_en + ". " + url + ". Reference date " + REF_EN + ".", "Como citar: ResonAnza. " + title_pt + ". " + url + ". Data de referência " + REF_PT + ".", "note-s")}
</div></section>
{cta_block(d, "Comment on this article or propose a review.", "Comente este artigo ou proponha uma revisão.")}
'''
    trail = [("Technical publications", SITE + "/publicacoes/")]
    page(rel, d, "publicacoes", f"{title_en} | ResonAnza", f"{title_pt} | ResonAnza", desc_en, desc_pt, body,
         title_en, trail_extra=trail, schema=schema, articles=True, noindex=not final, og_type="article")


# ------------------------------------------------------------------ 404
def build_404():
    """Standalone 404 with root-absolute paths, so it works from any depth."""
    def absolutize(h):
        return re.sub(r'(href|src)="(?!https?:|mailto:|#|/)([^"]*)"',
                      lambda m: f'{m.group(1)}="/{m.group(2).replace("./", "", 1) if m.group(2).startswith("./") else m.group(2)}"', h)
    body = f'''
<section class="ph"><div class="wrap">
 {T("Page not found", "Página não encontrada", "span", "eyebrow")}
 {T("This page does not exist or has moved.", "Esta página não existe ou foi movida.", "h1")}
 {P("Use the menu, or go back to the home page or to the list of publications.", "Use o menu ou volte à página inicial ou à lista de publicações.", "lead")}
 <p style="margin-top:22px"><a class="btn" href="/" data-pt="Página inicial">Home page</a> <a class="btn s" href="/publicacoes/" data-pt="Publicações">Publications</a></p>
</div></section>'''
    out = head(0, "404.html", "Page not found | ResonAnza", "Página não encontrada | ResonAnza",
               "Page not found.", "Página não encontrada.", {"@context": "https://schema.org", "@type": "WebPage", "name": "Page not found"}, noindex=True)
    out = out.replace('<link rel="canonical" href="https://resonanza.com.br/404.html/">\n', "")
    out = re.sub(r'<link rel="alternate" hreflang[^>]*>\n', "", out)
    out = absolutize(out)
    out += "\n<body>\n" + absolutize(header(0, None)) + '\n<main id="main">' + absolutize(body) + "</main>\n" + absolutize(footer(0)) + '\n<script src="/assets/site.js" defer></script>\n</body>\n</html>\n'
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(out)


# ------------------------------------------------------------------ home header/footer refresh
def refresh_home():
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    h = header(0, None)
    f = footer(0)
    s = re.sub(r"<header class=\"top\">.*?</header>", lambda m: h, s, count=1, flags=re.S)
    s = re.sub(r"<footer>.*?</footer>", lambda m: f, s, count=1, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    build_servicos(); build_pesquisa(); build_orquestra(); build_casos(); build_parcerias(); build_publicacoes()
    for art in ARTICLES:
        build_article(art)
    build_404()
    if "--no-home" not in sys.argv:
        refresh_home()
    print("ok")
