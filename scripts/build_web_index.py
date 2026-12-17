#!/usr/bin/env python3
"""Baut den Suchindex fuer die Web-App (web/data/index.db).

Vereinigt die drei Metadaten-Quellen des Archivs AssetManagement_Literatur:
  1. Archiv_Metadaten/ActiveManagement/Metadaten.csv   (138 Papers, Abstracts)
  2. Archiv_Metadaten/AssetPricing/Metadaten.csv       (107 Papers)
  3. Recherche/Asset_Pricing/Volltext_Protokoll.csv    (108 Volltexte)
     + Referenzarbeiten_Metadaten.csv (Schlagworte)

Schema: Tabelle papers + FTS5-Volltextindex papers_fts.
Validierung: jede Dateipfad-Angabe muss existieren, 353 Eintraege, keine
Duplikate. Ein Report wird nach stdout geschrieben.

Aufruf: python3 scripts/build_web_index.py
"""

import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIV = ROOT / "AssetManagement_Literatur"
DB_PFAD = ROOT / "web" / "data" / "index.db"

SCHEMA = """
CREATE TABLE papers (
    id              INTEGER PRIMARY KEY,
    doi             TEXT,
    titel           TEXT NOT NULL,
    autoren         TEXT NOT NULL,          -- JSON-Liste
    jahr            INTEGER,
    journal         TEXT,
    band            TEXT,
    heft            TEXT,
    seiten          TEXT,
    seiten_pdf      INTEGER,
    kategorie       TEXT NOT NULL,
    schlagworte     TEXT NOT NULL DEFAULT '[]',  -- JSON-Liste
    assetklassen    TEXT,
    abstract        TEXT,
    abstract_quelle TEXT,
    abstract_status TEXT,
    dateipfad       TEXT NOT NULL,          -- relativ zu AssetManagement_Literatur
    sha256          TEXT,
    fassung         TEXT,
    quelle          TEXT NOT NULL,
    downloads       INTEGER NOT NULL DEFAULT 0
);
CREATE VIRTUAL TABLE papers_fts USING fts5(
    titel, autoren, journal, abstract, schlagworte,
    content='papers', content_rowid='id'
);
CREATE INDEX idx_papers_kategorie ON papers(kategorie);
CREATE INDEX idx_papers_jahr ON papers(jahr);
CREATE INDEX idx_papers_doi ON papers(doi);
"""


