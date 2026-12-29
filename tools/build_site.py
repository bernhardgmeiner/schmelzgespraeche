# -*- coding: utf-8 -*-
import os, re, sys, html, json
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
from site_data import EVENTS, SCHULJAHRE, TEAM_AKTUELL, EHEMALIGE

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
os.makedirs(OUT + "/gespraeche", exist_ok=True)
E = {e["nr"]: e for e in EVENTS}
esc = html.escape
NEUESTES = E[max(E)]
KOMMEND = next((e for e in EVENTS if e.get("upcoming")), None)

FAVICON = "/bilder/favicon.png"
MARK = "/bilder/logo.png"

SITE = "https://schmelzgespraeche.at"

def img(e, w):
    """Plakate liegen in docs/plakate/ als <name>.jpg (1200 px), <name>-800.jpg und <name>-400.jpg."""
    if w > 800:
        return e["poster"]
    return e["poster"].replace(".jpg", "-400.jpg" if w <= 400 else "-800.jpg")

def og_img(e):
    return SITE + img(e, 1200)

# Übergang zwischen Plakat und Gesprächsseite (View Transitions, ohne Bibliothek).
# Nur das angeklickte Plakat bekommt den Namen „plakat“; auf der Gesprächsseite steht er im CSS.
# Muss im <head> stehen, weil pagereveal vor dem ersten Bild feuert. Ältere Browser ignorieren alles.
UEBERGANG = '''<script>(function(){
function finde(u){if(!u)return null;var p=new URL(u).pathname;if(p.indexOf("/gespraeche/")!==0)return null;
return [].slice.call(document.querySelectorAll(".next,.wall a,.tile")).filter(function(a){return a.pathname===p&&a.offsetParent}).map(function(a){return a.querySelector("img")})[0]||null}
function benenne(e,u){if(!e.viewTransition)return;var i=finde(u);if(!i)return;i.style.viewTransitionName="plakat";
var weg=function(){i.style.viewTransitionName=""};e.viewTransition.finished.then(weg,weg)}
addEventListener("pageswap",function(e){benenne(e,e.activation&&e.activation.entry&&e.activation.entry.url)});
addEventListener("pagereveal",function(e){var a=window.navigation&&navigation.activation;benenne(e,a&&a.from&&a.from.url)});
function lade(e){var a=e.target.closest&&e.target.closest(".next,.wall a,.tile"),i=a&&a.querySelector("img");
if(i&&!i.dataset.g){i.dataset.g=1;new Image().src=i.getAttribute("src").replace(/-\\d+\\.jpg$/,".jpg")}}
["pointerover","focusin","touchstart"].forEach(function(t){addEventListener(t,lade,{passive:true})})})();</script>
'''

def disp_name(e):
    return e["name"] + (f' („{e["alias"]}“)' if e.get("alias") else "")

def short_date(e):
    y, m, d = e["date"].split("-")
    return f"{int(d)}.{int(m)}.{y}"

def head(title, desc, path, og=None, url=None, ld=None):
    og = og or og_img(NEUESTES)
    adresse = f'<link rel="canonical" href="{SITE}{url}">\n<meta property="og:url" content="{SITE}{url}">\n' if url else ""
    daten = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n" if ld else ""
    return f'''<!doctype html>
<html lang="de-AT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{adresse}<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:type" content="website">
<meta property="og:locale" content="de_AT">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="/styles.css">
{UEBERGANG}{daten}</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt</a>
<header class="site"><div class="wrap">
<a class="brand" href="/"><img src="{MARK}" alt="" width="48" height="38">Schmelzgespräche</a>
<nav class="main" aria-label="Hauptnavigation">
<a href="/gespraeche.html"{' aria-current="page"' if path=="gespraeche" else ''}>Gespräche</a>
<a href="/ueber-uns.html"{' aria-current="page"' if path=="ueber" else ''}>Über uns</a>
<a href="/kontakt.html"{' aria-current="page"' if path=="kontakt" else ''}>Kontakt</a>
</nav>
</div></header>
<main id="inhalt">
'''

FOOT = '''</main>
<footer class="site"><div class="wrap cols">
<p class="f1"><strong>Schmelzgespräche</strong><br>Die Talkreihe des GRG 15 Auf der Schmelz, seit 2019</p>
<p class="f2">Auf der Schmelz 4, 1150 Wien<br><a href="mailto:schmelzgespraeche@schmelz.at">schmelzgespraeche@schmelz.at</a></p>
<p class="f3"><a href="https://www.instagram.com/schmelzgespraeche/">Instagram</a><br><a href="/kontakt.html">Kontakt</a> · <a href="/impressum.html">Impressum</a></p>
</div></footer>
<script>(function(){var t=document.querySelector("[data-until]");if(!t)return;if(Date.now()>Date.parse(t.getAttribute("data-until"))){document.querySelectorAll("[data-before]").forEach(function(e){e.hidden=true});document.querySelectorAll("[data-after]").forEach(function(e){e.hidden=false})}})();</script>
<script data-goatcounter="https://schmelzgespraeche.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
'''

