#!/usr/bin/env python3
"""Zieht Abstracts fuer Papers ohne Abstract-Text aus Crossref nach.

Liest web/data/index.db, holt fuer alle Eintraege mit DOI und ohne Abstract
message.abstract von api.crossref.org, bereinigt JATS-Auszeichnung und
schreibt abstract/abstract_quelle/abstract_status zurueck in die DB.
Rohantworten werden unter web/data/crossref_abstract_cache/ gecacht,
damit Laeufe wiederholbar und nachvollziehbar sind.

Aufruf: python3 scripts/fetch_crossref_abstracts.py
"""

import html
import json
import re
import sqlite3
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PFAD = ROOT / "web" / "data" / "index.db"
CACHE = ROOT / "web" / "data" / "crossref_abstract_cache"
UA = "paper-database-index/1.0 (mailto:paper-database@localhost)"

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def hole(doi):
    cache_datei = CACHE / (doi.replace("/", "_") + ".json")
    if cache_datei.exists():
        return json.loads(cache_datei.read_text(encoding="utf-8"))
    url = "https://api.crossref.org/works/" + urllib.request.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            daten = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
        daten = {"fehler": str(e)}
    CACHE.mkdir(parents=True, exist_ok=True)
    cache_datei.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
    return daten


def bereinige(roh):
    if not roh:
        return None
    text = TAG_RE.sub(" ", roh)
    text = html.unescape(text)
    text = WS_RE.sub(" ", text).strip()
    if text.lower().startswith("abstract "):
        text = text[len("abstract "):].strip()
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
        abstract = None
        if "message" in daten:
            abstract = bereinige(daten["message"].get("abstract"))
        if abstract:
            con.execute(
                "UPDATE papers SET abstract=?, abstract_quelle=?, abstract_status=? "
                "WHERE id=?",
                (abstract, "Crossref (publisher-deposited)", "Vorhanden", pid))
            gefunden += 1
    con.commit()

    rest = con.execute(
        "SELECT COUNT(*) FROM papers WHERE abstract IS NULL OR abstract=''").fetchone()[0]
    gesamt = con.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    con.close()
    print(f"Abstracts nachgezogen: {gefunden}")
    print(f"Weiterhin ohne Abstract: {rest} von {gesamt}")


if __name__ == "__main__":
    main()
