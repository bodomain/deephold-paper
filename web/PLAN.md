# Plan: Web-App für das Paper-Archiv (AssetManagement_Literatur)

Status: geplant · 17.12.2026
Ziel: Suchmaske über alle 353 archivierten Papers; Klick auf einen Titel zeigt
Detailansicht mit Abstract etc.; PDF im Browser anzeigen und herunterladen.
Lokal lauffähig, später online stellbar, für Erweiterungen ausgelegt
(gemeinsame Backend-/Frontend-Struktur).

## 1. Architektur

```
┌─────────────────────────┐        ┌──────────────────────────────┐
│  Frontend (SPA)         │  HTTP  │  Backend (FastAPI, Python)   │
│  Vite + Vue 3           │ ─────► │  - REST-API /api/papers      │
│  - Suchmaske, Filter    │  JSON  │  - SQLite-Suche (FTS5)       │
│  - Ergebnisliste        │        │  - PDF-Auslieferung          │
│  - Detailansicht        │        │  - später: Auth, Export …    │
└─────────────────────────┘        └──────────────┬───────────────┘
                                                   │ liest
                                        ┌──────────▼───────────┐
                                        │  data/index.db       │
                                        │  (aus Metadaten-CSVs │
                                        │  + Crossref gebaut)  │
                                        └──────────────────────┘
```

- **Backend: FastAPI** (Python — passt zur vorhandenen Skript-Basis).
  OpenAPI-Doku automatisch, async, klein, später mit Auth/Limits erweiterbar.
- **Frontend: Vite + Vue 3** (SPA). Sauberes REST-API-Contract, sodass das
  Frontend jederzeit ersetzbar/erweiterbar ist. Kein schweres Framework nötig.
- **Datenhaltung: SQLite** mit **FTS5**-Volltextindex (Python-Standardbibliothek,
  keine Server-Abhängigkeit; reicht für tausende Papers problemlos).

## 2. Datenbasis und Index-Bau

Neues Skript `scripts/build_web_index.py` — vereinigt die drei Quellen:

| Quelle | Papers | Besonderheit |
| --- | ---: | --- |
| `Archiv_Metadaten/ActiveManagement/Metadaten.csv` | 138 | deutsche Abstracts vorhanden, Themencluster-Tags |
| `Archiv_Metadaten/AssetPricing/Metadaten.csv` | 107 | Lehrbuch-Referenzen, Buchquelle (Cochrane/Leroy-Winter) |
| `Recherche/Asset_Pricing/Volltext_Protokoll.csv` + `Referenzarbeiten_Metadaten.csv` | 108 | Assetklassen-Tags, SHA256, Recherchequellen |

Zielschema `papers` (ein Datensatz je PDF, insgesamt 353):

- `id`, `doi`, `titel`, `autoren` (JSON-Liste), `jahr`, `journal`
- `band`, `heft`, `seiten`
- `kategorie` (eine der 16 Kategorien), `themenschlagworte`, `assetklassen`
- `abstract`, `abstract_quelle` (Redaktion/Crossref), `abstract_status`
- `dateipfad` (relativ zum Archiv-Root), `sha256`, `fassung`, `quelle_archiv`
- Validierung: jede `dateipfad`-Angabe muss existieren; Count == 353;
  Dedup über DOI/SHA256.

**Abstract-Nachzug** (zweistufig, Skripte vorhanden und bereits gelaufen):
1. `scripts/fetch_crossref_abstracts.py` — Crossref-API, publisher-deposited
   Abstracts, Cache unter `web/data/crossref_abstract_cache/` → +59
2. `scripts/fetch_openalex_abstracts.py` — OpenAlex als zweite Stufe
   (invertierter Index wird zurückgebaut), Cache unter
   `web/data/openalex_abstract_cache/` → +54

Endstand 17.12.2026: **250 von 353 Papers mit Abstract-Text**; die 103 ohne
sind überwiegend Publikationen der Prä-Abstract-Ära (1950er–1980er), für die
auch Crossref/OpenAlex keine Abstracts führen. Die Detailansicht zeigt dann
einen Hinweis „Kein Abstract verfügbar" plus Schlagworte/Kategorien.

## 3. API-Contract (Backend)

