#!/usr/bin/env python3
"""Fuegt ein neues Paper zum Archiv und zum Web-Index hinzu.

Ablauf:
  1. PDF pruefen (SHA256), Zielname aus Jahr/Autor/Titel ableiten
  2. Fehlende Metadaten per DOI von Crossref holen (Titel, Autoren, Jahr,
     Journal, Band/Heft/Seiten, Abstract)
  3. PDF in die gewaehlte Kategorie kopieren (oder mit --move verschieben)
  4. Metadaten.csv, Pruefsummen.sha256 und Archiv.bib des ActiveManagement-
     Teilarchivs fortschreiben
  5. Web-Index (web/data/index.db) neu bauen

Beispiele:
  python3 scripts/add_paper.py /pfad/zum/paper.pdf --doi 10.1234/abc \\
      --kategorie 03_Faktoren_Anomalien
  python3 scripts/add_paper.py paper.pdf --doi 10.1234/abc   # Kategorie interaktiv
  python3 scripts/add_paper.py paper.pdf --titel "..." --autoren "A | B" \\
      --jahr 2024 --kategorie 16_ML_AI_Portfolio --dry-run

Hinweis: Abstracts, die Crossref nicht liefert, danach mit
  python3 scripts/fetch_crossref_abstracts.py && python3 scripts/fetch_openalex_abstracts.py
nachziehen (beide arbeiten nur die noch leeren Eintraege ab).
"""

import argparse
import csv
import html
import json
import re
import shutil
import sqlite3
import sys
import urllib.request
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import build_web_index  # noqa: E402  (fuer den Index-Rebuild)

ROOT = Path(__file__).resolve().parents[1]
ARCHIV = ROOT / "AssetManagement_Literatur"
META_CSV = ARCHIV / "Archiv_Metadaten" / "ActiveManagement" / "Metadaten.csv"
PRUEF = ARCHIV / "Archiv_Metadaten" / "ActiveManagement" / "Pruefsummen.sha256"
BIB = ARCHIV / "Archiv_Metadaten" / "ActiveManagement" / "Archiv.bib"
DB_PFAD = ROOT / "web" / "data" / "index.db"

KATEGORIEN = [
    "01_Theorie_SDF", "02_EquityPremium_Risikopraemien", "03_Faktoren_Anomalien",
    "04_Zins_TermStructure_Anleihen", "05_Marktfrictions_Heterogen",
    "06_Anlagestrategien_Momentum_Carry", "07_Bewertung_Investition_Immobilien",
    "08_Methodik_Oekonometrie", "09_Fonds_Skill_Timing_Alpha",
    "10_PerformanceEvaluation_Attribution", "11_FundFlows_Anlegerverhalten",
    "12_Behavioral_Biases_Sentiment", "13_FixedIncome_Fonds_Liquiditaet",
    "14_HedgeFunds_PrivateEquity_Alternative", "15_ESG_ActiveOwnership",
    "16_ML_AI_Portfolio",
]

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.request.quote(doi, safe="")
    req = urllib.request.Request(
        url, headers={"User-Agent": "paper-database-add/1.0 (mailto:paper-database@localhost)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8")).get("message", {})


def abstract_text(roh):
    if not roh:
        return ""
    t = WS_RE.sub(" ", TAG_RE.sub(" ", roh)).strip()
    return html.unescape(t)


def slug(text, laenge=40):
    s = re.sub(r"[^A-Za-z0-9]+", "_", text or "").strip("_")
    return s[:laenge].rstrip("_") or "Paper"


def kategoriewahl():
    print("Verfuegbare Kategorien:")
    for i, k in enumerate(KATEGORIEN, 1):
        print(f"  {i:2d}  {k}")
    while True:
        eingabe = input("Nummer waehlen: ").strip()
        if eingabe.isdigit() and 1 <= int(eingabe) <= len(KATEGORIEN):
            return KATEGORIEN[int(eingabe) - 1]


