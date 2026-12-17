# Web-App Paper-Archiv – Betrieb

Suche und Volltextzugriff auf das Archiv `AssetManagement_Literatur`
(353 Papers, 16 Kategorien). Plan und Architektur: [PLAN.md](PLAN.md).

## Starten

```bash
# Backend + gebautes Frontend, ein Prozess:
cd web/backend && .venv/bin/uvicorn main:app --port 8000
# → http://localhost:8000

# Dev-Modus mit Hot-Reload (Frontend separat, proxyt /api):
cd web/frontend && npm run dev        # http://localhost:5173

# Frontend nach UI-Änderungen neu bauen (wird dann von FastAPI ausgeliefert):
cd web/frontend && npm run build
```

Erststart / neues System: `cd web/backend && python3 -m venv .venv &&
.venv/bin/pip install -r requirements.txt` sowie einmal `npm install` in
`web/frontend`.

## Stoppen

**Wichtig:** Im Normalbetrieb gibt es **kein separates Frontend-Prozess**.
Das gebaute Frontend (`web/frontend/dist`, reine HTML/JS-Dateien) wird vom
gleichen uvicorn-Prozess auf Port 8000 ausgeliefert wie die API. Ein Prozess
= die ganze App; Backend stoppen genügt also. Ein zweiter Prozess existiert
nur im Dev-Modus (`npm run dev`, Port 5173).

- **Vordergrund** (uvicorn läuft sichtbar im eigenen Terminal): `Strg+C`.
- **Hintergrund** (z. B. per `nohup` gestartet): Prozess über den Port beenden:

```bash
fuser -k 8000/tcp          # beendet, was Port 8000 hält

# sanftere Variante: erst PID ansehen, dann ordentlich herunterfahren
fuser -n tcp 8000          # zeigt die PID
kill <PID>                 # SIGTERM = sauberes Beenden

# Kontrolle, ob der Port frei ist:
ss -tlnp | grep :8000      # keine Ausgabe = Server aus
```

- **Nicht** `pkill -f "uvicorn main:app"` verwenden: Das Textmuster matcht auch
  die Kommandozeile der Shell, in der der Befehl getippt wird, und beendet sie
  mit. `fuser` geht über den Port und hat das Problem nicht.
- Dev-Modus: `npm run dev` ebenfalls mit `Strg+C` beenden (lief es im
  Hintergrund: `fuser -k 5173/tcp`).
- **Check, ob wirklich alles aus ist:** `ss -tlnp | grep -E ':(8000|5173)'`
  ohne Ausgabe → kein Prozess der App läuft mehr.

## Daten aktualisieren

```bash
# Index aus den Metadaten-CSVs neu bauen (SQLite + FTS5):
python3 scripts/build_web_index.py

# Abstracts für Papers ohne Abstract-Text nachziehen (nur offene Einträge):
python3 scripts/fetch_crossref_abstracts.py
python3 scripts/fetch_openalex_abstracts.py
```

## Ein neues Paper hinzufügen

**Empfohlen – Helferskript** (PDF ablegen, Metadaten, Prüfsumme, BibTeX und
Index in einem Schritt):

```bash
python3 scripts/add_paper.py /pfad/zum/paper.pdf --doi 10.xxxx/yyyy \
    --kategorie 03_Faktoren_Anomalien          # Kategorie weglassen → interaktiv
python3 scripts/add_paper.py paper.pdf --doi 10.xxxx/yyyy --dry-run   # Vorab-Check
```

Das Skript
- holt fehlende Metadaten (Titel, Autoren, Jahr, Journal, Seiten, Abstract)
  per DOI von Crossref,
- kopiert die PDF als `JAHR_Autor_Titelkurz.pdf` in die Kategorie
  (`--move` verschiebt stattdessen),
- schreibt `Metadaten.csv`, `Pruefsummen.sha256` und `Archiv.bib` des
  ActiveManagement-Teilarchivs fort,
- baut den Web-Index neu (das Paper ist sofort suchbar),
- lehnt Duplikate ab (DOI bereits im Index) und benennt Zielkollisionen.

Ohne DOI: Metadaten per `--titel`, `--autoren "A | B"`, `--jahr`, `--journal`
übergeben. Fehlende Abstracts danach mit den beiden Nachzug-Skripten holen.

**Manuell** (falls ohne Skript):
1. PDF nach `AssetManagement_Literatur/<Kategorie>/<Name>.pdf` legen
2. Zeile in `AssetManagement_Literatur/Archiv_Metadaten/ActiveManagement/Metadaten.csv`
   ergänzen (`Themencluster` = Kategoriename, `Dateipfad` = `Kategorie/Name.pdf`)
3. `python3 scripts/build_web_index.py` ausführen

## Struktur

```
web/
├── backend/          FastAPI (main.py, search.py), venv, requirements.txt
├── frontend/         Vite + Vue 3 (src/views: Suche, Detail, Merkliste)
├── data/             index.db (gebaut), Abstract-Caches (gebaut)
├── PLAN.md           Architektur & Layout-Vorgaben (SSRN-Vorbild)
└── README.md         dieses Dokument
```
