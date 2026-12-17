# Beschaffungsbericht — AssetPricing_Literatur (15.12.2026)

Volltext-Beschaffung aus den Literaturverzeichnissen von Cochrane (2005/2014,
Asset Pricing) und Leroy & Winter (2018, Financial Decisions and Markets).

## Pipeline & Zahlen

| Stufe | Anzahl |
|---|---|
| Referenzeinträge geparst (Cochrane 193 + Leroy & Winter 612) | 805 |
| eindeutige Titel | 626 |
| Crossref-DOI-Auflösung (Journal-Artikel, Rauschen entfernt) | 444 |
| neue Journal-Artikel nach Duplikatabgleich gegen ActiveManagement_Literatur | 289 |
| davon OA-Volltext (Unpaywall, curl) | 33 |
| davon Verlag über FernUni-Proxy (Browser) | 74 |
| **beschafft gesamt** | **107 (37 %)** |
| verbleibend: blockiert/kein Zugang (Liste in 99_NichtBeschaffbar) | 181 |

## Verteilung auf Cluster (107 Volltexte)

01 Asset-Pricing-Theorie/SDF: 35 · 05 Empirie/Faktoren/Anomalien: 28 ·
03 Zins/Term Structure: 14 · 07 Methodik/Ökonometrie: 11 ·
02 Equity Premium: 10 · 04 Marktfrictions: 5 · 06 Bewertung/Investition: 4

## Zugangswege & Grenzen

- Elsevier/Wiley/T&F/FAJ über FernUni-Proxy automatisiert erfolgreich.
- **OUP (RFS, RoF, RAPS, QJE), INFORMS, Econometrica/Cambridge, JPE/Chicago,
  AER/ASSA**: PDF-Abruf durch Bot-Schutz blockiert — in
  `99_NichtBeschaffbar/Manuell_nachzuladen.csv` mit Proxy-Direktlink je DOI.
- 181 Nicht-Beschaffte = überwiegend Journals außerhalb der freigegebenen
  Journal-Inventur (Econometrica, JPE, JET, AER …) — für diese wäre eine
  Erweiterung der Journal-Inventur um Volkswirtschaft-/General-Interest-Journals
  der nächste sinnvolle Schritt.

## Integrität

Alle 107 PDFs: pdfinfo-ok, SHA256 gegen `Pruefsummen.sha256` verifiziert,
Duplikate der Zwischenstände bereinigt. `Download_Protokoll.csv`,
`Metadaten.csv`, `Archiv.bib` (107 Entries) konsistent.

## Quellen-Regeln

Ausschließlich FernUni-Hagen-Zugang bzw. als OA gekennzeichnete
Repositoriumsvolltexte; keine nicht-lizenzierten Quellen.