def tile(e):
    return f'''<a class="tile" href="/gespraeche/{e["slug"]}.html">
<img src="{img(e,400)}" srcset="{img(e,400)} 400w, {img(e,800)} 800w" sizes="(max-width: 820px) 50vw, 25vw" alt="Plakat: {esc(e["name"])}, {short_date(e)}" width="400" height="400" loading="lazy">
<p class="no"><span>Nr. {e["nr"]:02d}</span> · {short_date(e)}</p>
<h3>{esc(e["name"])}</h3>
<p>{esc(e["short"])}</p>
</a>'''

def render_text(items):
    out = []
    for t in items:
        if isinstance(t, str):
            out.append(f"<p>{esc(t)}</p>")
        elif "h" in t:
            out.append(f"<h3>{esc(t['h'])}</h3>")
        elif "ul" in t:
            out.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in t["ul"]) + "</ul>")
        elif "sig" in t:
            out.append(f'<p class="sig">{esc(t["sig"])}</p>')
    return "\n".join(out)

def meta(e):
    rows = [("Datum", e["datum"])]
    if e.get("zeit"): rows.append(("Zeit", e["zeit"]))
    if e.get("ort"): rows.append(("Ort", e["ort"]))
    rows.append(("Publikum", e["publikum"]))
    if e.get("gaeste"): rows.append(("Gäste", e["gaeste"]))
    if e.get("team"): rows.append(("Moderation" if e["nr"] >= 6 else "Team", e["team"]))
    return '<dl class="meta">' + "".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in rows) + "</dl>"

# ---------- Startseite (Inhalt baut transform.js ein) ----------
index = head("Schmelzgespräche – die Talkreihe des GRG 15 Wien",
             "Seit 2019 holen Schüler:innen des GRG 15 Auf der Schmelz Gäste aus Politik, Journalismus und Kultur ins Atrium und stellen ihre Fragen.", "home", url="/")
index += FOOT
open(OUT + "/index.html", "w", encoding="utf-8").write(index)

# ---------- Archiv ----------
arch = head("Alle Gespräche – Schmelzgespräche", "Alle Schmelzgespräche am GRG 15 seit Oktober 2019: Gäste, Termine, Themen.", "gespraeche", url="/gespraeche.html")
# Gezählt werden nur Gespräche, die schon stattgefunden haben; am Tag des nächsten springt die Zahl per Skript um
n = len(EVENTS) - (1 if KOMMEND else 0)
REST = "Gespräche seit Oktober 2019, vom ersten Besuch von Armin Wolf bis heute."
if KOMMEND:
    lead = (f'<p class="lead" data-until="{KOMMEND["date"]}T12:00:00+01:00"><span data-before>{n} {REST} '
            f'Das nächste folgt am {KOMMEND["datum"].split(", ")[1]} mit {esc(KOMMEND["name"])}.</span>'
            f'<span data-after hidden>{n + 1} {REST}</span></p>')
else:
    lead = f'<p class="lead">{n} {REST}</p>'
arch += f'''<div class="wrap">
<section class="hero small">
<h1>Alle Gespräche</h1>
{lead}
</section>
'''
for sj, nrs in SCHULJAHRE:
    arch += f'''<section class="row">
<h2 class="label">Schuljahr {sj}</h2>
<div class="body"><div class="grid">
{"".join(tile(E[n]) for n in nrs)}
</div></div>
</section>
'''
arch += "</div>\n" + FOOT
open(OUT + "/gespraeche.html", "w", encoding="utf-8").write(arch)

# ---------- Gesprächsseiten ----------
def zeitpunkt(e):
    """Beginn und Ende nach ISO 8601; ohne genaue Uhrzeit nur das Datum."""
    def iso(t):
        h, m = (t.split(":") + ["00"])[:2]
        return datetime.fromisoformat(f'{e["date"]}T{int(h):02d}:{m}').replace(tzinfo=ZoneInfo("Europe/Vienna")).isoformat()
    m = re.fullmatch(r"(?:ab )?([\d:]+)(?:–([\d:]+))? Uhr", e.get("zeit") or "")
    if not m:
        return e["date"], None
    return iso(m[1]), iso(m[2]) if m[2] else None

