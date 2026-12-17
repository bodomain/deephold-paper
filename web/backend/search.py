"""Suchlogik auf SQLite (FTS5) fuer die Paper-Web-App.

Kapselt alle Datenbankzugriffe: Volltextsuche mit Scope (Nur Titel /
Titel+Abstract+Schlagworte), Fuzzy- (Praefix-Match) vs. Boolescher Modus
(AND/OR/NOT), Filter (Kategorie, Jahr, Journal, Assetklasse), Sortierung,
Pagination, Facetten und Statistik.
"""

import json
import re
import sqlite3
from pathlib import Path

DB_PFAD = Path(__file__).resolve().parent.parent / "data" / "index.db"

SCOPE_SPALTEN = {
    "titel": ["titel"],
    "titel_abstract": ["titel", "abstract", "schlagworte"],
}

# Boolescher Modus: nur ungefaehrliche Zeichen durchlassen
_BOOL_OK = re.compile(r'[^A-Za-z0-9À-ɏ"()*\s\-]')
_TOKEN = re.compile(r"[A-Za-z0-9À-ɏ\-]+")


def verbinde():
    con = sqlite3.connect(DB_PFAD)
    con.row_factory = sqlite3.Row
    return con


def suchbegriffe(q):
    return [t.lower() for t in _TOKEN.findall(q or "")]


def fts_query(q, scope, fuzzy):
    """baut den FTS5-MATCH-Ausdruck"""
    spalten = SCOPE_SPALTEN.get(scope, SCOPE_SPALTEN["titel_abstract"])
    kopf = "{" + " ".join(spalten) + "} : "
    if fuzzy:
        tokens = suchbegriffe(q)
        if not tokens:
            return None, []
        teile = [f'"{t.replace(chr(34), "")}"*' for t in tokens]
        return kopf + "(" + " AND ".join(teile) + ")", tokens
    # boolesch: Whitelist, dann in Klammern setzen
    sicher = _BOOL_OK.sub(" ", q).strip()
    if not sicher:
        return None, []
    return kopf + "(" + sicher + ")", suchbegriffe(q)


def _where(q, scope, fuzzy, kategorie, jahr_von, jahr_bis, journal, assetklasse,
           autor=None):
    where, params = [], []
    match = None
    if q and q.strip():
        match, _ = fts_query(q, scope, fuzzy)
        if match:
            where.append("papers_fts MATCH ?")
            params.append(match)
    if autor:
        where.append("p.autoren LIKE ?")
        params.append(f"%{autor}%")
    if kategorie:
        where.append("p.kategorie = ?")
        params.append(kategorie)
    if jahr_von:
        where.append("p.jahr >= ?")
        params.append(int(jahr_von))
    if jahr_bis:
        where.append("p.jahr <= ?")
        params.append(int(jahr_bis))
    if journal:
        where.append("p.journal = ?")
        params.append(journal)
    if assetklasse:
        where.append("p.assetklassen LIKE ?")
        params.append(f"%{assetklasse}%")
    return where, params, match is not None


