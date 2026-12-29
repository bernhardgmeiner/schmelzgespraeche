# Schmelzgespräche – Website

Website der Schmelzgespräche, der Talkreihe des GRG 15 Auf der Schmelz in Wien: https://schmelzgespraeche.at

Die Seite besteht nur aus statischen HTML-Dateien und wird über GitHub Pages aus dem Ordner `docs/` ausgeliefert.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `docs/` | die fertige Website (Startseite mit Plakatwand, Archiv, 17 Gesprächsseiten mit Fotos, Über uns, Kontakt, Impressum, 404-Seite, Weiterleitungen von Adressen der alten Wix-Seite) |
| `docs/plakate/` | alle Plakate, je Gespräch drei Größen: `<name>.jpg` (1200 px), `<name>-800.jpg` und `<name>-400.jpg` |
| `docs/fotos/` | Fotos je Gespräch: `NN.jpg` (groß) und `NN-k.jpg` (Vorschau, höchstens 440 px hoch) |
| `docs/bilder/` | Logo und Favicon |
| `docs/fonts/` | Schibsted Grotesk, selbst gehostet (SIL Open Font License, siehe `OFL.txt`) |
| `tools/site_data.py` | alle Inhalte: Gespräche, Texte, Team |
| `tools/sitedata.json` | Plakate und Fotos je Gespräch (Pfade, Seitenverhältnis, Fotonachweis) |
| `tools/build_site.py` | erzeugt die HTML-Seiten in `docs/` |
| `tools/transform.js` | baut Plakatwand, Fotogalerien samt Großansicht und die zugehörigen CSS-Regeln ein |

## Neu bauen

```
python3 tools/build_site.py
node tools/apply.js
```

`docs/styles.css` ist die Hauptdatei für das Aussehen; `apply.js` hängt die Regeln für Plakatwand und Galerien jedes Mal frisch an.

`build_site.py` erzeugt auch `sitemap.xml`, `robots.txt` und die Veranstaltungsdaten für Suchmaschinen (schema.org/Event).

## Wichtig

Seit 29.12.2026 liegen alle Plakate und Fotos in diesem Repository; die Website lädt nichts mehr von Wix.

Das kommende Gespräch (`upcoming=True` in `site_data.py`, `"up":true` in `sitedata.json`) steht oben auf der Startseite. Nach dem Termin rückt es von selbst in die Plakatwand, und die Zahl der Gespräche im Archiv zählt mit.
