#!/usr/bin/env python3
"""Zieht Abstracts fuer weiterhin abstract-lose Papers aus OpenAlex nach.

Zweite Stufe nach scripts/fetch_crossref_abstracts.py: OpenAlex liefert
Abstracts als invertierten Index, der hier zurueckgebaut wird. Quelle wird
als abstract_quelle='OpenAlex' vermerkt. Rohantworten werden unter
web/data/openalex_abstract_cache/ gecacht.

Aufruf: python3 scripts/fetch_openalex_abstracts.py
"""

import json
import sqlite3
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PFAD = ROOT / "web" / "data" / "index.db"
CACHE = ROOT / "web" / "data" / "openalex_abstract_cache"
UA = "paper-database-index/1.0 (mailto:paper-database@localhost)"


def hole(doi):
    cache_datei = CACHE / (doi.replace("/", "_") + ".json")
    if cache_datei.exists():
        return json.loads(cache_datei.read_text(encoding="utf-8"))
    url = ("https://api.openalex.org/works/doi:"
           + urllib.request.quote(doi, safe="") + "?mailto=paper-database@localhost")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            daten = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
        daten = {"fehler": str(e)}
    CACHE.mkdir(parents=True, exist_ok=True)
    cache_datei.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
    return daten


def aus_inverted_index(inv):
    if not inv:
        return None
    positionen = []
    for wort, stellen in inv.items():
        for s in stellen:
            positionen.append((s, wort))
    positionen.sort()
    text = " ".join(w for _, w in positionen).strip()
    return text or None


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PFAD)
    offen = con.execute(
        "SELECT id, doi FROM papers WHERE doi IS NOT NULL AND doi != '' "
        "AND (abstract IS NULL OR abstract = '')").fetchall()
    print(f"Papers ohne Abstract-Text: {len(offen)}")

    with ThreadPoolExecutor(max_workers=5) as pool:
        antworten = list(pool.map(lambda p: (p, hole(p[1])), offen))

    gefunden = 0
    for (pid, doi), daten in antworten:
        abstract = aus_inverted_index(daten.get("abstract_inverted_index"))
        if abstract:
            con.execute(
                "UPDATE papers SET abstract=?, abstract_quelle=?, abstract_status=? "
                "WHERE id=?",
                (abstract, "OpenAlex", "Vorhanden", pid))
            gefunden += 1
    con.commit()

    rest = con.execute(
        "SELECT COUNT(*) FROM papers WHERE abstract IS NULL OR abstract=''").fetchone()[0]
    gesamt = con.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    mit = gesamt - rest
    print(f"Abstracts nachgezogen (OpenAlex): {gefunden}")
    print(f"Endstand: {mit} von {gesamt} Papers mit Abstract-Text, {rest} ohne")
    con.close()


if __name__ == "__main__":
    main()
