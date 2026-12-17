"""FastAPI-Backend der Paper-Web-App.

Routen gemaess web/PLAN.md §3:
  GET /api/papers            Suche + Filter + Sortierung + Pagination
  GET /api/papers/{id}       Detaildatensatz
  GET /api/papers/{id}/pdf   PDF-Auslieferung (inline; ?dl=1 als Download)
  GET /api/facetten          Filter-Zaehler
  GET /api/stats             Bestandsstatistik

Start:  cd web/backend && .venv/bin/uvicorn main:app --port 8000
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

import search

ARCHIV = Path(__file__).resolve().parents[2] / "AssetManagement_Literatur"

app = FastAPI(title="Paper-Archiv API", version="0.1.0",
              description="Suche und Volltextzugriff auf das Archiv "
                          "AssetManagement_Literatur (353 Papers)")

# fuer Vite-Dev-Server des Frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/papers")
def papers(
    q: str = Query("", description="Suchbegriffe"),
    scope: str = Query("titel_abstract", pattern="^(titel|titel_abstract)$"),
    fuzzy: bool = Query(True, description="Fuzzy (Praefix) statt boolesch"),
    kategorie: str | None = None,
    jahr_von: int | None = None,
    jahr_bis: int | None = None,
    journal: str | None = None,
    assetklasse: str | None = None,
    autor: str | None = None,
    sort: str = Query("relevanz", pattern="^(relevanz|jahr|titel)$"),
    page: int = 1,
    page_size: int = Query(50, le=100),
):
    with search.verbinde() as con:
        return search.suche(con, q=q, scope=scope, fuzzy=fuzzy,
                            kategorie=kategorie, jahr_von=jahr_von,
                            jahr_bis=jahr_bis, journal=journal,
                            assetklasse=assetklasse, autor=autor, sort=sort,
                            page=page, page_size=page_size)


@app.get("/api/papers/{pid}")
def paper_detail(pid: int):
    with search.verbinde() as con:
        daten = search.detail(con, pid)
    if not daten:
        raise HTTPException(404, "Paper nicht gefunden")
    return daten


@app.get("/api/papers/{pid}/pdf")
def paper_pdf(pid: int, dl: bool = False):
    with search.verbinde() as con:
        rel = search.dateipfad(con, pid)
        if rel is None:
            raise HTTPException(404, "Paper nicht gefunden")
        pfad = ARCHIV / rel
        if not pfad.is_file():
            raise HTTPException(404, "PDF-Datei fehlt im Archiv")
        if dl:
            con.execute("UPDATE papers SET downloads = downloads + 1 WHERE id = ?",
                        (pid,))
            con.commit()
    return FileResponse(
        pfad,
        media_type="application/pdf",
        filename=pfad.name,
        content_disposition_type="attachment" if dl else "inline",
    )


@app.get("/api/facetten")
def facetten():
    with search.verbinde() as con:
        return search.facetten(con)


@app.get("/api/stats")
def stats():
    with search.verbinde() as con:
        return search.statistik(con)


# Gebautes Frontend ausliefern (Single-Process-Betrieb lokal & online).
# Hash-Routing im Frontend, daher kein SPA-Fallback noetig.
DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if DIST.is_dir():
    from fastapi.staticfiles import StaticFiles

    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
