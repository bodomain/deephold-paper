#!/usr/bin/env python3
"""Erzeugt web/ARCHITEKTUR.excalidraw – Architekturchart der Paper-Web-App
mit eingebauter Dummies-Erklaerung. Oeffnen: excalidraw.com -> Open, oder
VS-Code-Extension "Excalidraw".

Aufruf: python3 scripts/make_architecture_excalidraw.py
"""

import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "web/ARCHITEKTUR.excalidraw"

random.seed(42)
elements = []
shapes = {}          # id -> element (fuer Pfeil-Bindungen)


def basis(typ, x, y, w, h, **kw):
    e = {
        "id": kw.pop("id", f"{typ}_{len(elements)}_{random.randint(1000, 9999)}"),
        "type": typ,
        "x": x, "y": y, "width": w, "height": h,
        "angle": 0,
        "strokeColor": kw.pop("strokeColor", "#1e1e1e"),
        "backgroundColor": kw.pop("backgroundColor", "transparent"),
        "fillStyle": "solid",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 1,
        "opacity": 100,
        "groupIds": [],
        "frameId": None,
        "roundness": {"type": 3} if typ == "rectangle" else None,
        "seed": random.randint(1, 2**31),
        "version": 1,
        "versionNonce": random.randint(1, 2**31),
        "isDeleted": False,
        "boundElements": [],
        "updated": 1765900000000,
        "link": None,
        "locked": False,
    }
    e.update(kw)
    return e


def text(x, y, inhalt, groesse=16, farbe="#1e1e1e, ", **kw):
    farbe = kw.pop("strokeColor", "#1e1e1e")
    zeilen = inhalt.split("\n")
    b = max(len(z) for z in zeilen)
    e = basis("text", x, y, b * groesse * 0.62, len(zeilen) * groesse * 1.25,
              strokeColor=farbe,
              text=inhalt, fontSize=groesse, fontFamily=1,
              textAlign=kw.pop("textAlign", "left"),
              verticalAlign=kw.pop("verticalAlign", "top"),
              containerId=kw.pop("containerId", None),
              originalText=inhalt, lineHeight=1.25, **kw)
    elements.append(e)
    return e


def box(x, y, w, h, inhalt, hintergrund, groesse=16, align="center"):
    r = basis("rectangle", x, y, w, h, backgroundColor=hintergrund)
    elements.append(r)
    shapes[r["id"]] = r
    t = text(x + 12, y + 12, inhalt, groesse,
             containerId=r["id"],
             textAlign=align,
             verticalAlign="middle",
             id=f"text_zu_{r['id']}")
    t["x"], t["y"] = x + 12, y + 12
    t["width"], t["height"] = w - 24, h - 24
    r["boundElements"].append({"type": "text", "id": t["id"]})
    return r


def pfeil(x1, y1, x2, y2, beschriftung=None, von=None, nach=None, lx=None, ly=None):
    a = basis("arrow", x1, y1, abs(x2 - x1), abs(y2 - y1),
              points=[[0, 0], [x2 - x1, y2 - y1]],
              lastCommittedPoint=None,
              startBinding={"elementId": von, "focus": 0, "gap": 6} if von else None,
              endBinding={"elementId": nach, "focus": 0, "gap": 6} if nach else None,
              startArrowhead=None, endArrowhead="arrow")
    elements.append(a)
    if von:
        shapes[von]["boundElements"].append({"type": "arrow", "id": a["id"]})
    if nach:
        shapes[nach]["boundElements"].append({"type": "arrow", "id": a["id"]})
    if beschriftung:
        text(lx if lx is not None else (x1 + x2) / 2 - 60,
             ly if ly is not None else (y1 + y2) / 2 - 28,
             beschriftung, 14, strokeColor="#1971c2")
    return a


# ---------------- Titel -----------------------------------------------------
text(40, 30, "Paper-Archiv Web-App – Architektur", 28)
text(40, 74,
     "Bildlich: Bibliothek mit Auslage (Browser), Bibliothekar (Backend), "
     "Katalog (Datenbank) und Regal (PDF-Ordner)", 16, strokeColor="#555555")

# ---------------- Hauptakteure ----------------------------------------------
browser = box(40, 160, 280, 150,
              "DEIN BROWSER\n(Frontend, Vue-App)\n\nSuchmaske · Trefferliste\nDetailseite · Merkliste",
              "#a5d8ff")