def main():
    ap = argparse.ArgumentParser(description="Paper zum Archiv + Web-Index hinzufuegen")
    ap.add_argument("pdf", help="Pfad zur PDF-Datei")
    ap.add_argument("--doi", default="")
    ap.add_argument("--kategorie", choices=KATEGORIEN)
    ap.add_argument("--titel", default="")
    ap.add_argument("--autoren", default="", help="mehrere Autoren mit ' | ' trennen")
    ap.add_argument("--jahr", type=int, default=0)
    ap.add_argument("--journal", default="")
    ap.add_argument("--seiten", default="")
    ap.add_argument("--assetklassen", default="")
    ap.add_argument("--fassung", default="")
    ap.add_argument("--move", action="store_true", help="PDF verschieben statt kopieren")
    ap.add_argument("--dry-run", action="store_true", help="nur anzeigen, nichts schreiben")
    args = ap.parse_args()

    quelle_pdf = Path(args.pdf).expanduser()
    if not quelle_pdf.is_file():
        sys.exit(f"PDF nicht gefunden: {quelle_pdf}")
    import hashlib
    sha = hashlib.sha256(quelle_pdf.read_bytes()).hexdigest()

    # ---- Metadaten: Angaben + Crossref -----------------------------------
    meta = {
        "titel": args.titel.strip(),
        "autoren": [a.strip() for a in args.autoren.split("|") if a.strip()],
        "jahr": args.jahr or None,
        "journal": args.journal.strip(),
        "seiten": args.seiten.strip(),
        "abstract": "",
        "abstractquelle": "",
        "metadatenquelle": "manuell",
    }
    if args.doi:
        try:
            msg = crossref(args.doi)
        except Exception as e:  # noqa: BLE001
            print(f"WARNUNG: Crossref-Abruf fehlgeschlagen ({e})")
            msg = {}
        if msg:
            meta["metadatenquelle"] = "Crossref"
            meta["titel"] = meta["titel"] or (msg.get("title") or [""])[0]
            if not meta["autoren"]:
                meta["autoren"] = [
                    " ".join(x for x in (a.get("given", ""), a.get("family", "")) if x).strip()
                    for a in msg.get("author", [])]
            if not meta["jahr"]:
                for f in ("published-print", "published-online", "issued"):
                    teile = (msg.get(f) or {}).get("date-parts") or []
                    if teile and teile[0]:
                        meta["jahr"] = teile[0][0]
                        break
            meta["journal"] = meta["journal"] or (msg.get("container-title") or [""])[0]
            meta["seiten"] = meta["seiten"] or msg.get("page", "")
            meta["abstract"] = abstract_text(msg.get("abstract"))
            if meta["abstract"]:
                meta["abstractquelle"] = "https://api.crossref.org/works/" + args.doi
    if not meta["titel"]:
        sys.exit("Titel fehlt: --titel angeben oder --doi fuer Crossref nutzen")

    # ---- Duplikat-Check ----------------------------------------------------
    if DB_PFAD.exists():
        con = sqlite3.connect(DB_PFAD)
        if args.doi and con.execute(
                "SELECT COUNT(*) FROM papers WHERE doi = ?", (args.doi,)).fetchone()[0]:
            sys.exit(f"DOI bereits im Index: {args.doi}")
        con.close()

    kategorie = args.kategorie or kategoriewahl()
    erstautor = (meta["autoren"][0].split()[-1] if meta["autoren"] else "Unbekannt")
    zielname = f"{meta['jahr'] or 'oJ'}_{erstautor}_{slug(meta['titel'])}.pdf"
    ziel = ARCHIV / kategorie / zielname
    if ziel.exists():
        sys.exit(f"Zieldatei existiert bereits: {ziel}")

    print("\n--- Zusammenfassung ---")
    print(f"Titel:      {meta['titel']}")
    print(f"Autoren:    {' | '.join(meta['autoren']) or '-'}")
    print(f"Jahr:       {meta['jahr'] or '-'}   Journal: {meta['journal'] or '-'}")
    print(f"DOI:        {args.doi or '-'}")
    print(f"Kategorie:  {kategorie}")
    print(f"Zieldatei:  {ziel.relative_to(ROOT)}")
    print(f"SHA256:     {sha}")
    print(f"Abstract:   {'ja (' + str(len(meta['abstract'])) + ' Zeichen)' if meta['abstract'] else 'nein'}")
    print(f"Aktion:     {'verschieben' if args.move else 'kopieren'} + Metadaten/Index fortschreiben")

    if args.dry_run:
        print("\nDRY RUN — nichts geschrieben.")
        return

    # ---- PDF ablegen -------------------------------------------------------
    ziel.parent.mkdir(parents=True, exist_ok=True)
    if args.move:
        shutil.move(str(quelle_pdf), ziel)
    else:
        shutil.copy2(quelle_pdf, ziel)

    # ---- Metadaten.csv fortschreiben ----------------------------------------
    with open(META_CSV, newline="", encoding="utf-8-sig") as fh:
        zeilen = list(csv.DictReader(fh))
        felder = zeilen[0].keys() if zeilen else None
        nr = max((int(z["Nr."]) for z in zeilen if z["Nr."].isdigit()), default=0) + 1
    neu = {f: "" for f in felder}
    neu.update({
        "Nr.": str(nr),
        "Titel": meta["titel"],
        "Autoren": " | ".join(meta["autoren"]),
        "Jahr": str(meta["jahr"] or ""),
        "Journal": meta["journal"],
        "DOI": args.doi,
        "Themencluster": kategorie,
        "Assetklassen": args.assetklassen,
        "Seiten": meta["seiten"],
        "Abstract": meta["abstract"],
        "Abstractquelle": meta["abstractquelle"],
        "Abstractstatus": "Vorhanden" if meta["abstract"] else "Offen",
        "Metadatenquelle": meta["metadatenquelle"],
        "Dateipfad": f"{kategorie}/{zielname}",
    })
    with open(META_CSV, "a", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=list(felder)).writerow(neu)

    # ---- Pruefsumme + BibTeX -------------------------------------------------
    with open(PRUEF, "a", encoding="utf-8") as fh:
        fh.write(f"{sha}  {kategorie}/{zielname}\n")
    key = f"{erstautor}{meta['jahr'] or ''}_manuell{nr}"
    with open(BIB, "a", encoding="utf-8") as fh:
        fh.write(
            f"\n@article{{{key},\n"
            f"  author = {{{' and '.join(meta['autoren']) or 'Unbekannt'}}},\n"
            f"  title = {{{meta['titel']}}},\n"
            f"  journal = {{{meta['journal']}}},\n"
            f"  year = {{{meta['jahr'] or ''}}},\n"
            + (f"  doi = {{{args.doi}}},\n" if args.doi else "")
            + f"  file = {{{kategorie}/{zielname}}}\n}}\n")

    # ---- Index neu bauen ------------------------------------------------------
    print("\nBaue Web-Index neu …")
    build_web_index.baue()
    print(f"\nFertig. Paper #{nr} ist jetzt ueber die Web-App suchbar.")
    if not meta["abstract"]:
        print("Tipp: Abstract ggf. nachziehen mit:")
        print("  python3 scripts/fetch_crossref_abstracts.py && "
              "python3 scripts/fetch_openalex_abstracts.py")


if __name__ == "__main__":
    main()