def event_daten(e, desc):
    """Strukturierte Daten (schema.org/Event) für Suchmaschinen."""
    start, ende = zeitpunkt(e)
    if e.get("gaeste"):
        gaeste = re.sub(r" \([^)]*\)", "", e["gaeste"]).split(", ")
    else:
        gaeste = [e["name"]]
    schule = {"@type": "PostalAddress", "streetAddress": "Auf der Schmelz 4", "postalCode": "1150",
              "addressLocality": "Wien", "addressCountry": "AT"}
    d = {"@context": "https://schema.org", "@type": "Event",
         "name": f'Schmelzgespräch Nr. {e["nr"]}: {disp_name(e)}', "description": desc,
         "url": f'{SITE}/gespraeche/{e["slug"]}.html', "image": og_img(e), "startDate": start}
    if ende:
        d["endDate"] = ende
    d.update({"eventStatus": "https://schema.org/EventScheduled",
              "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
              "location": {"@type": "Place", "name": "GRG 15 Auf der Schmelz" + (f', {e["ort"]}' if e.get("ort") else ""), "address": schule},
              "audience": {"@type": "Audience", "audienceType": e["publikum"]},
              "performer": [{"@type": "Person", "name": g} for g in gaeste],
              "organizer": {"@type": "Organization", "name": "Schmelzgespräche, GRG 15 Auf der Schmelz", "url": SITE + "/"}})
    return d

for e in EVENTS:
    prev_e, next_e = E.get(e["nr"] - 1), E.get(e["nr"] + 1)
    desc = f'Schmelzgespräch Nr. {e["nr"]} am GRG 15: {disp_name(e)}, {e["datum"]}. {e["short"]}.'
    p = head(f'{disp_name(e)} – Schmelzgespräch Nr. {e["nr"]}', desc, "gespraeche", og=og_img(e),
             url=f'/gespraeche/{e["slug"]}.html', ld=event_daten(e, desc))
    badge = ""
    until = ""
    if e.get("upcoming"):
        until = f' data-until="{e["date"]}T12:00:00+01:00"'
        badge = '<p class="badge" data-before>Demnächst</p>'
    p += f'''<div class="wrap">
<p class="crumb label"><a href="/gespraeche.html">Gespräche</a> / Nr. {e["nr"]:02d}</p>
<article class="event"{until}>
<div class="ev-head">
<div class="info">
<p class="folio" aria-hidden="true">{e["nr"]:02d}</p>
{badge}
<h1>{esc(disp_name(e))}</h1>
<p class="sub">{esc(e["short"])}</p>
{meta(e)}
</div>
<figure class="poster"><img src="{img(e,900)}" alt="Plakat: {esc(e["name"])}, {short_date(e)}" width="900" height="900" fetchpriority="high" style="background:url({img(e,400)}) center/cover">{f'<figcaption>{esc(e["credit"])}</figcaption>' if e.get("credit") else ''}</figure>
</div>
<section class="row">
<h2 class="label">{"Vorschau" if e.get("upcoming") else "Rückblick"}</h2>
<div class="body text">
{render_text(e["text"])}
</div>
</section>
</article>
<nav class="pager" aria-label="Weitere Gespräche">
{f'<a class="prev" href="/gespraeche/{prev_e["slug"]}.html"><span class="label">← Nr. {prev_e["nr"]:02d}</span>{esc(prev_e["name"])}</a>' if prev_e else '<span></span>'}
{f'<a class="next" href="/gespraeche/{next_e["slug"]}.html"><span class="label">Nr. {next_e["nr"]:02d} →</span>{esc(next_e["name"])}</a>' if next_e else '<span></span>'}
</nav>
</div>
'''
    p += FOOT
    open(f'{OUT}/gespraeche/{e["slug"]}.html', "w", encoding="utf-8").write(p)