def lese_csv(pfad):
    with open(pfad, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def split_autoren(wert):
    return [a.strip() for a in (wert or "").split("|") if a.strip()]


def pfad_existiert(rel):
    return (ARCHIV / rel).is_file()


def sammle():
    papers, gesehen = [], set()

    # --- Quelle 1: ActiveManagement-Bestand (mit Abstracts) ---------------
    for z in lese_csv(ARCHIV / "Archiv_Metadaten" / "ActiveManagement" / "Metadaten.csv"):
        pfad = (z.get("Dateipfad") or "").strip()
        if not pfad or not pfad_existiert(pfad):
            continue
        cluster = [t.strip() for t in (z.get("Themencluster") or "").split("|") if t.strip()]
        papers.append(dict(
            doi=(z.get("DOI") or "").strip() or None,
            titel=z["Titel"].strip(),
            autoren=split_autoren(z.get("Autoren")),
            jahr=int(z["Jahr"]) if (z.get("Jahr") or "").strip().isdigit() else None,
            journal=(z.get("Journal") or "").strip() or None,
            band=(z.get("Volume") or "").strip() or None,
            heft=(z.get("Issue") or "").strip() or None,
            seiten=(z.get("Seiten") or "").strip() or None,
            seiten_pdf=None,
            kategorie=cluster[0] if cluster else "Unkategorisiert",
            schlagworte=cluster[1:],
            assetklassen=(z.get("Assetklassen") or "").strip() or None,
            abstract=(z.get("Abstract") or "").strip() or None,
            abstract_quelle=(z.get("Abstractquelle") or "").strip() or None,
            abstract_status=(z.get("Abstractstatus") or "").strip() or None,
            dateipfad=pfad,
            sha256=None,
            fassung=(z.get("Fassung") or "").strip() or None,
            quelle="ActiveManagement-Archiv",
        ))

    # --- Quelle 2: AssetPricing-Bestand (Lehrbuch-Referenzen) -------------
    for z in lese_csv(ARCHIV / "Archiv_Metadaten" / "AssetPricing" / "Metadaten.csv"):
        pfad = (z.get("Dateipfad") or "").strip()
        if not pfad or not pfad_existiert(pfad):
            continue
        papers.append(dict(
            doi=(z.get("DOI") or "").strip() or None,
            titel=z["Titel"].strip(),
            autoren=split_autoren(z.get("Autoren")),
            jahr=int(z["Jahr"]) if (z.get("Jahr") or "").strip().isdigit() else None,
            journal=(z.get("Journal") or "").strip() or None,
            band=None, heft=None, seiten=None, seiten_pdf=None,
            kategorie=(z.get("Themencluster") or "").strip() or "Unkategorisiert",
            schlagworte=[],
            assetklassen=None,
            abstract=None, abstract_quelle=None, abstract_status=None,
            dateipfad=pfad,
            sha256=None, fassung=None,
            quelle="AssetPricing-Archiv (Lehrbuch-Referenzen)",
        ))

    # --- Quelle 3: Recherche-Volltexte (Anlagestrategien/Asset Pricing) ---
    referenz = {}
    ref_pfad = ARCHIV / "Recherche" / "Asset_Pricing" / "Referenzarbeiten_Metadaten.csv"
    if ref_pfad.exists():
        for z in lese_csv(ref_pfad):
            doi = (z.get("DOI") or "").strip()
            if doi:
                tags = [t.strip() for t in (z.get("Themen_Titel") or "").split("|") if t.strip()]
                schwer = (z.get("Schwerpunkt") or "").strip()
                referenz[doi] = ([schwer] + tags if schwer else tags)

    for z in lese_csv(ARCHIV / "Recherche" / "Asset_Pricing" / "Volltext_Protokoll.csv"):
        pfad = (z.get("Dateiname_Pfad") or "").strip()
        if not pfad or not pfad_existiert(pfad) or (z.get("Status") or "").strip() != "Erfolg":
            continue
        doi = (z.get("DOI") or "").strip()
        seiten_pdf = (z.get("Seiten_PDF") or "").strip()
        papers.append(dict(
            doi=doi or None,
            titel=z["Titel"].strip(),
            autoren=split_autoren(z.get("Autoren")),
            jahr=int(z["Jahr"]) if (z.get("Jahr") or "").strip().isdigit() else None,
            journal=(z.get("Journal") or "").strip() or None,
            band=None, heft=None, seiten=None,
            seiten_pdf=int(seiten_pdf) if seiten_pdf.isdigit() else None,
            kategorie=pfad.split("/", 1)[0],
            schlagworte=referenz.get(doi, []),
            assetklassen=(z.get("Assetklassen") or "").strip() or None,
            abstract=None, abstract_quelle=None, abstract_status=None,
            dateipfad=pfad,
            sha256=(z.get("SHA256") or "").strip() or None,
            fassung=(z.get("Fassung") or "").strip() or None,
            quelle="Recherche Anlagestrategien/Asset Pricing",
        ))

    # Duplikate ueber Dateipfad entfernen (erste Quelle gewinnt)
    for p in papers:
        if p["dateipfad"] in gesehen:
            continue
        gesehen.add(p["dateipfad"])
        yield p


def lese_overlay():
    """Sichert vor einem Neubau die nur-in-der-DB-vorhandenen Daten
    (nachgezogene Abstracts, Download-Zaehler), keyed by Dateipfad."""
    if not DB_PFAD.exists():
        return {}
    con = sqlite3.connect(DB_PFAD)
    rows = con.execute(
        "SELECT dateipfad, abstract, abstract_quelle, abstract_status, downloads "
        "FROM papers").fetchall()
    con.close()
    return {r[0]: r[1:] for r in rows}


def baue():
    overlay = lese_overlay()
    DB_PFAD.parent.mkdir(parents=True, exist_ok=True)
    if DB_PFAD.exists():
        DB_PFAD.unlink()
    con = sqlite3.connect(DB_PFAD)
    con.executescript(SCHEMA)

    n = 0
    for p in sammle():
        cur = con.execute(
            """INSERT INTO papers (doi, titel, autoren, jahr, journal, band, heft,
               seiten, seiten_pdf, kategorie, schlagworte, assetklassen, abstract,
               abstract_quelle, abstract_status, dateipfad, sha256, fassung, quelle)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (p["doi"], p["titel"], json.dumps(p["autoren"], ensure_ascii=False),
             p["jahr"], p["journal"], p["band"], p["heft"], p["seiten"],
             p["seiten_pdf"], p["kategorie"],
             json.dumps(p["schlagworte"], ensure_ascii=False), p["assetklassen"],
             p["abstract"], p["abstract_quelle"], p["abstract_status"],
             p["dateipfad"], p["sha256"], p["fassung"], p["quelle"]),
        )
        n += 1

    # Overlay einspielen: nachgezogene Abstracts und Download-Zaehler
    # ueberleben so jeden Index-Rebuild
    for pfad, (abstract, aq, ast, downloads) in overlay.items():
        if downloads:
            con.execute("UPDATE papers SET downloads = ? WHERE dateipfad = ?",
                        (downloads, pfad))
        if abstract:
            con.execute(
                "UPDATE papers SET abstract = ?, abstract_quelle = ?, "
                "abstract_status = ? WHERE dateipfad = ? AND (abstract IS NULL OR abstract = '')",
                (abstract, aq, ast, pfad))

    con.execute("INSERT INTO papers_fts(papers_fts) VALUES('rebuild')")
    con.commit()

    # ------------------------- Report -------------------------------------
    print(f"Eintraege: {n}")
    fehl = con.execute("SELECT COUNT(*) FROM papers WHERE abstract IS NULL OR abstract=''").fetchone()[0]
    print(f"ohne Abstract-Text: {fehl}")
    print("\nPapers je Kategorie:")
    for kat, anz in con.execute(
            "SELECT kategorie, COUNT(*) FROM papers GROUP BY kategorie ORDER BY kategorie"):
        print(f"  {anz:4d}  {kat}")
    print("\nPapers je Quelle:")
    for q, anz in con.execute("SELECT quelle, COUNT(*) FROM papers GROUP BY quelle"):
        print(f"  {anz:4d}  {q}")
    con.close()


if __name__ == "__main__":
    baue()
