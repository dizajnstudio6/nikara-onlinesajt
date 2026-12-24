#!/usr/bin/env python3
"""Static site generator for nikaraadvisory.com.

Edit content in content_en.py / content_sr.py and site settings below, then run:
    NIKARA_CONTACT_EMAIL=you@example.com python3 _build/build.py
All pages are written to the repository root (English) and /sr/ (Serbian).
GitHub Pages ignores this _build folder.
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from content_en import EN
from content_sr import SR
from articles import ARTICLES, CASE_STUDIES
from home_en import HOME_EN, PHOTO_LABELS_EN
from home_sr import HOME_SR, PHOTO_LABELS_SR
EN["h2"], EN["photo_labels"] = HOME_EN, PHOTO_LABELS_EN
SR["h2"], SR["photo_labels"] = HOME_SR, PHOTO_LABELS_SR

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSET_V = "20261217"

# ---------------------------------------------------------------- site settings
SITE = {
    "domain": "https://nikaraadvisory.com",
    # Public contact email: set via the NIKARA_CONTACT_EMAIL environment variable when building.
    "email": os.environ.get("NIKARA_CONTACT_EMAIL", "").strip(),
    # Sara's direct address, shown on the founder page (NIKARA_FOUNDER_EMAIL).
    "founder_email": os.environ.get("NIKARA_FOUNDER_EMAIL", "").strip(),
    "whatsapp": "+381631933510",
    # TODO: paste Sara's LinkedIn profile URL here, e.g. "https://www.linkedin.com/in/...".
    # While empty, "Connect with Sara" links to the contact form instead.
    "linkedin": "https://www.linkedin.com/in/sara-gacevic-750498351/",
    # Optional form backend (e.g. a Formspree/Web3Forms endpoint) — only after approval.
    # While empty, forms open a pre-filled email to the contact address (no third-party service).
    "form_endpoint": "",
    # Authentic photos of Sara: put files in assets/img/ and set the names, e.g. "sara-hero.jpg".
    # While empty, a clearly labelled placeholder is shown.
    "photos": {"hero": "sara-gacevic-hero.jpg", "founder": "sara-gacevic-portrait.jpg", "speaking": "sara-gacevic-speaking-close.jpg"},
    "credit": ("Design Studio RS", "https://dizajnstudiors.com"),
}
EMAIL_PH = "[[Contact email to be confirmed]]"

_SVG = '<svg class="ico" viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">{}</svg>'
ICONS = {
    "executive-leadership": _SVG.format('<rect x="4" y="10" width="24" height="16" rx="1.5"/><path d="M12 10V7.5A1.5 1.5 0 0 1 13.5 6h5A1.5 1.5 0 0 1 20 7.5V10M4 16h24M14.5 16v2.5h3V16"/>'),
    "business-growth": _SVG.format('<path d="M5 27h22"/><rect x="7" y="18" width="4" height="9"/><rect x="14" y="13" width="4" height="14"/><rect x="21" y="7" width="4" height="20"/>'),
    "brand-creative": _SVG.format('<path d="M16 5 4 11l12 6 12-6-12-6Z"/><path d="m4 16 12 6 12-6M4 21l12 6 12-6"/>'),
    "marketing-communications": _SVG.format('<path d="M5 13v6h4l11 6V7L9 13H5Z"/><path d="M9 19l2 7h3l-1.5-6M24 12.5a4.5 4.5 0 0 1 0 7"/>'),
    "executive-education": _SVG.format('<path d="M16 7 3 13l13 6 13-6-13-6Z"/><path d="M9 16v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6M27 14v7"/>'),
}

PANEL_ALT = {"en": "Sara Gačević answering questions during a panel discussion", "sr": "Sara Gačević odgovara na pitanja tokom panel diskusije"}
SCREEN_ALT = {"en": "Sara Gačević on the main screen during a conference keynote", "sr": "Sara Gačević na velikom ekranu tokom predavanja na konferenciji"}
WORKSHOP_ALT = {"en": "Sara Gačević leading a corporate workshop", "sr": "Sara Gačević vodi korporativnu radionicu"}

LANGS = [EN, SR]
OTHER = {"en": SR, "sr": EN}


def e(s):
    """Escape text; [[...]] becomes a visible placeholder marker."""
    s = html.escape(str(s), quote=True)
    return re.sub(r"\[\[(.+?)\]\]", r'<mark class="ph">\1</mark>', s)


def email_link():
    if SITE["email"]:
        return f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>'
    return e(EMAIL_PH)


def u(L, path):
    return (L["prefix"] + path) if path != "/" else (L["prefix"] + "/" if L["prefix"] else "/")


def contact_url(L, kind=None, anchor=True):
    q = f"?type={kind}" if kind else ""
    return u(L, "/contact/") + q + ("#inquiry" if anchor else "")


def btn(label, href, style="primary", track=None):
    t = f' data-track="{e(track)}"' if track else ""
    return f'<a class="btn btn-{style}" href="{href}"{t}><span>{e(label)}</span></a>'


def arrow_link(label, href):
    return f'<a class="link-arrow" href="{href}">{e(label)}<span aria-hidden="true">→</span></a>'


def linkedin_href(L):
    return SITE["linkedin"] or contact_url(L, "partnership")


# ---------------------------------------------------------------- layout
def header(L, path):
    n = L["nav"]
    def a(p, label):
        cur = ' aria-current="page"' if p == path else ""
        return f'<a href="{u(L, p)}"{cur}>{e(label)}</a>'
    def dd(key, label, items, active):
        lis = "".join(f"<li>{a(p, l)}</li>" for p, l in items)
        cls = " is-active" if active else ""
        return (f'<li class="has-dd{cls}"><button class="dd-toggle" type="button" aria-expanded="false" aria-controls="dd-{key}">{e(label)}'
                f'<svg aria-hidden="true" viewBox="0 0 10 6"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.2"/></svg></button>'
                f'<ul class="dd" id="dd-{key}">{lis}</ul></li>')
    about_items = [("/about/", n["about"]), ("/founder/", n["founder"]), ("/partners/", n["partners"]), ("/about/#approach", n["approach"])]
    exp_items = [("/expertise/", n["expertise_all"])] + [(f"/expertise/{d['slug']}/", d["name"]) for d in L["divisions"]]
    ins_items = [("/insights/", n["insights"]), ("/case-studies/", n["cases"])]
    is_about = path in ("/about/", "/founder/", "/partners/")
    items = (f'<li class="only-mobile">{a("/", n["home"])}</li>'
             + dd("about", n["about_group"], about_items, is_about)
             + dd("expertise", n["expertise"], exp_items, path.startswith("/expertise/"))
             + f"<li>{a('/engagement-models/', n['engagement'])}</li>"
             + f"<li>{a('/speaking/', n['speaking'])}</li>"
             + dd("insights", n["insights_group"], ins_items, path in ("/insights/", "/case-studies/") or path.startswith("/insights/"))
             + f"<li>{a('/contact/', n['contact'])}</li>")
    other = OTHER[L["lang"]]
    return f'''<a class="skip" href="#main">{e(n["skip"])}</a>
<header class="site-header" id="top">
  <div class="wrap header-inner">
    <a class="logo" href="{u(L, "/")}" aria-label="NIKARA Advisory — {e(n["home"])}">
      <img src="/assets/img/logo-light.png" alt="NIKARA Advisory" width="667" height="484">
    </a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{items}</ul>
      <div class="nav-mobile-foot">{btn(n["cta"], contact_url(L, "partnership"), "primary", "nav_consultation")}</div>
    </nav>
    <div class="header-actions">
      <a class="lang" href="{u(other, "/" if path == "/404/" else path)}" hreflang="{other["lang"]}" lang="{other["lang"]}" title="{e(other["nav"]["lang_switch"])}: {e(L["other_name"])}">{e(L["other_label"])}</a>
      <a class="btn btn-primary btn-sm header-cta" href="{contact_url(L, "partnership")}" data-track="header_consultation"><span>{e(n["cta"])}</span></a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="sr">{e(n["menu"])}</span><i></i><i></i></button>
    </div>
  </div>
</header>'''


def footer(L):
    n, ui = L["nav"], L["ui"]
    div_links = "".join(f'<li><a href="{u(L, "/expertise/" + d["slug"] + "/")}">{e(d["name"])}</a></li>' for d in L["divisions"])
    company = [("/about/", n["about"]), ("/founder/", n["founder"]), ("/partners/", n["partners"]), ("/engagement-models/", n["engagement"]),
               ("/speaking/", n["speaking"]), ("/insights/", n["insights"]), ("/case-studies/", n["cases"]), ("/contact/", n["contact"])]
    comp_links = "".join(f'<li><a href="{u(L, p)}">{e(l)}</a></li>' for p, l in company)
    wa = SITE["whatsapp"].replace("+", "")
    li = f'<li><a href="{SITE["linkedin"]}" rel="noopener" target="_blank">LinkedIn</a></li>' if SITE["linkedin"] else ""
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <img src="/assets/img/logo-light.png" alt="NIKARA Advisory" width="667" height="484">
        <p class="footer-tag">{e(L["brand"]["tagline"])}</p>
        <p class="footer-sub">{e(ui["footer_tagline"])}</p>
      </div>
      <div class="footer-col"><h2>{e(n["expertise"])}</h2><ul>{div_links}</ul></div>
      <div class="footer-col"><h2>{e(ui["footer_company"])}</h2><ul>{comp_links}</ul></div>
      <div class="footer-col"><h2>{e(ui["footer_contact"])}</h2><ul class="contact-list">
        <li>{email_link()}</li>
        <li><a href="https://wa.me/{wa}" rel="noopener" target="_blank">{e(ui["whatsapp"])} · {SITE["whatsapp"]}</a></li>
        <li><a href="{u(L, "/contact/")}#wechat">{e(ui["wechat"])} (QR)</a></li>{li}
      </ul>
      {btn(n["cta"], contact_url(L, "partnership"), "light", "footer_consultation")}</div>
    </div>
    <div class="footer-bottom">
      <p>© 2026 NIKARA Advisory. {e(ui["rights"])}</p>
      <p><a href="{u(L, "/privacy/")}">{e(ui["privacy"])}</a><span class="dot">·</span>{e(ui["credit_prefix"])} <a href="{SITE["credit"][1]}" rel="noopener" target="_blank">{SITE["credit"][0]}</a></p>
    </div>
  </div>
</footer>'''


def org_jsonld():
    data = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "NIKARA Advisory",
            "alternateName": "NIKARA Advisory Group", "url": SITE["domain"] + "/",
            "logo": SITE["domain"] + "/assets/img/icon-512.png", "image": SITE["domain"] + "/assets/img/og-image.jpg",
            "description": EN["brand"]["desc1"], "areaServed": "Worldwide",
            "founder": {"@type": "Person", "name": "Sara Gačević", "jobTitle": "Founder & Managing Director"},
            "knowsLanguage": ["en", "sr"]}
    if SITE["email"]:
        data["email"] = SITE["email"]
    if SITE["linkedin"]:
        data["sameAs"] = [SITE["linkedin"]]
    return data


def page(L, path, title, description, body, jsonld=None, noindex=False, out=None, body_cls=""):
    other = OTHER[L["lang"]]
    canonical = SITE["domain"] + u(L, path)
    alt_en = SITE["domain"] + u(EN, path)
    alt_sr = SITE["domain"] + u(SR, path)
    ld = jsonld if jsonld is not None else (org_jsonld() if path == "/" else None)
    ld_tag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    alt_tags = "" if noindex else (f'<link rel="alternate" hreflang="en" href="{alt_en}">\n'
                                   f'<link rel="alternate" hreflang="sr" href="{alt_sr}">\n'
                                   f'<link rel="alternate" hreflang="x-default" href="{alt_en}">')
    doc = f'''<!DOCTYPE html>
<html lang="{L["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{robots}<link rel="canonical" href="{canonical}">
{alt_tags}
<meta property="og:type" content="website">
<meta property="og:site_name" content="NIKARA Advisory">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE["domain"]}/assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{L["locale"]}">
<meta property="og:locale:alternate" content="{other["locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#242635">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/cormorant-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_V}">
<script>document.documentElement.classList.add("js")</script>
{ld_tag}
</head>
<body{f' class="{body_cls}"' if body_cls else ""}>
{header(L, path)}
<main id="main">
{body}
</main>
{footer(L)}
<script src="/assets/js/config.js?v={ASSET_V}"></script>
<script src="/assets/js/site.js?v={ASSET_V}" defer></script>
</body>
</html>
'''
    target = out or os.path.join(ROOT, (L["prefix"] + path).lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(doc)
    return target


# ---------------------------------------------------------------- shared blocks
def page_hero(eyebrow, h1, lead=None, extra="", cls="", photo_html="", after=""):
    lead_html = f'<p class="lead reveal">{e(lead)}</p>' if lead else ""
    inner = f'''<div><p class="eyebrow reveal">{e(eyebrow)}</p>
  <h1 class="reveal">{e(h1)}</h1>
  {lead_html}{extra}</div>'''
    if photo_html:
        cls += " has-photo"
        inner += photo_html
    return f'<section class="page-hero {cls}"><div class="wrap">{inner}</div>{after}</section>'


def section_head(eyebrow, title, intro=None, tag="h2"):
    i = f'<p class="section-intro">{e(intro)}</p>' if intro else ""
    eb = f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ""
    return f'<div class="section-head reveal">{eb}<{tag}>{e(title)}</{tag}>{i}</div>'


def approach_block(L, eyebrow, title):
    stages = "".join(
        f'<li class="reveal"><span class="num">{L["ui"]["stage"]} {i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>'
        for i, (t, d) in enumerate(L["approach"], 1))
    return f'''<section class="section approach" id="approach"><div class="wrap">
{section_head(eyebrow, title)}
<ol class="stages">{stages}</ol>
</div></section>'''


def divisions_index(L):
    rows = ""
    for i, d in enumerate(L["divisions"], 1):
        rows += f'''<li class="reveal"><a href="{u(L, "/expertise/" + d["slug"] + "/")}">
  <span class="num">{i:02d}</span><span class="d-name">{e(d["name"])}</span><span class="d-tag">{e(d["tagline"])}</span><span class="d-arrow" aria-hidden="true">→</span></a></li>'''
    return f'<ol class="division-index">{rows}</ol>'


def model_cards(L, detailed=False):
    out = ""
    for i, m in enumerate(L["models"], 1):
        extra = ""
        if detailed:
            inc = "".join(f"<li>{e(x)}</li>" for x in m["includes"])
            extra = (f'<div class="model-meta"><div><h3 class="meta-h">{e(L["ui"]["suitable_for"])}</h3><p>{e(m["suits"])}</p></div>'
                     f'<div><h3 class="meta-h">{e(L["ui"]["includes"])}</h3><ul class="ticks">{inc}</ul></div></div>')
        else:
            extra = f'<p class="suits"><strong>{e(L["ui"]["suitable_for"])}:</strong> {e(m["suits"])}</p>'
        href = u(L, "/speaking/") + "#book" if m["inquiry"] == "speaking" else contact_url(L, m["inquiry"])
        cta = f'<div class="model-cta">{btn(L["cta"][m["cta"]], href, "outline", "model_" + m["slug"])}</div>'
        if detailed:
            out += (f'<article class="model reveal" id="{m["slug"]}"><div class="model-head"><span class="num">{i:02d}</span><h2>{e(m["name"])}</h2></div>'
                    f'<div class="model-body"><p class="model-sum">{e(m["summary"])}</p>{extra}{cta}</div></article>')
            continue
        out += f'''<article class="model reveal" id="{m["slug"]}">
  <span class="num">{i:02d}</span>
  <h3>{e(m["name"])}</h3>
  <p>{e(m["summary"])}</p>
  {extra}
  {cta}
</article>'''
    return f'<div class="models{" models-detailed" if detailed else ""}">{out}</div>'


def partner_grid(L):
    items = "".join(f'<li class="reveal"><span class="num">{i:02d}</span><h2>{e(t)}</h2><p>{e(d)}</p></li>' for i, (t, d) in enumerate(L["partners"], 1))
    return f'<ul class="partner-grid">{items}</ul>'


def industries_block(L):
    chips = "".join(f"<li>{e(x)}</li>" for x in L["industries"])
    return f'''<div class="industries reveal"><h2>{e(L["industries_title"])}</h2><p>{e(L["industries_text"])}</p><ul class="chips">{chips}</ul></div>'''


def photo(L, key, cls="", alt=None):
    f = SITE["photos"].get(key)
    alt = alt if alt is not None else f'{L["founder"]["name"]} — {L["founder"]["role"]}'
    if f:
        return f'<figure class="photo {cls}"><img src="/assets/img/{f}" alt="{e(alt)}" loading="{"eager" if key == "hero" else "lazy"}"></figure>'
    # PLACEHOLDER until an authentic photo is provided (set SITE["photos"][key]).
    return (f'<figure class="photo photo-ph {cls}" data-placeholder="photo-{key}">'
            f'<img class="ph-mark" src="/assets/img/mark-light.png" alt="" width="161" height="144">'
            f'<figcaption>{e(L["photo_labels"][key])}</figcaption></figure>')


def portrait(L, cls=""):
    return photo(L, "founder", cls)


def final_cta(L, title=None, text=None):
    f = L["h2"]["final"]
    return f'''<section class="final-cta"><div class="wrap final-grid">
  <div class="reveal"><p class="eyebrow">{e(f["eyebrow"])}</p><h2>{e(title or f["title"])}</h2></div>
  <div class="reveal"><p>{e(text or f["text"])}</p>
  <div class="actions">{btn(f["cta1"], contact_url(L), "primary", "final_discuss")}{btn(f["cta2"], contact_url(L, "partnership"), "outline", "final_consultation")}</div></div>
</div></section>'''


def opt(values, placeholder=None):
    o = f'<option value="">{e(placeholder)}</option>' if placeholder else ""
    for v in values:
        if isinstance(v, tuple):
            o += f'<option value="{e(v[0])}">{e(v[1])}</option>'
        else:
            o += f"<option>{e(v)}</option>"
    return o


def field(id_, label, control, req=False, full=False):
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    return f'<div class="field{" full" if full else ""}"><label for="{id_}">{e(label)}{star}</label>{control}</div>'


def consent_and_submit(L, fid, submit_label):
    fm = L["form"]
    return f'''<div class="field full consent"><input type="checkbox" id="{fid}-consent" name="consent" required>
<label for="{fid}-consent">{e(fm["consent"])} <a href="{u(L, "/privacy/")}">{e(fm["consent_link"])}</a>. <span class="req" aria-hidden="true">*</span></label></div>
<div class="hp" aria-hidden="true"><label for="{fid}-hp">Leave empty</label><input id="{fid}-hp" name="company_fax" tabindex="-1" autocomplete="off"></div>
<div class="form-foot full"><p class="req-note"><span class="req">*</span> {e(fm["required"])}</p><button class="btn btn-primary" type="submit"><span>{e(submit_label)}</span></button></div>
<p class="form-status full" role="status" aria-live="polite"></p>'''


def form_messages(L):
    fm = L["form"]
    return (f'data-msg-success="{e(fm["success"])}" data-msg-success-api="{e(fm["success_api"])}" '
            f'data-msg-error="{e(fm["error"])}" data-msg-invalid="{e(fm["invalid"])}" data-msg-sending="{e(fm["sending"])}"')


def business_form(L):
    fm = L["form"]
    types = [(k, t) for k, t, _ in L["pathways"]]
    interests = [d["name"] for d in L["divisions"]]
    models = [m["name"] for m in L["models"]] + [fm["not_sure"]]
    def i(n, t="text", ac="", req=False, ph=""):
        return (f'<input id="bf-{n}" name="{n}" type="{t}"' + (f' autocomplete="{ac}"' if ac else "")
                + (" required" if req else "") + (f' placeholder="{e(ph)}"' if ph else "") + ">")
    return f'''<form class="inquiry-form" data-form="business" data-subject="{e(fm["mail_subject"])}" novalidate {form_messages(L)}>
{field("bf-type", fm["inquiry_type"], f'<select id="bf-type" name="inquiry_type" required>{opt(types, fm["select"])}</select>', True, True)}
{field("bf-name", fm["full_name"], i("name", ac="name", req=True), True)}
{field("bf-company", fm["company"], i("company", ac="organization", req=True), True)}
{field("bf-title", fm["job_title"], i("title", ac="organization-title"))}
{field("bf-email", fm["email"], i("email", "email", "email", True), True)}
{field("bf-country", fm["country"], i("country", ac="country-name"))}
{field("bf-website", fm["website"], i("website", "url", "url", ph="https://"))}
{field("bf-interest", fm["interest"], f'<select id="bf-interest" name="interest">{opt(interests + [fm["not_sure"]], fm["select"])}</select>')}
{field("bf-model", fm["model"], f'<select id="bf-model" name="model">{opt(models, fm["select"])}</select>')}
{field("bf-objectives", fm["objectives"], f'<textarea id="bf-objectives" name="objectives" rows="5" required placeholder="{e(fm["objectives_ph"])}"></textarea>', True, True)}
{field("bf-budget", fm["budget"], f'<select id="bf-budget" name="budget">{opt(fm["budgets"], fm["select"])}</select>')}
{field("bf-start", fm["start"], f'<select id="bf-start" name="start">{opt(fm["starts"], fm["select"])}</select>')}
{field("bf-additional", fm["additional"], '<textarea id="bf-additional" name="additional" rows="3"></textarea>', False, True)}
{consent_and_submit(L, "bf", fm["submit"])}
</form>'''


def speaking_form(L):
    fm = L["form"]
    def i(n, t="text", ac="", req=False):
        return f'<input id="sf-{n}" name="{n}" type="{t}"' + (f' autocomplete="{ac}"' if ac else "") + (" required" if req else "") + ">"
    return f'''<form class="inquiry-form" data-form="speaking" data-subject="{e(fm["mail_subject_speaking"])}" novalidate {form_messages(L)}>
{field("sf-name", fm["name"], i("name", ac="name", req=True), True)}
{field("sf-organization", fm["organization"], i("organization", ac="organization", req=True), True)}
{field("sf-email", fm["email"], i("email", "email", "email", True), True)}
{field("sf-event", fm["event_type"], f'<select id="sf-event" name="event_type" required>{opt(fm["event_types"], fm["select"])}</select>', True)}
{field("sf-topic", fm["topic"], f'<select id="sf-topic" name="topic">{opt(L["speaking_topics"] + [fm["custom_topic"]], fm["select"])}</select>')}
{field("sf-format", fm["format"], f'<select id="sf-format" name="format">{opt(fm["formats"], fm["select"])}</select>')}
{field("sf-audience", fm["audience"], f'<textarea id="sf-audience" name="audience" rows="3" placeholder="{e(fm["audience_ph"])}"></textarea>', False, True)}
{field("sf-size", fm["audience_size"], f'<select id="sf-size" name="audience_size">{opt(fm["sizes"], fm["select"])}</select>')}
{field("sf-location", fm["location"], i("location"))}
{field("sf-date", fm["date"], i("date", "date"))}
{field("sf-req", fm["requirements"], '<textarea id="sf-req" name="requirements" rows="3"></textarea>', False, True)}
{consent_and_submit(L, "sf", fm["submit_speaking"])}
</form>'''


# ---------------------------------------------------------------- pages
def build_home(L):
    H, c, f = L["h2"], L["cta"], L["founder"]
    hero, pos, of, ch, en, fo, ex, sp, ins = (H[k] for k in ("hero", "position", "offer", "challenges", "engage", "founder", "experience", "speaking", "insights"))

    hf = SITE["photos"].get("hero")
    if hf:
        hero_bg = (f'<div class="hero-bg hero-cutout"><picture><source srcset="/assets/img/sara-gacevic-hero-cutout.webp" type="image/webp">'
                   f'<img src="/assets/img/sara-gacevic-hero-cutout.png" alt="{e(f["name"])} — {e(f["role"])}" width="1143" height="990" fetchpriority="high"></picture></div>')
    else:  # PLACEHOLDER until an authentic hero photo of Sara is provided
        hero_bg = (f'<div class="hero-bg hero-bg-ph" data-placeholder="photo-hero"><figure>'
                   f'<img class="ph-mark" src="/assets/img/mark-light.png" alt="" width="161" height="144">'
                   f'<figcaption>{e(L["photo_labels"]["hero"])}</figcaption></figure></div>')
    short = {"executive-education": "Education & Speaking" if L["lang"] == "en" else "Edukacija i predavanja"}
    divbar = "".join(f'<li><a href="#svc-{d["slug"]}"><span>{e(short.get(d["slug"], d["name"]))}</span></a></li>' for d in L["divisions"])
    ways = "".join(f'<li><span class="num">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(pos["ways"], 1))
    pos_text = "".join(f"<p>{e(x)}</p>" for x in pos["text"])

    divs = {d["slug"]: (i, d) for i, d in enumerate(L["divisions"], 1)}
    _, lead = divs["executive-leadership"]
    types = "".join(f'<li><h4>{e(t)}</h4><p>{e(x)}</p></li>' for t, x in of["types"])
    takes = "".join(f"<li>{e(t)}</li>" for t in of["takes"])
    tiles = ""
    for slug in ("business-growth", "brand-creative", "marketing-communications"):
        i, d = divs[slug]
        head, line = of["grid"][slug]
        tiles += f'''<a class="tile reveal" id="svc-{slug}" href="{u(L, "/expertise/" + slug + "/")}">
  <span class="tile-label">{i:02d} / {e(d["name"])}</span>
  <span class="tile-img"><img src="/assets/img/div-{slug}.jpg" alt="{e(of["img_alt"][slug])}" loading="lazy" width="1200" height="750"></span>
  <span class="tile-head">{e(head)}</span>
  <span class="tile-text">{e(line)}</span>
  <span class="tile-go" aria-hidden="true">↗</span>
</a>'''
    i5, d5 = divs["executive-education"]
    spk = of["speaker"]
    spk_formats = "".join(f"<li>{e(x)}</li>" for x in spk["formats"])
    speaker_html = f'''<div class="speaker-block reveal" id="svc-executive-education">
    <a class="speaker-img" href="{u(L, "/speaking/")}"><img src="/assets/img/sara-gacevic-speaking.jpg" alt="{e(of["img_alt"]["executive-education"])}" loading="lazy" width="1400" height="1750"></a>
    <div class="speaker-copy">
      <span class="tile-label">{i5:02d} / {e(d5["name"])}</span>
      <h3>{e(of["grid"]["executive-education"][0])}</h3>
      <p class="speaker-lead">{e(of["grid"]["executive-education"][1])}</p>
      <p>{e(spk["text"])}</p>
      <ul class="speaker-formats">{spk_formats}</ul>
      <div class="actions">{btn(spk["cta"], u(L, "/speaking/") + "#book", "sand", "offer_book_speaker")}<a class="link-arrow" href="{u(L, "/speaking/")}">{e(spk["more"])}<span aria-hidden="true">→</span></a></div>
    </div>
  </div>'''
    offer_html = f'''<section class="offer" id="services">
  <div class="wrap offer-intro reveal"><p class="eyebrow">{e(of["eyebrow"])}</p><h2>{e(of["title"])}</h2><p class="offer-statement">{e(of["statement"])}</p></div>
  <div class="flagship" id="svc-executive-leadership"><div class="wrap flag-grid">
    <div class="flag-main reveal">
      <span class="tile-label">01 / {e(lead["name"])}</span>
      <h3>{e(of["flag_head"])}</h3>
      <p class="flag-text">{e(of["flag_text"])}</p>
      <h4 class="takes-title">{e(of["takes_title"])}</h4>
      <ul class="takes">{takes}</ul>
      <a class="flag-cta" href="{u(L, "/expertise/executive-leadership/")}">{e(of["flag_cta"])} <span aria-hidden="true">↗</span></a>
    </div>
    <ul class="flag-types reveal">{types}</ul>
  </div></div>
  <div class="wrap"><div class="tiles">{tiles}</div>
  {speaker_html}
  <p class="offer-closing reveal">{e(of["closing"])}</p></div>
</section>'''
    chs = ""
    for i, (t, how, caps) in enumerate(ch["items"], 1):
        links = "".join(f'<a href="{u(L, p)}">{e(n)}</a>' for n, p in caps)
        chs += f'''<li class="challenge reveal"><span class="num">{i:02d}</span><h3>{e(t)}</h3><p>{e(how)}</p>
<div class="cap"><span>{e(ch["capability"])}</span>{links}</div></li>'''

    fpoints = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in fo["points"])
    stats = "".join(f"<li class=\"reveal\"><strong>{e(n)}</strong><p>{e(d)}</p></li>" for n, d in ex["stats"])
    sectors = "".join(f"<li>{e(x)}</li>" for x in L["industries"])
    formats = "".join(f"<li>{e(x)}</li>" for x in sp["formats"])
    topics = "".join(f'<li><span class="num">{i:02d}</span>{e(t)}</li>' for i, t in enumerate(L["speaking_topics"][:6], 1))

    lang_articles = sorted([a for a in ARTICLES if a["lang"] == L["lang"]], key=lambda x: x["date"], reverse=True)[:3]
    if lang_articles:
        teasers = "".join(f'<li class="teaser reveal"><span class="tag">{e(L["insight_categories"][a["category"]])}</span>'
                          f'<h3><a href="{u(L, "/insights/" + a["slug"] + "/")}">{e(a["title"])}</a></h3><p>{e(a["summary"])}</p></li>' for a in lang_articles)
        ins_intro = ""
    else:
        teasers = ""
        ins_intro = ins["text"]

    body = f'''
<section class="hero">
  {hero_bg}
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap hero-inner">
    <div class="hero-copy">
      <p class="eyebrow reveal">{e(hero["eyebrow"])}</p>
      <h1 class="reveal"><span>{e(hero["h1a"])}</span> <em>{e(hero["h1b"])}</em></h1>
      <p class="hero-desc reveal">{e(hero["desc"])}</p>
      <div class="actions reveal">{btn(hero["cta1"], u(L, "/expertise/"), "sand", "hero_expertise")}{btn(hero["cta2"], contact_url(L), "ghost-light", "hero_talk")}</div>
      <aside class="hero-name reveal">
      <p class="hn-name">{e(f["name"])}</p>
      <p class="hn-role">{e(f["role"])}</p>
      <p class="hn-pos">{e(f["positioning"])}</p>
    </aside>
    </div>

  </div>
</section>
<nav class="div-bar" aria-label="{e(hero["divisions_label"])}"><ul class="wrap">{divbar}</ul></nav>

{offer_html}

<section class="section"><div class="wrap">
  <div class="position-grid">
    <div class="reveal"><p class="eyebrow">{e(pos["eyebrow"])}</p><h2>{e(pos["title"])}</h2></div>
    <div class="position-text reveal">{pos_text}{arrow_link(L["nav"]["about"], u(L, "/about/"))}</div>
  </div>
  <div class="ways reveal"><p class="ways-title">{e(pos["ways_title"])}</p><ul class="ways-list">{ways}</ul></div>
</div></section>



<section class="section sec-white"><div class="wrap">
  {section_head(ch["eyebrow"], ch["title"], ch["intro"])}
  <ol class="challenges">{chs}</ol>
</div></section>

<section class="section sec-charcoal"><div class="wrap">
  {section_head(en["eyebrow"], en["title"], en["intro"])}
  {model_cards(L)}
</div></section>

<section class="founder-split">
  {photo(L, "founder", "reveal")}
  <div class="founder-copy reveal">
    <p class="eyebrow">{e(fo["eyebrow"])}</p>
    <h2>{e(fo["title"])}</h2>
    <p class="lead">{e(fo["lead"])}</p>
    <ul class="fpoints">{fpoints}</ul>
    <div class="team-box"><h3>{e(fo["team_title"])}</h3><p>{e(fo["team_text"])}</p></div>
    <div class="actions">{btn(fo["cta1"], u(L, "/founder/"), "primary")}{btn(fo["cta2"], contact_url(L, "partnership"), "outline")}</div>
  </div>
</section>

<section class="section sec-navy"><div class="wrap">
  {section_head(ex["eyebrow"], ex["title"])}
  <ul class="stats">{stats}</ul>
  <div class="exp-foot reveal">
    <div><h3 class="list-title">{e(ex["sectors_title"])}</h3><ul class="chips">{sectors}</ul></div>
    <div><p class="note">{e(ex["note"])}</p>{arrow_link(ex["cases"], u(L, "/case-studies/"))}</div>
  </div>
</div></section>

<section class="speak">
  {photo(L, "speaking", "reveal")}
  <div class="speak-copy reveal">
    <p class="eyebrow">{e(sp["eyebrow"])}</p>
    <h2>{e(sp["title"])}</h2>
    <p>{e(sp["text"])}</p>
    <ul class="speak-formats">{formats}</ul>
    <h3 class="list-title">{e(sp["topics_title"])}</h3>
    <ol class="speak-topics">{topics}</ol>
    <div class="actions">{btn(sp["cta"], u(L, "/speaking/") + "#book", "gold", "home_speaker")}{arrow_link(sp["more"], u(L, "/speaking/"))}</div>
  </div>
</section>

<section class="section"><div class="wrap">
  {section_head(None, ins["title"], ins_intro or None)}
  {f'<ul class="insight-teasers">{teasers}</ul>' if teasers else ""}
  <div class="section-foot">{arrow_link(ins["cta"], u(L, "/insights/"))}</div>
</div></section>

{final_cta(L)}'''
    page(L, "/", L["home"]["title"], L["home"]["description"], body, body_cls="home")


def build_about(L):
    p = L["pages"]["about"]; b = L["brand"]
    pillars = "".join(f'<li class="reveal"><span class="num">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(L["pillars"], 1))
    more = "".join(f"<p>{e(x)}</p>" for x in p["more_text"])
    body = f'''{page_hero(p["eyebrow"], p["h1"], b["desc1"])}
<section class="section"><div class="wrap split">
  <div class="reveal"><p class="big">{e(b["desc2"])}</p><p class="statement-sign">{e(b["desc3"])}</p></div>
  <figure class="framed reveal"><img src="/assets/img/world-map.jpg" alt="" width="1024" height="543" loading="lazy"></figure>
</div></section>
<section class="section section-tint"><div class="wrap">
  {section_head(L["nav"]["about"], p["diff_title"])}
  <ul class="pillars">{pillars}</ul>
</div></section>
<section class="section"><div class="wrap split">
  {section_head(None, p["more_title"])}
  <div class="reveal">{more}<div class="actions">{btn(L["cta"]["explore"], u(L, "/expertise/"), "primary")}{arrow_link(L["nav"]["engagement"], u(L, "/engagement-models/"))}</div></div>
</div></section>
{approach_block(L, L["home"]["approach_eyebrow"], L["home"]["approach_title"])}
{final_cta(L)}'''
    page(L, "/about/", p["title"], p["description"], body)


def build_expertise(L):
    p = L["pages"]["expertise"]
    blocks = ""
    for i, d in enumerate(L["divisions"], 1):
        svc = "".join(f"<li>{e(s)}</li>" for s in d["services"])
        blocks += f'''<article class="division-block reveal" id="{d["slug"]}">
  <div class="db-head"><span class="num">{L["ui"]["division"]} {i:02d}</span><h2>{e(d["name"])}</h2><p class="tagline">{e(d["tagline"])}</p></div>
  <div class="db-body"><p>{e(d["intro"][0])}</p><ul class="service-list">{svc}</ul>{arrow_link(L["ui"]["view_division"], u(L, "/expertise/" + d["slug"] + "/"))}</div>
</article>'''
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"])}
<section class="section"><div class="wrap">{blocks}</div></section>
{approach_block(L, L["home"]["approach_eyebrow"], L["home"]["approach_title"])}
{final_cta(L)}'''
    page(L, "/expertise/", p["title"], p["description"], body)

    for i, d in enumerate(L["divisions"], 1):
        svc = "".join(f'<li><span class="num">{j:02d}</span>{e(s)}</li>' for j, s in enumerate(d["services"], 1))
        intro = "".join(f"<p>{e(x)}</p>" for x in d["intro"])
        others = "".join(f'<li><a href="{u(L, "/expertise/" + o["slug"] + "/")}"><span class="num">{k:02d}</span>{e(o["name"])}</a></li>'
                         for k, o in enumerate(L["divisions"], 1) if o["slug"] != d["slug"])
        if d["inquiry"] == "speaking":
            ctas = btn(L["cta"]["speaking"], u(L, "/speaking/") + "#book", "primary") + arrow_link(L["nav"]["speaking"], u(L, "/speaking/"))
        else:
            ctas = btn(L["cta"]["objectives"], contact_url(L, d["inquiry"]), "primary") + arrow_link(L["nav"]["engagement"], u(L, "/engagement-models/"))
        body = f'''{page_hero(f'{L["ui"]["division"]} {i:02d}', d["name"], d["tagline"], cls="division-hero", after=f'<span class="big-num" aria-hidden="true">{i:02d}</span>', photo_html=(f'<figure class="photo reveal"><img src="/assets/img/sara-gacevic-workshop-portrait.jpg" alt="{e(WORKSHOP_ALT[L["lang"]])}" loading="eager"></figure>' if d["slug"] == "executive-education" else ""))}
<section class="section"><div class="wrap split">
  <div class="reveal prose">{intro}<div class="actions">{ctas}</div></div>
  <div class="reveal"><h2 class="list-title">{e(L["ui"]["services"])}</h2><ol class="service-rows">{svc}</ol></div>
</div></section>
<section class="section section-tint"><div class="wrap">
  <h2 class="list-title reveal">{e(L["ui"]["all_divisions"])}</h2><ul class="other-divisions reveal">{others}</ul>
</div></section>
{final_cta(L)}'''
        title = f'{d["name"]} | NIKARA Advisory'
        desc = f'{d["tagline"]} ' + ", ".join(d["services"][:6]) + "."
        page(L, f'/expertise/{d["slug"]}/', title, desc, body)


def build_engagement(L):
    p = L["pages"]["engagement"]
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"])}
<section class="section"><div class="wrap">
  {model_cards(L, detailed=True)}
  <p class="pricing-note reveal">{e(p["pricing"])}</p>
</div></section>
{approach_block(L, L["home"]["approach_eyebrow"], L["home"]["approach_title"])}
{final_cta(L)}'''
    page(L, "/engagement-models/", p["title"], p["description"], body)


def build_partners(L):
    p = L["pages"]["partners"]
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"])}
<section class="section"><div class="wrap">{partner_grid(L)}</div></section>
<section class="section section-tint"><div class="wrap split">
  {industries_block(L)}
  <div class="reveal partner-cta"><h2>{e(L["cta"]["partner"])}</h2><p>{e(L["brand"]["desc3"])}</p>
  <div class="actions">{btn(L["cta"]["partner"], contact_url(L, "business-partnership"), "primary", "partners_become")}{arrow_link(L["nav"]["engagement"], u(L, "/engagement-models/"))}</div></div>
</div></section>
{final_cta(L)}'''
    page(L, "/partners/", p["title"], p["description"], body)


def build_founder(L):
    p = L["pages"]["founder"]; f = L["founder"]; c = L["cta"]
    bio = "".join(f"<p>{e(x)}</p>" for x in f["bio"])
    principles = "".join(f"<li>{e(x)}</li>" for x in f["principles"])
    areas = "".join(f"<li>{e(x)}</li>" for x in f["areas"])
    li_attrs = ' rel="noopener" target="_blank"' if SITE["linkedin"] else ""
    body = f'''<section class="founder-hero"><div class="wrap founder-grid">
  <figure class="photo large reveal"><img src="/assets/img/sara-gacevic-founder-page.jpg" alt="{e(f["name"])} — {e(f["role"])}" loading="eager"></figure>
  <div class="reveal">
    <p class="eyebrow">{e(p["eyebrow"])}</p>
    <h1>{e(f["name"])}</h1>
    <p class="role">{e(f["role"])}</p>
    <p class="positioning">{e(f["positioning"])}</p>
    <div class="actions stack">
      <a class="btn btn-primary" href="{linkedin_href(L)}"{li_attrs} data-track="founder_connect"><span>{e(c["connect_sara"])}</span></a>
      {btn(c["engagement_sara"], contact_url(L, "partnership"), "outline", "founder_engagement")}
      {btn(c["speaker_sara"], u(L, "/speaking/") + "#book", "outline", "founder_speaker")}
    </div>
  </div>
</div></section>
<section class="section"><div class="wrap split wide-left">
  <div class="prose reveal">{bio}</div>
  <aside class="founder-aside reveal">
    <h2 class="list-title">{e(f["principles_title"])}</h2><ul class="plain-list">{principles}</ul>
    <h2 class="list-title">{e(f["areas_title"])}</h2><ul class="plain-list">{areas}</ul>
    {f'<h2 class="list-title">{e(L["ui"]["email"])}</h2><p class="founder-mail"><a href="mailto:{SITE["founder_email"]}">{SITE["founder_email"]}</a></p>' if SITE["founder_email"] else ""}
  </aside>
</div></section>
{final_cta(L)}'''
    person = {"@context": "https://schema.org", "@type": "Person", "name": "Sara Gačević", "jobTitle": "Founder & Managing Director",
              "worksFor": {"@type": "Organization", "name": "NIKARA Advisory", "url": SITE["domain"] + "/"},
              "url": SITE["domain"] + u(L, "/founder/")}
    if SITE["linkedin"]:
        person["sameAs"] = [SITE["linkedin"]]
    page(L, "/founder/", p["title"], p["description"], body, jsonld=person)


def build_speaking(L):
    p = L["pages"]["speaking"]
    topics = "".join(f'<li class="reveal"><span class="num">{i:02d}</span>{e(t)}</li>' for i, t in enumerate(L["speaking_topics"], 1))
    formats = "".join(f"<li>{e(t)}</li>" for t in L["speaking_formats"])
    custom = "".join(f"<p>{e(x)}</p>" for x in p["custom_text"])
    extra = f'<div class="actions reveal">{btn(L["cta"]["speaking"], "#book", "light", "speaking_hero")}</div>'
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"], extra, cls="dark", photo_html=photo(L, "speaking", "reveal"))}
<section class="section"><div class="wrap">
  {section_head(None, p["topics_title"])}
  <ol class="topic-grid">{topics}</ol>
</div></section>
<section class="section section-tint"><div class="wrap">
  <div class="photo-pair reveal">
    <figure><img src="/assets/img/sara-gacevic-conference-screen.jpg" alt="{e(SCREEN_ALT[L["lang"]])}" loading="lazy" width="1085" height="1060"></figure>
    <figure><img src="/assets/img/sara-gacevic-panel.jpg" alt="{e(PANEL_ALT[L["lang"]])}" loading="lazy" width="1221" height="1288"></figure>
    <figure><img src="/assets/img/sara-gacevic-workshop.jpg" alt="{e(WORKSHOP_ALT[L["lang"]])}" loading="lazy" width="1536" height="1024"></figure>
  </div>
</div><div class="wrap split">
  <div class="reveal"><h2>{e(p["custom_title"])}</h2>{custom}</div>
  <div class="reveal"><h3 class="list-title">{e(p["formats_title"])}</h3><ul class="plain-list cols-2">{formats}</ul>
  <h3 class="list-title">{e(p["reach_title"])}</h3><p>{e(p["reach_text"])}</p></div>
</div></section>
<section class="section form-section" id="book"><div class="wrap split">
  <div class="section-head reveal"><p class="eyebrow">{e(L["cta"]["speaking"])}</p><h2>{e(p["form_title"])}</h2><p class="section-intro">{e(p["form_intro"])}</p></div>
  {speaking_form(L)}
</div></section>'''
    page(L, "/speaking/", p["title"], p["description"], body)


def build_insights(L):
    p = L["pages"]["insights"]
    lang_articles = [a for a in ARTICLES if a["lang"] == L["lang"]]
    chips = f'<li><button type="button" class="chip is-on" data-filter="all">{e(p["all"])}</button></li>' + "".join(
        f'<li><button type="button" class="chip" data-filter="{i}">{e(c)}</button></li>' for i, c in enumerate(L["insight_categories"]))
    if lang_articles:
        cards = ""
        for a in sorted(lang_articles, key=lambda x: x["date"], reverse=True):
            cards += f'''<article class="insight-card reveal" data-cat="{a["category"]}"><p class="meta">{e(L["insight_categories"][a["category"]])} · <time datetime="{a["date"]}">{a["date"]}</time></p>
<h2><a href="{u(L, "/insights/" + a["slug"] + "/")}">{e(a["title"])}</a></h2><p>{e(a["summary"])}</p>{arrow_link(p["read"], u(L, "/insights/" + a["slug"] + "/"))}</article>'''
            art_body = f'''{page_hero(L["insight_categories"][a["category"]], a["title"], a["summary"])}
<section class="section"><div class="wrap"><div class="prose article">{a["html"]}</div></div></section>{final_cta(L)}'''
            page(L, f'/insights/{a["slug"]}/', a["title"] + " | NIKARA Advisory", a["summary"], art_body)
        listing = f'<ul class="chips filter" aria-label="{e(p["eyebrow"])}">{chips}</ul><div class="insight-grid">{cards}</div>'
    else:
        cats = "".join(f"<li>{e(c)}</li>" for c in L["insight_categories"])
        follow = (f'<a class="btn btn-outline" href="{SITE["linkedin"]}" rel="noopener" target="_blank"><span>{e(p["follow"])}</span></a>'
                  if SITE["linkedin"] else "")
        listing = f'''<ul class="chips static">{cats}</ul>
<div class="empty reveal"><h2>{e(p["empty_title"])}</h2><p>{e(p["empty_text"])}</p>
<div class="actions">{follow}{arrow_link(p["cases_link"], u(L, "/case-studies/"))}</div></div>'''
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"])}
<section class="section"><div class="wrap">{listing}</div></section>
{final_cta(L)}'''
    page(L, "/insights/", p["title"], p["description"], body)


def build_cases(L):
    p = L["pages"]["cases"]
    cs = [c for c in CASE_STUDIES if c["lang"] == L["lang"]]
    if cs:
        inner = "".join(f'<article class="insight-card reveal"><p class="meta">{e(c["sector"])}</p><h2>{e(c["title"])}</h2><p>{e(c["summary"])}</p></article>' for c in cs)
        listing = f'<div class="insight-grid">{inner}</div>'
    else:
        listing = f'''<div class="empty reveal"><h2>{e(p["empty_title"])}</h2><p>{e(p["empty_text"])}</p>
<div class="actions">{btn(L["cta"]["objectives"], contact_url(L), "primary")}</div></div>'''
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"])}
<section class="section"><div class="wrap">{listing}</div></section>
{final_cta(L)}'''
    page(L, "/case-studies/", p["title"], p["description"], body)


def build_contact(L):
    p = L["pages"]["contact"]; ui = L["ui"]
    paths = ""
    for i, (k, t, d) in enumerate(L["pathways"], 1):
        href = (u(L, "/speaking/") + "#book") if k == "speaking" else f"?type={k}#inquiry"
        paths += f'<li class="reveal"><a href="{href}" data-type="{k}"><span class="num">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p><span class="d-arrow" aria-hidden="true">→</span></a></li>'
    wa = SITE["whatsapp"].replace("+", "")
    body = f'''{page_hero(p["eyebrow"], p["h1"], p["lead"])}
<section class="section"><div class="wrap">
  <h2 class="list-title reveal">{e(p["paths_title"])}</h2>
  <ul class="pathways">{paths}</ul>
</div></section>
<section class="section section-tint form-section" id="inquiry"><div class="wrap split">
  <div class="reveal">
    <div class="section-head"><p class="eyebrow">{e(L["cta"]["consult"])}</p><h2>{e(p["form_title"])}</h2></div>
    <div class="direct">
      <h3>{e(p["direct_title"])}</h3><p>{e(p["direct_text"])}</p>
      <ul class="contact-list">
        <li><span>{e(ui["email"])}</span>{email_link()}</li>
        <li><span>{e(ui["whatsapp"])}</span><a href="https://wa.me/{wa}" rel="noopener" target="_blank">{SITE["whatsapp"]}</a></li>
        <li id="wechat"><span>{e(ui["wechat"])}</span><img class="qr" src="/assets/wechat-qr.png" alt="WeChat QR code" width="627" height="659" loading="lazy"></li>
      </ul>
    </div>
  </div>
  {business_form(L)}
</div></section>'''
    page(L, "/contact/", p["title"], p["description"], body)


def build_privacy(L):
    p = L["pages"]["privacy"]
    secs = ""
    for t, paras in L["privacy"]:
        secs += f"<h2>{e(t)}</h2>" + "".join(f"<p>{e(x).replace('{email}', email_link())}</p>" for x in paras)
    body = f'''{page_hero(p["eyebrow"], p["h1"], L["privacy_updated"])}
<section class="section"><div class="wrap"><div class="prose legal">{secs}</div></div></section>'''
    page(L, "/privacy/", p["title"], p["description"], body)


def build_404():
    L = EN; p = L["pages"]["notfound"]; ps = SR["pages"]["notfound"]
    extra = (f'<div class="actions">{btn(L["ui"]["back_home"], "/", "primary")}{btn(L["nav"]["contact"], "/contact/", "outline")}</div>'
             f'<p class="note" lang="sr">{e(ps["h1"])} <a href="/sr/">{e(SR["ui"]["back_home"])}</a></p>')
    page(L, "/404/", p["title"], p["description"], page_hero("404", p["h1"], p["text"], extra), noindex=True, out=os.path.join(ROOT, "404.html"))


def build_static():
    cfg = {"email": SITE["email"], "formEndpoint": SITE["form_endpoint"], "analytics": {"provider": None, "id": ""}}
    os.makedirs(os.path.join(ROOT, "assets/js"), exist_ok=True)
    with open(os.path.join(ROOT, "assets/js/config.js"), "w") as f:
        f.write("/* Generated by _build/build.py — edit SITE there. */\n"
                "/* analytics: set provider/id only after approval; site.js forwards data-track clicks to window.dataLayer if present. */\n"
                f"window.NIKARA_CONFIG = {json.dumps(cfg, indent=2)};\n")
    paths = ["/", "/about/", "/expertise/"] + [f"/expertise/{d['slug']}/" for d in EN["divisions"]] + \
            ["/engagement-models/", "/partners/", "/founder/", "/speaking/", "/insights/", "/case-studies/", "/contact/", "/privacy/"] + \
            [f"/insights/{a['slug']}/" for a in ARTICLES if a["lang"] == "en"]
    urls = ""
    for p in paths:
        for L in LANGS:
            urls += (f"<url><loc>{SITE['domain']}{u(L, p)}</loc>"
                     f'<xhtml:link rel="alternate" hreflang="en" href="{SITE["domain"]}{u(EN, p)}"/>'
                     f'<xhtml:link rel="alternate" hreflang="sr" href="{SITE["domain"]}{u(SR, p)}"/></url>\n')
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE['domain']}/sitemap.xml\n")


if __name__ == "__main__":
    for L in LANGS:
        build_home(L); build_about(L); build_expertise(L); build_engagement(L); build_partners(L)
        build_founder(L); build_speaking(L); build_insights(L); build_cases(L); build_contact(L); build_privacy(L)
    build_404()
    build_static()
    if not SITE["email"]:
        print("WARNING: NIKARA_CONTACT_EMAIL not set — contact email shown as a placeholder.")
    print("Site built.")
