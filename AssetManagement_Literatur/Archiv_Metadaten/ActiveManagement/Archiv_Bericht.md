# Volltext-Archiv zum aktiven Investmentmanagement

**91 von 159 ausgewählten Studien liegen als geprüfte PDF-Datei vor.** Zehn Verlagsfassungen wurden aus dem Pilotbestand übernommen. 81 Fassungen stammen aus öffentlichen Quellen. Die zweite Beschaffungsrunde ergänzte 43 PDFs durch eine Titelnachsuche in OpenAlex und gezielte Recherche bei Hochschulen, Forschungseinrichtungen und Fachkonferenzen. Für 68 Titel ist die manuelle Beschaffung offen.

- [Journal-Inventur](00_JournalInventur/JournalInventur.csv)
- [Bericht zur systematischen Suche](Recherche/Bericht_Schritt_2.md)
- [Suchstrings und Trefferzahlen pro Journal](Recherche/Suchlaeufe.csv)
- [Priorisierte Auswahl](Auswahl/Priorisierte_Auswahl.csv)
- [Download-Protokoll](Download_Protokoll.csv)
- [Metadaten](Metadaten.csv)
- [Manuelle Beschaffungsliste](99_NichtBeschaffbar/Manuell_nachzuladen.csv)
- [BibTeX der vorhandenen Volltexte](Archiv.bib)
- [Prüfsummen der vorhandenen PDFs](Pruefsummen.sha256)

In 26 Journalreihen wurden 705 eindeutige DOI-Treffer erfasst. Der erste Kandidatenpool umfasste 148 Arbeiten. Die priorisierte Auswahl aus 21 Journalreihen berücksichtigt zusätzliche verifizierte Treffer zur Abdeckung von Assetklassen. In 9 Journalreihen gab es Verlagsabfragen. Für 17 Journalreihen stützte sich die Suche auf Metadaten. 55 Suchläufe scheiterten technisch. Der Bericht zu Schritt 2 erläutert die Suchabdeckung. Jede Datei liegt genau einmal im Primärcluster. Querverweise, Dateipfade und Fassungen stehen im Protokoll.

Die BibTeX-Einträge zitieren die Journalpublikation. Die PDF-Datei kann ein früheres Manuskript sein. Die Fassung steht im BibTeX-Feld `note` und in der Protokollspalte `Fassung`. Die Metadatenübersicht enthält 158 quellenbasierte Kurzfassungen.

## Themenabdeckung

| Themencluster | Ausgewählt | PDF vorhanden |
| --- | ---: | ---: |
| 09_Fonds_Skill_Timing_Alpha | 7 | 2 |
| 09_Fonds_Skill_Timing_Alpha | 31 | 20 |
| 11_FundFlows_Anlegerverhalten | 14 | 9 |
| 10_PerformanceEvaluation_Attribution | 19 | 11 |
| 13_FixedIncome_Fonds_Liquiditaet | 21 | 14 |
| 14_HedgeFunds_PrivateEquity_Alternative | 26 | 14 |
| 12_Behavioral_Biases_Sentiment | 12 | 5 |
| 15_ESG_ActiveOwnership | 17 | 9 |
| 16_ML_AI_Portfolio | 9 | 5 |
| 10_PerformanceEvaluation_Attribution | 3 | 2 |

## Assetklassen und Anlagesegmente

Mehrfachzuordnungen sind möglich.

| Zuordnung | Ausgewählt | PDF vorhanden |
| --- | ---: | ---: |
| Aktien | 64 | 40 |
| Aktienfonds | 40 | 21 |
| Hedgefonds | 24 | 10 |
| Unternehmensanleihen | 22 | 16 |
| Alternative Anlagen | 21 | 10 |
| Fixed Income | 17 | 13 |
| Institutionelle Mandate | 14 | 9 |
| ESG | 5 | 2 |
| Anleihefonds | 3 | 2 |
| Private Equity | 3 | 3 |
| Anleihen | 2 | 0 |
| Immobilien | 2 | 1 |
| Multi-Asset | 2 | 0 |
| Rohstoffe | 2 | 0 |
| Internationale Aktien | 1 | 0 |
| Währungen | 1 | 1 |
| Internationale Anleihen | 1 | 1 |
| Investmentfonds | 1 | 0 |
| Risk Arbitrage | 1 | 0 |
| ETFs | 1 | 0 |
| Institutionelle Einzelmandate | 1 | 1 |
| Aktive ETFs | 1 | 0 |
| CTA | 1 | 1 |
| Managed Futures | 1 | 1 |
| Liquid Alternatives | 1 | 0 |
| Schwellenländer | 1 | 0 |
| Assetklassenübergreifend | 1 | 1 |

## Beschaffungsweg und technische Befunde

Die FernUni untersagt den automatisierten Download lizenzierter digitaler Medien und das systematische Herunterladen größerer Datenmengen. Der Abruf ergänzte den Pilotbestand daher mit öffentlich bereitgestellten Fassungen. [Nutzungsbedingungen der FernUni](https://www.fernuni-hagen.de/bibliothek/einrichtung/regeln.shtml#nutzungsbedingungen)

Die Volltextsuche nutzte OpenAlex, NBER, Autorenseiten und weitere institutionelle Quellen. Titel, Erstautor, Dateiformat und Prüfsumme wurden vor der Übernahme kontrolliert. Die Prüfsummen des Pilotbestands wurden beim Verschieben verifiziert. [NBER-Metadatensatz](https://www.nber.org/research/data/nber-working-papers-and-chapters-metadata)

Zu nicht gespeicherten Volltexten enthält die manuelle Liste DOI, den FernUni-EZB-Einstieg, die Jahrgangsabdeckung laut EZB und den vorgesehenen Dateipfad. Sie unterscheidet fehlende öffentliche Funde von technisch offenen Abrufen. Ein Protokollstatus `Teilweise` bedeutet vorhandene Metadaten bei offenem Volltext. Der individuelle Bibliothekszugang ist für diese Titel noch zu prüfen. Öffentliche Links zu SSRN lieferten häufig HTTP 403. Einige institutionelle Seiten lieferten HTML, einen gesperrten Zugriff oder ein nicht sicher identifizierbares Dokument. Die einzelnen Befunde stehen in den Abrufnachweisen.

Bei künftigen Läufen können DOI-basierte OA-Prüfung und Suche in fachlichen Repositorien bereits vor der endgültigen Auswahl laufen. Dadurch lässt sich sichtbarer machen, bei welchen priorisierten Titeln ein Einzelabruf nötig ist.

Für die weitere Beschaffung kann die manuelle Liste der Priorität nach abgearbeitet werden. Bei einem lizenzierten Titel erfolgt der Einzelabruf durch die berechtigte Person. Bei einer Jahrgangslücke kommen Fernleihe, ein autorisiertes Repositorium oder eine Anfrage beim Autor infrage. Die historischen Testlauf-Protokolle liegen unter `Test_JF`. Die aktuellen Dateipfade stehen im Download-Protokoll des Archivs.