def suche(con, q="", scope="titel_abstract", fuzzy=True, kategorie=None,
          jahr_von=None, jahr_bis=None, journal=None, assetklasse=None,
          autor=None, sort="relevanz", page=1, page_size=50):
    where, params, hat_fts = _where(
        q, scope, fuzzy, kategorie, jahr_von, jahr_bis, journal, assetklasse,
        autor=autor)
    bed = (" WHERE " + " AND ".join(where)) if where else ""

    gesamt = con.execute(
        f"SELECT COUNT(*) AS n FROM papers p"
        + (" JOIN papers_fts ON papers_fts.rowid = p.id" if hat_fts else "")
        + bed, params).fetchone()["n"]

    if sort == "jahr":
        order = "p.jahr DESC, p.titel ASC"
    elif sort == "titel":
        order = "p.titel ASC"
    elif hat_fts:
        order = "rel ASC"          # bm25: kleiner = relevanter
    else:
        order = "p.jahr DESC, p.titel ASC"

    spalten = "p.*" + (", bm25(papers_fts) AS rel" if hat_fts else "")
    sql = (f"SELECT {spalten} FROM papers p"
           + (" JOIN papers_fts ON papers_fts.rowid = p.id" if hat_fts else "")
           + bed + f" ORDER BY {order} LIMIT ? OFFSET ?")
    page = max(1, page)
    page_size = min(max(1, page_size), 100)
    rows = con.execute(sql, params + [page_size, (page - 1) * page_size]).fetchall()

    return {
        "total": gesamt,
        "seite": page,
        "seiten": max(1, -(-gesamt // page_size)),
        "suchbegriffe": suchbegriffe(q) if hat_fts else [],
        "treffer": [kurz(r) for r in rows],
    }


def kurz(row):
    abstract = row["abstract"] or ""
    auszug = abstract[:280]
    if len(abstract) > 280:
        auszug = auszug.rsplit(" ", 1)[0] + " …"
    return {
        "id": row["id"],
        "titel": row["titel"],
        "autoren": json.loads(row["autoren"]),
        "jahr": row["jahr"],
        "journal": row["journal"],
        "kategorie": row["kategorie"],
        "seiten": row["seiten"],
        "seiten_pdf": row["seiten_pdf"],
        "hat_abstract": bool(abstract),
        "auszug": auszug,
        "schlagworte": json.loads(row["schlagworte"]),
        "downloads": row["downloads"],
        "fassung": row["fassung"],
    }


def detail(con, pid):
    row = con.execute("SELECT * FROM papers WHERE id = ?", (pid,)).fetchone()
    if not row:
        return None
    d = kurz(row)
    d.update({
        "doi": row["doi"],
        "band": row["band"],
        "heft": row["heft"],
        "assetklassen": row["assetklassen"],
        "abstract": row["abstract"],
        "abstract_quelle": row["abstract_quelle"],
        "abstract_status": row["abstract_status"],
        "sha256": row["sha256"],
        "quelle": row["quelle"],
    })
    return d


def dateipfad(con, pid):
    row = con.execute("SELECT dateipfad FROM papers WHERE id = ?", (pid,)).fetchone()
    return row["dateipfad"] if row else None


def facetten(con):
    return {
        "kategorien": [
            {"wert": r["kategorie"], "anzahl": r["n"]}
            for r in con.execute(
                "SELECT kategorie, COUNT(*) AS n FROM papers "
                "GROUP BY kategorie ORDER BY kategorie")],
        "journals": [
            {"wert": r["journal"], "anzahl": r["n"]}
            for r in con.execute(
                "SELECT journal, COUNT(*) AS n FROM papers WHERE journal IS NOT NULL "
                "GROUP BY journal ORDER BY n DESC LIMIT 40")],
        "assetklassen": [
            {"wert": r["assetklassen"], "anzahl": r["n"]}
            for r in con.execute(
                "SELECT assetklassen, COUNT(*) AS n FROM papers "
                "WHERE assetklassen IS NOT NULL GROUP BY assetklassen ORDER BY n DESC")],
        "jahr_min": con.execute("SELECT MIN(jahr) AS m FROM papers").fetchone()["m"],
        "jahr_max": con.execute("SELECT MAX(jahr) AS m FROM papers").fetchone()["m"],
    }


def statistik(con):
    gesamt = con.execute("SELECT COUNT(*) AS n FROM papers").fetchone()["n"]
    mit = con.execute(
        "SELECT COUNT(*) AS n FROM papers WHERE abstract IS NOT NULL AND abstract != ''"
    ).fetchone()["n"]
    jahre = con.execute("SELECT MIN(jahr) AS a, MAX(jahr) AS b FROM papers").fetchone()
    return {
        "papers": gesamt,
        "mit_abstract": mit,
        "ohne_abstract": gesamt - mit,
        "kategorien": con.execute(
            "SELECT COUNT(DISTINCT kategorie) AS n FROM papers").fetchone()["n"],
        "jahr_von": jahre["a"],
        "jahr_bis": jahre["b"],
    }