```
GET /api/papers
    ?q=                Volltextsuche (FTS5: Titel, Autoren, Journal, Abstract)
    &kategorie=        z.B. 03_Faktoren_Anomalien
    &jahr_von=&jahr_bis=
    &journal=          exakter Match
    &assetklasse=      z.B. Anleihen_Kredit
    &sort=relevanz|jahr|titel
    &page=&page_size=
    →  { total, seiten, treffer: [ {id, titel, autoren_kurz, jahr, journal,
         kategorie, hat_abstract} ] }

GET /api/papers/{id}
    →  vollständiger Datensatz inkl. Abstract, DOI-Link, Metadaten

GET /api/papers/{id}/pdf          Content-Disposition: inline  → Browser-Viewer
GET /api/papers/{id}/pdf?dl=1     Content-Disposition: attachment → Download

GET /api/facetten                 Kategorien/Journals/Jahre mit Zählern
GET /api/stats                    Bestandsstatistik (für Startseite)
```

PDFs werden **nur über das Backend** ausgeliefert (keine direkten Dateipfade
nach außen): verbirgt die Ordnerstruktur, erlaubt später Auth,
Rate-Limiting oder водerprovider-Wechsel.

## 4. Frontend

**Suchmaske (Startseite, Layout nach SSRN-„Advanced-Search"-Vorbild)**
- Kopfzeile „Erweiterte Suche": Label „Suchbegriff(e)" + breites Eingabefeld
  + blauer Such-Button rechts daneben
- Scope-Radios unter dem Suchfeld:
  - „Nur Titel"
  - „Titel, Abstract & Schlagworte" (Vorauswahl)
  - Volltext-Option entfällt zunächst (kein PDF-Volltextindex); spätere
    Nachrüstung über PDF-Textextraktion möglich
- rechts daneben: Radio „Fuzzy-Suche" (Vorauswahl, mit Hilfe-Icon) /
  „Boolesche Suche" (AND/OR/NOT wird direkt auf FTS5 abgebildet)
- eigene Zeile „Autor:innen" (Eingabefeld, Match auf Autorenfeld)
- eigene Zeile „Zeitraum" (Dropdown: Alle Jahre / Jahrzehnte / von–bis)
- zusätzliche Zeile „Kategorie" (Dropdown der 16 Kategorien) — bewusste
  Ergänzung über das SSRN-Vorbild hinaus, da Kernstruktur unseres Archivs
- Trennlinie; links „Sortierung" (Relevanz / Jahr / Titel), rechts Pagination
  (Seiten à 50 Treffer wie im Vorbild)
- Zeile „Zeige Treffer 1 bis 50 von N"
- Trefferliste, je Eintrag wie im Vorbild:
  - Dokument-Icon + blauer Titel-Link, Suchbegriffe farblich hervorgehoben
  - Meta-Zeile: Seiten · Jahr · Journal
  - Autoren als Links; anstelle der Affiliation: Kategorie-Badge
  - Abstract-Auszug als 2–3 eingerückte Zitatzeilen mit Highlighting
  - Schlagwort-Zeile
  - rechte Spalte analog „Downloads": Zähler für PDF-Abrufe aus dem Archiv
    (Backend zählt Auslieferungen mit) — plus Fassung/Badge „PDF vorhanden"

**Detailansicht** (Klick auf Titel — eigenes Layout nach SSRN-Vorbild, Mockup 17.12.2026)
- **Aktionsleiste oben** (wie Mockup):
  - Button „PDF herunterladen" (gefüllt, mit PDF-Icon) → `/api/papers/{id}/pdf?dl=1`
  - Button „PDF im Browser öffnen" (Outline) → Viewer-Seite/Overlay mit
    `/api/papers/{id}/pdf` (nativer Browser-Viewer, PDF.js nur als Fallback)
  - rechts: Stern „Zur Merkliste hinzufügen" (lokal gespeichert, z.B.
    localStorage — entspricht „Add Paper to My Library")
- **Metadaten-Block** (Karte): Titel (Serifenschrift), Meta-Zeile
  „{Seiten} Seiten · {Jahr} · {Journal}", Autoren als Links,
  Kategorien-/Assetklassen-Badges, Fassung
- **Abstract**-Absatz (Quellenangabe Redaktion vs. Crossref klein darunter)
- **Keywords/Schlagworte**-Zeile (Themenschlagworte aus den Metadaten)
- **Lizenz-/Fassungshinweis** (wie „License Information": Fassung + Hinweis,
  dass Volltexte nur für eigene wissenschaftliche Nutzung abgerufen wurden)
- **Suggested Citation**: automatisch generierte Zitation in Rahmen-Box
  (Autor:innen, Titel, Journal, Jahr, Band/Heft/Seiten, DOI-Link)
- Deep-Link zur Detailansicht (`/paper/{id}`), damit Treffer teilbar sind
- Nicht übernommen aus dem Mockup: „Show Contact Information" (keine Daten),
  Affiliation (nicht in unseren Metadaten vorhanden)

**Browse ohne Suche**: Kategorie-Navigation (alle 16, mit Zähler) als
Seitenleiste; Startseite zeigt Statistik (353 Papers, 16 Kategorien …).

## 5. Projektstruktur

```
web/
├── backend/
│   ├── main.py              FastAPI-App, Routen
│   ├── search.py            FTS5-Abfragen, Filter
│   └── requirements.txt     fastapi, uvicorn
├── frontend/                Vite + Vue 3
│   ├── src/
│   │   ├── views/Search.vue, PaperDetail.vue
│   │   ├── components/ResultRow.vue, FilterBar.vue, PdfViewer.vue
│   │   └── api.js
│   └── package.json
├── data/
│   └── index.db             gebaut, nicht eingecheckt (Script)
└── PLAN.md                  dieses Dokument
```

Lauf lokal: `uvicorn` + `vite dev` (bzw. später: gebautes Frontend wird von
FastAPI als statische Dateien ausgeliefert → **ein** Prozess, ein Port).

## 6. Umsetzungsschritte (Reihenfolge)

1. **Index-Bau**: `scripts/build_web_index.py` → SQLite + FTS5,
   Validierung (353 Treffer, jede PDF existiert, keine Duplikate)
   ✅ erledigt 17.12.2026
2. **Abstract-Nachzug**: Crossref (+59) und OpenAlex (+54) → 250/353 mit
   Abstract ✅ erledigt 17.12.2026
3. **Backend**: FastAPI-Routen laut Contract (§3), PDF-Streaming mit
   `Content-Disposition`, Download-Zähler, Autorenfilter, liefert zudem das
   gebaute Frontend aus (Single-Process-Betrieb) ✅ erledigt 17.12.2026
4. **Frontend Grundgerüst**: Suchmaske im SSRN-Stil (Scope-, Fuzzy/Boolesch-
   Radios, Autoren-, Zeitraum-, Kategorie-Filter, Sortierung, Pagination,
   Treffer-Highlighting, Abstract-Auszüge, Download-Spalte)
   ✅ erledigt 17.12.2026
5. **Detailansicht**: Aktionsleiste (PDF herunterladen / im Browser öffnen /
   Merkliste-Stern), Metadatenkarte, Abstract, Schlagworte, Zitiervorschlag,
   DOI/SHA256-Fussnote; dazu Merklisten-Ansicht ✅ erledigt 17.12.2026
6. **Feinschliff**: offen — z. B. Journal-Typeahead, Tastaturnavigation
   (↑/↓, Enter), Lade-Skeletons, Treffer-Highlight auch in Autorenzeile,
   PDF-Volltextsuche (Option), Docker/Proxy für Online-Betrieb

Jeder Schritt ist unabhängig testbar (Backend curl/OpenAPI, Frontend gegen
laufendes Backend).

## 7. Später online stellen

- gebautes Frontend (`vite build`) in FastAPI einbinden → ein Prozess
- Reverse Proxy (Caddy/nginx) mit HTTPS
- optional Docker; optional einfache Auth, falls lizenzierte PDFs nicht
  öffentlich zugänglich sein dürfen (FernUni-Lizenzbedingung beachten!)

## 8. Offene Punkte

- **Suchmasken-Mockup**: Nur das Detailseiten-Mockup liegt vor (SSRN-Stil,
  oben beschrieben). Der erste Screenshot (Suchmaske) konnte beim ersten
  Versuch nicht gelesen werden und wurde noch nicht erneut gesendet — bitte
  als Anhang nachreichen. Die Suchmasken-Features in §4 sind daher ein
  Vorschlag, kein Mockup-Nachbau.
- Journal-Filter: Liste ist lang (100+ Journals) — Typeahead empfohlen.
- Sprache der Oberfläche: Deutsch (wie die Metadaten) — bestätigen.