# ---------- Über uns ----------
ab = head("Über uns – Schmelzgespräche", "Wer hinter den Schmelzgesprächen am GRG 15 steht: die Idee, das Team, die Leitung.", "ueber", url="/ueber-uns.html")
ab += f'''<div class="wrap">
<section class="hero small">
<h1>Über uns</h1>
<p class="lead">Die Schmelzgespräche sind eine Talkreihe, die Schüler:innen am GRG 15 Auf der Schmelz selbst veranstalten. Seit Oktober 2019 kommen Menschen an die Schule, die etwas zu erzählen haben.</p>
</section>
<section class="row">
<h2 class="label">Die Idee</h2>
<div class="body text">
<p>Jugendliche treffen Menschen aus Politik, Journalismus, Kultur und Wissenschaft, mit denen sie im Alltag kaum in Kontakt kommen. Sie lernen aus deren Biografien, hören andere Blickwinkel und fragen bei echten Expert:innen nach.</p>
<p>Die Fragen kommen aus dem Unterricht. Die Klassen bereiten sich auf jeden Gast vor, das Team wählt aus und moderiert. Vor Wahlen laden wir Vertreter:innen aller im jeweiligen Parlament oder Gemeinderat vertretenen Parteien zur Elefantenrunde ein.</p>
</div>
</section>
<section class="row">
<h2 class="label">Team</h2>
<div class="body">
<ul class="names">{"".join(f"<li>{esc(n)}</li>" for n in TEAM_AKTUELL)}</ul>
<p class="muted">Das Team organisiert, recherchiert, bereitet Fragen vor und moderiert.</p>
</div>
</section>
<section class="row">
<h2 class="label">Leitung</h2>
<div class="body text">
<p><strong>Bernhard Gmeiner</strong> unterrichtet am GRG 15 Englisch sowie Geographie und wirtschaftliche Bildung. Er hat die Schmelzgespräche 2019 gegründet und leitet sie seither. <a href="https://bernhardgmeiner.com">bernhardgmeiner.com</a></p>
</div>
</section>
<section class="row">
<h2 class="label">Ehemalige</h2>
<div class="body">
<dl class="meta alumni">{"".join(f"<dt>{esc(y)}</dt><dd>{esc(n)}</dd>" for y, n in EHEMALIGE)}</dl>
</div>
</section>
<section class="row">
<h2 class="label">Danke</h2>
<div class="body text">
<p>An die Klassenvorstände und Lehrer:innen, die jedes Gespräch im Unterricht vorbereiten. An Rahmi Özaltin für Administration und Technik, an das Technik-Team der Schüler:innen, an unsere Schulwart:innen und das Reinigungsteam. Und an alle Gäste, die zu uns gekommen sind.</p>
</div>
</section>
<section class="row">
<h2 class="label">Presse</h2>
<div class="body text">
<p>FALTER.morgen, 13. Mai 2024: „Der Vorreiter“, ein Porträt über die Schmelzgespräche anlässlich der Elefantenrunde zur EU-Wahl. <a href="https://www.falter.at/morgen/20240513/oesterreichs-superreiche-steuerflucht-finanzamt-firmengeflecht-hnwi">Zum Artikel</a></p>
</div>
</section>
</div>
'''
ab += FOOT
open(OUT + "/ueber-uns.html", "w", encoding="utf-8").write(ab)

# ---------- Kontakt ----------
ko = head("Kontakt – Schmelzgespräche", "So erreichen Sie die Schmelzgespräche am GRG 15 Auf der Schmelz in Wien.", "kontakt", url="/kontakt.html")
ko += '''<div class="wrap">
<section class="hero small">
<h1>Kontakt</h1>
<p class="lead">Für Gäste, Presse und die Schulgemeinschaft.</p>
</section>
<section class="row">
<h2 class="label">E-Mail</h2>
<div class="body"><p class="big-link"><a href="mailto:schmelzgespraeche@schmelz.at">schmelzgespraeche@schmelz.at</a></p></div>
</section>
<section class="row">
<h2 class="label">Telefon</h2>
<div class="body"><p class="big-link"><a href="tel:+431982035121">+43 1 982 03 51-21</a></p></div>
</section>
<section class="row">
<h2 class="label">Adresse</h2>
<div class="body text"><p>GRG 15 Auf der Schmelz<br>Auf der Schmelz 4<br>1150 Wien</p><p><a href="https://www.schmelz.at">schmelz.at</a></p></div>
</section>
<section class="row">
<h2 class="label">Instagram</h2>
<div class="body"><p class="big-link"><a href="https://www.instagram.com/schmelzgespraeche/">@schmelzgespraeche</a></p></div>
</section>
</div>
'''
ko += FOOT
open(OUT + "/kontakt.html", "w", encoding="utf-8").write(ko)

