# deephold-paper

Die Web-App durchsucht den Paper-Katalog von Deephold. Die
[Betriebsanleitung](web/README.md) beschreibt die Einrichtung und den Start.
Die PDF-Volltexte liegen lokal unter `AssetManagement_Literatur/`. Für den
Volltextzugriff und den Aufbau des Suchindexes müssen sie entsprechend den
relativen Pfaden in den Katalogdaten vorhanden sein.

Pilotlauf gemäß [prompt.md](prompt.md), abgeschlossen am 22. November 2026.

- [Ergebnisbericht, Paper-Liste und Workflow-Feedback](AssetManagement_Literatur/Test_JF/Bericht_Test_JF.md)
- [Download-Protokoll](AssetManagement_Literatur/Test_JF/Download_Protokoll.csv)
- [Metadaten und Abstracts](AssetManagement_Literatur/Test_JF/Metadaten.csv)
- [Suchstrings und Trefferzahlen](AssetManagement_Literatur/Test_JF/Suchlaeufe.csv)
- [Nachgewiesene Suchtreffer](AssetManagement_Literatur/Test_JF/Suchtreffer.csv)

Die zehn geprüften Verlags-PDFs sind in die Clusterstruktur umgezogen. Aktuelle Pfade stehen im Download-Protokoll des Archivs. Die Working-Paper-Fassung zu Kryptowährungen gehört nicht zu diesem Pilotarchiv.

## Recherche und Auswahl

[Journal-Inventur zur Freigabe](AssetManagement_Literatur/00_JournalInventur/JournalInventur_Freigabe.md) · [CSV](AssetManagement_Literatur/00_JournalInventur/JournalInventur.csv). Die Inventur ist freigegeben. Die Ergebnisse der systematischen Suche stehen im [Bericht zu Schritt 2](AssetManagement_Literatur/Recherche/Bericht_Schritt_2.md).

[Priorisierte Paper-Auswahl](AssetManagement_Literatur/Auswahl/Priorisierte_Auswahl.csv) · [Auswahlbegründung](AssetManagement_Literatur/Auswahl/Bericht_Schritt_3.md).

## Gemeinsames Archiv AssetManagement_Literatur (Stand 17.12.2026)

Die bisherigen Archive `ActiveManagement_Literatur` (aktives Fondsmanagement) und
`AssetPricing_Literatur` (Asset-Pricing-Volltexte aus den Referenzen von Cochrane sowie
Leroy & Winter) sind zu einem Archiv mit 353 PDFs in 16 thematischen Kategorien
zusammengelegt. Die bisher nach Assetklassen sortierten Volltexte der Recherche zu
Anlagestrategien und Asset Pricing sind einzeln thematisch einsortiert.

| Kategorie | PDFs | Inhalt |
| --- | ---: | --- |
| 01_Theorie_SDF | 52 | SDF-, Konsum- und Gleichgewichtsmodelle, decision theory |
| 02_EquityPremium_Risikopraemien | 10 | Equity-Premium-Puzzle, Risikoaversion, Disaster-Risiko |
| 03_Faktoren_Anomalien | 49 | Faktormodelle, Cross-Section, Momentum, Replikation |
| 04_Zins_TermStructure_Anleihen | 30 | Zinsstruktur, Bond-Risk-Premia, Kreditmärkte |
| 05_Marktfrictions_Heterogen | 23 | Liquidität, Arbitrage-Limits, Intermediäre, Mikrostruktur |
| 06_Anlagestrategien_Momentum_Carry | 24 | Momentum, Carry, BAB, Volatilitätsmanagement, Portfoliotheorie |
| 07_Bewertung_Investition_Immobilien | 9 | Bewertung, Immobilien, langfristige Diskontierung |
| 08_Methodik_Oekonometrie | 14 | GMM, Zeitreihenökonometrie, Schätzmethoden |
| 09_Fonds_Skill_Timing_Alpha | 32 | Manager-Skill, Alpha, Marktiming, aktivesmanagement |
| 10_PerformanceEvaluation_Attribution | 21 | Performancemessung, Falsche Entdeckungen, Attribution |
| 11_FundFlows_Anlegerverhalten | 13 | Fondsstreams, Anlegerverhalten, Berater |
| 12_Behavioral_Biases_Sentiment | 12 | Verhaltensverzerrungen, Herding, Sentiment |
| 13_FixedIncome_Fonds_Liquiditaet | 19 | Rentenfonds, Bond-Fragilität, Liquiditätstransformation |
| 14_HedgeFunds_PrivateEquity_Alternative | 21 | Hedgefonds, Private Equity, Alternativanlagen |
| 15_ESG_ActiveOwnership | 15 | ESG, nachhaltige Fonds, Active Ownership |
| 16_ML_AI_Portfolio | 9 | Machine Learning in Preisbildung und Portfoliowahl |

- [Archivbericht ActiveManagement (138 PDFs)](AssetManagement_Literatur/Archiv_Metadaten/ActiveManagement/Archiv_Bericht.md)
- [Beschaffungsbericht AssetPricing (107 PDFs)](AssetManagement_Literatur/Archiv_Metadaten/AssetPricing/Beschaffungsbericht_2026-12.md)
- [Zuordnung aller Moves (alte → neue Pfade)](AssetManagement_Literatur/Zuordnung_Migration.csv)
- Migrationsskript mit Validierung: [scripts/merge_to_asset_management.py](scripts/merge_to_asset_management.py)

Alle 444 Prüfsummen-Einträge der drei Prüfsummendateien wurden nach der Migration
erfolgreich verifiziert. Die Pfade in Metadaten.csv, Archiv.bib, Download-Protokollen
und Prüfsummendateien beziehen sich auf den Ordner `AssetManagement_Literatur`.

Stand 15.12.2026: 138 von 159 Auswahl-Papers als Volltext im Archiv.
[Fortschrittsbericht Downloadlauf 15.12.2026](AssetManagement_Literatur/Recherche/Bericht_Downloadlauf_2026-12-15.md) ·
[Restliche manuell nachzuladen](AssetManagement_Literatur/99_NichtBeschaffbar/Manuell_nachzuladen.csv) (21, Verlags-Bot-Schutz) ·
[Manuell nachzuladen aus AssetPricing](AssetManagement_Literatur/99_NichtBeschaffbar/Manuell_nachzuladen_AssetPricing.csv) (181).

## Anlagestrategien und Asset Pricing

Der Gesamtkatalog führt den bestehenden Bestand und die erweiterte Recherche zu Anlagestrategien, Renditetreibern, Marktverhalten und Anomalien zusammen.

- [Gesamtkatalog als CSV](AssetManagement_Literatur/Recherche/Asset_Pricing/Paper_Datenbank.csv)
- [Archivbericht mit Ergebnissen, Quellen und Volltextlinks](AssetManagement_Literatur/Recherche/Asset_Pricing/Bericht_Asset_Pricing.md)
- [Nachvollziehbarer Pilotlauf für das Journal of Finance](AssetManagement_Literatur/Recherche/Asset_Pricing/JF_Suchlaeufe.csv)