backend = box(470, 160, 280, 150,
              "BACKEND\n(FastAPI, Python)\n\nder Bibliothekar:\nnimmt Anfragen entgegen,\nholt Karten & PDFs",
              "#b2f2bb")
db = box(900, 140, 300, 110,
         "SQLITE index.db\n= DER KATALOG\n353 Karteikarten + Stichwort-Index",
         "#ffec99")
regal = box(900, 300, 300, 110,
            "PDF-ORDNER = DAS REGAL\nAssetManagement_Literatur/\n16 Kategorien · 353 PDFs",
            "#ffc9c9")

pfeil(320, 215, 470, 215, "1  Suche / Klick  (HTTP /api/…)", browser["id"], backend["id"], 330, 180)
pfeil(470, 265, 320, 265, "2  Trefferliste · Detail · PDF-Stream", backend["id"], browser["id"], 320, 275)
pfeil(750, 200, 900, 190, "3  SELECT: passende Karteikarten suchen", backend["id"], db["id"], 745, 150)
pfeil(750, 265, 900, 350, "4  PDF öffnen: Datei über dateipfad holen", backend["id"], regal["id"], 742, 300)

# ---------------- Entstehung / Pflege ---------------------------------------
csvs = box(40, 520, 280, 120,
           "METADATEN-CSVs\n= Bestandslisten\n(Titel, Autoren, Abstract,\nDateipfad, Kategorie …)",
           "#ffd8a8")
skripte = box(470, 520, 280, 120,
              "BUILD-SKRIpte\nbuild_web_index.py\nadd_paper.py\nfetch_crossref/openalex_abstracts.py",
              "#e5dbff")
apis = box(900, 530, 300, 100,
           "EXTERNE APIs\nCrossref · OpenAlex\n(liefern Abstracts zu DOIs)",
           "#d0ebff")

pfeil(320, 580, 470, 580, "liest Bestandslisten", csvs["id"], skripte["id"], 335, 552)
pfeil(700, 520, 900, 220, "baut & aktualisiert den Katalog (index.db)", skripte["id"], db["id"], 640, 400)
pfeil(750, 560, 900, 380, "add_paper: legt neue PDFs ins Regal + schreibt Karteikarte", skripte["id"], regal["id"], 620, 470)
pfeil(900, 580, 750, 580, "Abstracts", apis["id"], skripte["id"], 790, 552)

# ---------------- Dummies-Erklärung ------------------------------------------
panel = box(40, 700, 760, 320,
            "SO FUNKTIONIERT'S – SCHRITT FÜR SCHRITT\n"
            "1  Du tippst Suchwörter (z. B. „term structure“) → Browser schickt die Anfrage ans Backend.\n"
            "2  Backend fragt den KATALOG (Datenbank): der Stichwort-Index durchsucht Titel, Abstracts und\n"
            "    Schlagworte aller 353 Papers in Millisekunden → Trefferliste zurück an den Browser.\n"
            "3  Klick auf einen Titel → Backend holt die ganze Karteikarte (Abstract, DOI, Zitat …) → Detailseite.\n"
            "4  „PDF öffnen/herunterladen“ → Backend liest den dateipfad von der Karteikarte, holt die Datei\n"
            "    aus dem ORDNER und schickt sie an den Browser. Dabei wird der Download-Zähler erhöht.\n"
            "\n"
            "WICHTIG: Die PDFs liegen NICHT in der Datenbank! Dort steht nur der Pfad dorthin –\n"
            "wie der Regal-Zettel im Bibliothekskatalog. Datenbank = Katalog, Ordner = Regal.",
            "#ffffff", 15, align="left")

box(840, 700, 360, 160,
    "WARUM NICHT ALLES IN DIE DB?\n\nDB: 0,4 MB → Suche blitzschnell.\nPDFs: mehrere GB → bleiben normale\nDateien (öffnen, backup, prüfen).\nBackend als Türsteher: Struktur bleibt\nverborgen, Zugriffe zählbar.",
    "#f8f9fa", 14, align="left")

# ---------------- Datei schreiben --------------------------------------------
doc = {
    "type": "excalidraw",
    "version": 2,
    "source": "paper-database scripts/make_architecture_excalidraw.py",
    "elements": elements,
    "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"},
    "files": {},
}
OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{OUT} geschrieben: {len(elements)} Elemente")