# ---------- Impressum ----------
im = head("Impressum – Schmelzgespräche", "Impressum und Datenschutzhinweise der Schmelzgespräche-Website.", "impressum", url="/impressum.html")
im += '''<div class="wrap">
<section class="hero small">
<h1>Impressum</h1>
</section>
<section class="row">
<h2 class="label">Medieninhaber und verantwortlich für den Inhalt</h2>
<div class="body text"><p>Bernhard Gmeiner<br>GRG 15 Auf der Schmelz<br>Auf der Schmelz 4, 1150 Wien<br>Tel. <a href="tel:+431982035121">+43 1 982 03 51-21</a><br><a href="mailto:bernhard.gmeiner@schmelz.at">bernhard.gmeiner@schmelz.at</a></p></div>
</section>
<section class="row">
<h2 class="label">Bildrechte</h2>
<div class="body text"><p>Plakate: Schmelzgespräche-Team. Die Rechte an den Porträtfotos auf den Plakaten liegen bei den jeweiligen Fotograf:innen; soweit bekannt, sind sie auf der Seite des Gesprächs genannt.</p></div>
</section>
<section class="row">
<h2 class="label">Datenschutz</h2>
<div class="body text"><p>Diese Website wird über GitHub Pages (GitHub Inc.) ausgeliefert. GitHub speichert beim Aufruf aus Sicherheitsgründen die IP-Adresse der Besucher:innen. Die Website setzt keine Cookies und nutzt keine Werbedienste. Besuche zählen wir mit GoatCounter (goatcounter.com): Dabei werden keine Cookies gesetzt und keine IP-Adressen gespeichert, gespeichert werden nur zusammengefasste Zahlen wie Seitenaufrufe, verweisende Seite, Land und Bildschirmgröße. Wenn Sie uns per E-Mail schreiben, verwenden wir Ihre Angaben nur, um Ihre Anfrage zu beantworten.</p></div>
</section>
</div>
'''
im += FOOT
open(OUT + "/impressum.html", "w", encoding="utf-8").write(im)
# ---------- 404 ----------
nf = head("Seite nicht gefunden – Schmelzgespräche", "Diese Seite gibt es auf schmelzgespraeche.at nicht.", "404")
nf += '''<div class="wrap">
<section class="hero small">
<h1>Diese Seite gibt es nicht.</h1>
<p class="lead">Die Adresse stimmt nicht, oder die Seite ist beim Umzug der Website verloren gegangen.</p>
</section>
<section class="row">
<h2 class="label">Weiter</h2>
<div class="body"><p class="big-link"><a href="/">Zur Startseite</a></p><p class="big-link"><a href="/gespraeche.html">Alle Gespräche seit 2019</a></p></div>
</section>
</div>
'''
nf += FOOT
open(OUT + "/404.html", "w", encoding="utf-8").write(nf)

# ---------- Weiterleitungen von Adressen der alten Wix-Seite ----------
REDIRECTS = {
    "bio": "/ueber-uns.html",
    "website-für-skiresort": "/gespraeche/armin-wolf-2019.html",
    "kopie-von-01-wolf": "/gespraeche/josef-dollinger.html",
    "kopie-von-02-dollinger": "/gespraeche/manuel-rubey.html",
    "kopie-von-03-rubey": "/gespraeche/alma-zadic.html",
    "kopie-von-04-zadic": "/gespraeche/andreas-sator.html",
    "kopie-von-05-sator": "/gespraeche/barbara-blaha.html",
    "kopie-von-06-blaha": "/gespraeche/toxische-pommes.html",
    "kopie-von-07-toxische-pommes": "/gespraeche/armin-wolf-2023.html",
    "kopie-von-08-wolf": "/gespraeche/leonore-gewessler.html",
    "kopie-von-09-gewessler": "/gespraeche/elefantenrunde-eu-wahl-2024.html",
    "veit": "/gespraeche/hannelore-veit.html",
    "kopie-von-11-veit": "/gespraeche/elefantenrunde-wien-wahl-2025.html",
    "krell": "/gespraeche/checker-tobi.html",
    "kopie-von-13-krell": "/gespraeche/christoph-wiederkehr.html",
    "kopie-von-14-wiederkehr": "/gespraeche/natascha-fuerst.html",
}
for old, target in REDIRECTS.items():
    open(f"{OUT}/{old}.html", "w", encoding="utf-8").write(f'''<!doctype html>
<html lang="de-AT">
<head>
<meta charset="utf-8">
<title>Weiterleitung – Schmelzgespräche</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://schmelzgespraeche.at{target}">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p>Diese Seite ist umgezogen: <a href="{target}">weiter</a></p>
</body>
</html>
''')

# ---------- Für Suchmaschinen ----------
SEITEN = ["/", "/gespraeche.html"] + [f'/gespraeche/{e["slug"]}.html' for e in reversed(EVENTS)] + ["/ueber-uns.html", "/kontakt.html", "/impressum.html"]
open(OUT + "/sitemap.xml", "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in SEITEN) + "</urlset>\n")
open(OUT + "/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

# ---------- GitHub Pages ----------
open(OUT + "/CNAME", "w").write("schmelzgespraeche.at")
open(OUT + "/.nojekyll", "w").write("")
print("built", len(os.listdir(OUT + "/gespraeche")), "event pages")
