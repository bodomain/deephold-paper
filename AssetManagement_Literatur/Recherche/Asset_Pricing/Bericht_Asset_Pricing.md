# Paper-Datenbank zu Anlagestrategien und Asset Pricing

Der Gesamtkatalog umfasst **14.907 bibliografische Einträge**. Darin sind die 159 Titel der bisherigen Fondsmanagement-Auswahl enthalten. Die übrigen 14.748 Einträge wurden mit der erweiterten thematischen Suche oder der gezielten Auswahl von Referenzarbeiten erfasst.

- [Gesamtkatalog als CSV](Paper_Datenbank.csv)
- [Exakte Wortgruppe Asset Pricing](Asset_Pricing_Wortgruppe.csv)
- [Suchmuster für Anlagestrategien, Anomalien und Marktverhalten](Suchmuster.csv)
- [Rechercheabdeckung nach Journal](Journalabdeckung.csv)
- [Ergänzungen der FernUni-Journalinventur](Journal_Ergaenzungen.csv)
- [Gezielt ausgewählte Referenzarbeiten](Referenzarbeiten_Metadaten.csv)
- [Primärquellen und Recherchegrundlagen](Recherchegrundlagen.md)

## Reichweite der Suche

Für 48 von 48 Journalreihen wurden alle vom Crossref-Cursor gemeldeten Zeitschriftenartikel ab 2000 bis 2026-11-22 abgerufen. Das ergibt 99.631 DOI-Datensätze vor der thematischen Vorauswahl. Bei 25.733 Datensätzen war ein Abstract in den abgerufenen Metadaten enthalten. Bei 23 Reihen stand für diese Suche nur der Titel zur Verfügung. OpenAlex und Semantic Scholar antworteten beim Test zur Abstract-Ergänzung mit HTTP 429. Beiträge mit abweichender Terminologie und fehlenden Abstracts können daher fehlen. [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api)

Die thematischen Felder trennen Signale in Titel und Abstract. Die Vorauswahl enthält auch Treffer, deren fachliche Relevanz noch zu sichten ist. Die **60 Referenzarbeiten** wurden gezielt anhand des Sachbezugs ausgewählt. Darunter sind Grundlagen vor 2000 und eine methodische Referenz mit öffentlich bereitgestelltem Working Paper außerhalb der lizenzierten Journalreihen. Die exakte Wortgruppe „Asset Pricing“ einschließlich „Asset-Pricing“ ist bei 996 Katalogeinträgen belegt, davon 140 im *Journal of Finance*.

## Volltexte

108 neu beschaffte öffentliche Fassungen ergänzen die 91 vorhandenen PDFs. Der gemeinsame Bestand umfasst **199 geprüfte PDFs**. Für 21 priorisierte neue Titel wurde über die geprüften Quellen kein verifizierter Volltext gefunden. Ihr Einzelabruf bleibt offen. Für die übrigen Katalogeinträge ist die Einzelprüfung noch offen. Die Obergrenze von 200 bezog sich in diesem Lauf auf den gemeinsamen PDF-Bestand.

- [Download-Protokoll der Erweiterung](Volltext_Protokoll.csv)
- [Offene Einzelbeschaffung aus der erweiterten Auswahl](Volltext_Offen.csv)
- [BibTeX für alle archivierten Volltexte](Volltexte_Gesamt.bib)
- [Prüfsummen für beide PDF-Bestände](Pruefsummen_Alle_Volltexte.sha256)

Jede PDF ist über DOI, Dateipfad, Fassung und Prüfsumme nachgewiesen. Die Pfade in den CSV-Dateien und der BibTeX-Datei beziehen sich seit der Zusammenlegung der Archive (17.12.2026) auf den Ordner `AssetManagement_Literatur`; die vormals nach Assetklassen sortierten PDFs der Erweiterung liegen jetzt in den thematischen Kategorien (Zuordnung: `Zuordnung_Migration.csv` im Archiv-Root). Die FernUni-EZB liefert die Lizenzangaben auf Journalebene. Die Beschaffung nutzte öffentliche Repositorien, Autorenseiten und Forschungsunterlagen. Die FernUni untersagt automatisierte Downloads lizenzierter digitaler Medien. [Nutzungsbedingungen der FernUni](https://www.fernuni-hagen.de/bibliothek/einrichtung/regeln.shtml#nutzungsbedingungen) · [NBER-Metadatensatz](https://www.nber.org/research/data/nber-working-papers-and-chapters-metadata)

| Primäre Zuordnung neu beschaffter PDFs | Anzahl |
| --- | ---: |
| Aktien | 32 |
| Anleihen und Kredit | 17 |
| Währungen | 14 |
| Allgemein | 14 |
| Assetklassenübergreifend | 10 |
| Rohstoffe | 8 |
| Krypto | 6 |
| Immobilien | 6 |
| Derivate | 1 |
