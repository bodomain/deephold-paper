# Testlauf Journal of Finance: Aktives Fondsmanagement

Stand: 22. November 2026. **10/10 Verlags-PDFs erfolgreich gespeichert; 0 nicht beschaffbar; keine Duplikate.** Neun Artikel stammen aus 2000–2022; Carhart (1997) ist die begründete Grundlagen-Ausnahme für Performance-Persistenz und die Momentumkontrolle in Alpha-Tests.

## Suche und Umfang

Sieben tatsächlich ausgeführte JF-Suchläufe meldeten **2.626 Treffer einschließlich Überschneidungen**. Aus jeweils höchstens 20 relevanzsortierten Ergebnissen wurden **125 Ergebniszeilen und 78 eindeutige DOI/Titel** nach Titel gesichtet. Alle zehn ausgewählten Arbeiten sind in diesen Ergebnissen nachgewiesen. Die vollständigen Treffermengen wurden im kleinen Testlauf nicht auspaginiert; eine eindeutige Gesamtzahl über alle Treffer aller Suchläufe wurde deshalb nicht ermittelt. Die zehn sind eine fachlich priorisierte Kernauswahl, keine bibliometrisch berechnete Rangliste.

Die Suche war auf **The Journal of Finance, Serienkennung 15406261**, alle Jahrgänge, beschränkt. Der Zeitfokus ab 2000 wurde bei der Auswahl angewandt. Zunächst wurden die fünf vollständigen Clusterpaare durchsucht; zwei fokussierte Nachsuchen prüften besonders passende Kandidaten. Die Ergebnisse sind Titel-Screening, keine Volltextbewertung sämtlicher 78 Titel.

| Suchlauf | Cluster | Wiley-Treffer | Abgerufene Ergebnisse |
| --- | --- | --- | --- |
| 1 | A AND C | 1100 | 20 |
| 2 | A AND D | 549 | 20 |
| 3 | B AND C | 349 | 20 |
| 4 | B AND D | 162 | 20 |
| 5 | C AND E | 420 | 20 |
| 6 | A AND C, fokussiert | 5 | 5 |
| 7 | B AND C, fokussiert | 41 | 20 |

Die Trefferzahlen sind Suchstand und können sich ändern. Die Addition zählt Treffer mehrfach, wenn sie in mehreren Suchläufen vorkommen. [Suchläufe mit vollständigen Suchstrings und URLs](Suchlaeufe.csv), [78 eindeutige gesichtete Titel](Suchtreffer.csv), dazu die sieben gespeicherten Abfrageergebnisse `suche_*.json` als Nachweise.

### Verwendete Suchstrings

Alle fünf Cluster enthalten die vom Auftrag genannten Begriffe. Anführungszeichen bezeichnen Phrasen; OR verbindet Varianten und AND die Themencluster.

1. **A AND C** (1100 Treffer):

```text
("alpha" OR "excess return" OR "abnormal return" OR "risk-adjusted return" OR "performance evaluation" OR "performance attribution" OR "performance persistence" OR "benchmark" OR "tracking error" OR "information ratio" OR "Sharpe ratio") AND ("mutual fund" OR "active management" OR "active investing" OR "fund performance" OR "fund flows" OR "flow-performance" OR "redemption risk" OR "investor behavior" OR "institutional investors" OR "fund governance" OR "managerial incentives")
```

2. **A AND D** (549 Treffer):

```text
("alpha" OR "excess return" OR "abnormal return" OR "risk-adjusted return" OR "performance evaluation" OR "performance attribution" OR "performance persistence" OR "benchmark" OR "tracking error" OR "information ratio" OR "Sharpe ratio") AND ("hedge fund" OR "bond fund" OR "fixed income" OR "equity fund" OR "alternative investments" OR "multi-asset" OR "ESG" OR "sustainable investing" OR "quantitative active" OR "smart beta")
```

3. **B AND C** (349 Treffer):

```text
("manager skill" OR "managerial ability" OR "market timing" OR "security selection" OR "stock picking" OR "investment skill" OR "superior performance" OR "active share") AND ("mutual fund" OR "active management" OR "active investing" OR "fund performance" OR "fund flows" OR "flow-performance" OR "redemption risk" OR "investor behavior" OR "institutional investors" OR "fund governance" OR "managerial incentives")
```

4. **B AND D** (162 Treffer):

```text
("manager skill" OR "managerial ability" OR "market timing" OR "security selection" OR "stock picking" OR "investment skill" OR "superior performance" OR "active share") AND ("hedge fund" OR "bond fund" OR "fixed income" OR "equity fund" OR "alternative investments" OR "multi-asset" OR "ESG" OR "sustainable investing" OR "quantitative active" OR "smart beta")
```

5. **C AND E** (420 Treffer):

```text
("mutual fund" OR "active management" OR "active investing" OR "fund performance" OR "fund flows" OR "flow-performance" OR "redemption risk" OR "investor behavior" OR "institutional investors" OR "fund governance" OR "managerial incentives") AND ("behavioral finance" OR "overconfidence" OR "sentiment" OR "herding" OR "reaching for yield" OR "machine learning" OR "artificial intelligence" OR "big data" OR "text analysis" OR "portfolio optimization")
```

6. **A AND C, fokussiert** (5 Treffer):

```text
("alpha" OR "excess return" OR "performance evaluation") AND ("mutual fund" OR "fund performance") AND "Luck versus Skill"
```

7. **B AND C, fokussiert** (41 Treffer):

```text
("manager skill" OR "market timing" OR "security selection" OR "stock picking" OR "managerial ability") AND ("mutual fund" OR "active management") AND ("Judging Fund Managers" OR "Industry Concentration" OR "Timing Ability")
```

## Auswahl und Themenverteilung

Priorisiert wurden der direkte Bezug zu aktiven Fonds, explizite Alpha-/Skill-Tests, methodische oder empirische Substanz und die bestätigte JF-Publikation. Die Auswahl deckt die gegensätzlichen Bootstrap-Befunde und ihre spätere Neubewertung, False Discovery, zeitabhängigen Skill, Timing, Attribution und Persistenz ab. Der Schwerpunkt liegt auf aktiven Aktienfonds; der Pilot deckt nicht sämtliche Assetklassen ab.

| Themencluster | Primärzuordnung, ohne Überschneidung | Mehrfachzuordnung |
| --- | --- | --- |
| Alpha/Excess Return | 1 | 8 |
| Skill/Timing | 4 | 6 |
| Performance Evaluation | 5 | 6 |
| Fund Flows | 0 | 0 |
| Hedge Funds | 0 | 0 |
| Institutional Investors | 0 | 0 |
| Sonstiges | 0 | 0 |

## Liste der zehn Papers

| Nr. | Titel / Verlagsnachweis | Autoren | Jahr | Band(Heft), Seiten | DOI | Primärcluster |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | [Luck versus Skill in the Cross-Section of Mutual Fund Returns](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2010.01598.x) | Eugene F. Fama; Kenneth R. French | 2010 | 65(5), 1915-1947 | [10.1111/j.1540-6261.2010.01598.x](https://doi.org/10.1111/j.1540-6261.2010.01598.x) | Alpha/Excess Return |
| 2 | [Can Mutual Fund “Stars” Really Pick Stocks? New Evidence from a Bootstrap Analysis](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2006.01015.x) | Robert Kosowski; Allan Timmermann; Russ Wermers; Hal White | 2006 | 61(6), 2551-2595 | [10.1111/j.1540-6261.2006.01015.x](https://doi.org/10.1111/j.1540-6261.2006.01015.x) | Skill/Timing |
| 3 | [False Discoveries in Mutual Fund Performance: Measuring Luck in Estimated Alphas](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2009.01527.x) | Laurent Barras; Olivier Scaillet; Russ Wermers | 2010 | 65(1), 179-216 | [10.1111/j.1540-6261.2009.01527.x](https://doi.org/10.1111/j.1540-6261.2009.01527.x) | Performance Evaluation |
| 4 | [Luck versus Skill in the Cross Section of Mutual Fund Returns: Reexamining the Evidence](https://onlinelibrary.wiley.com/doi/10.1111/jofi.13123) | Campbell R. Harvey; Yan Liu | 2022 | 77(3), 1921-1966 | [10.1111/jofi.13123](https://doi.org/10.1111/jofi.13123) | Performance Evaluation |
| 5 | [Time-Varying Fund Manager Skill](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12084) | Marcin Kacperczyk; Stijn van Nieuwerburgh; Laura Veldkamp | 2014 | 69(4), 1455-1484 | [10.1111/jofi.12084](https://doi.org/10.1111/jofi.12084) | Skill/Timing |
| 6 | [Mutual Fund Performance: An Empirical Decomposition into Stock-Picking Talent, Style, Transactions Costs, and Expenses](https://onlinelibrary.wiley.com/doi/10.1111/0022-1082.00263) | Russ Wermers | 2000 | 55(4), 1655-1695 | [10.1111/0022-1082.00263](https://doi.org/10.1111/0022-1082.00263) | Performance Evaluation |
| 7 | [Judging Fund Managers by the Company They Keep](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2005.00756.x) | Randolph B. Cohen; Joshua D. Coval; Ľuboš Pástor | 2005 | 60(3), 1057-1096 | [10.1111/j.1540-6261.2005.00756.x](https://doi.org/10.1111/j.1540-6261.2005.00756.x) | Performance Evaluation |
| 8 | [On the Industry Concentration of Actively Managed Equity Mutual Funds](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2005.00785.x) | Marcin Kacperczyk; Clemens Sialm; Lu Zheng | 2005 | 60(4), 1983-2011 | [10.1111/j.1540-6261.2005.00785.x](https://doi.org/10.1111/j.1540-6261.2005.00785.x) | Skill/Timing |
| 9 | [On the Timing Ability of Mutual Fund Managers](https://onlinelibrary.wiley.com/doi/10.1111/0022-1082.00356) | Nicolas P. B. Bollen; Jeffrey A. Busse | 2001 | 56(3), 1075-1094 | [10.1111/0022-1082.00356](https://doi.org/10.1111/0022-1082.00356) | Skill/Timing |
| 10 | [On Persistence in Mutual Fund Performance](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.1997.tb03808.x) | Mark M. Carhart | 1997 | 52(1), 57-82 | [10.1111/j.1540-6261.1997.tb03808.x](https://doi.org/10.1111/j.1540-6261.1997.tb03808.x) | Performance Evaluation |

Metadaten stammen aus den jeweils verlinkten finalen Wiley-Fassungen. Maßgeblich sind Heft-/Zitationsjahr und Originalseiten, nicht nachträgliche Online-Daten alter Artikel. So ist Wermers **2000, 1655–1695**; Kosowski et al. ist **2006**, obwohl Wiley ein späteres Online-Datum nennt. Die PDF-Seitenzahlen wurden mit der Länge der bibliografischen Seitenintervalle abgeglichen.

[Metadaten-CSV](Metadaten.csv) enthält alle Autoren, Jahr, DOI, deutsche Abstract-Paraphrase mit höchstens drei Sätzen, Themen, Volume/Issue/Seiten und Dateiname. [Recherchebegründung mit Inhaltsangaben](../../recherche_auswahl.md).

## Download-Protokoll

Beschaffungsweg für jede Datei: **DOI-Linkresolver (`doi.org`) → Wiley → authentifizierter Bibliothekszugang → PDF-Link der Verlagsseite → PDF-Datenstrom**. Die Resolver-Ziele, Weiterleitungen, Verlagsmetadaten, Abrufzeitpunkte, tatsächlichen Download-URLs, Dateigrößen und SHA-256-Prüfsummen sind in [download_details.json](download_details.json) dokumentiert. Ein HTTP 403 beim abschließenden, unangemeldeten Resolver-Aufruf bedeutete keinen fehlgeschlagenen PDF-Zugriff: Der nachfolgende Download erfolgte mit der bestehenden Bibliothekssitzung. OA kennzeichnet Harvey/Liu (2022), das ebenfalls direkt von Wiley bezogen wurde.

| Nr. | Titel | Autoren | Jahr | DOI | Themencluster | Beschaffungsweg | Dateiname | Status | Fehlermeldung |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Luck versus Skill in the Cross-Section of Mutual Fund Returns | Eugene F. Fama; Kenneth R. French | 2010 | 10.1111/j.1540-6261.2010.01598.x | Alpha/Excess Return; Skill/Timing | Verlag | [2010_Fama_Luck_versus_Skill.pdf](2010_Fama_Luck_versus_Skill.pdf) | Erfolg | — |
| 2 | Can Mutual Fund “Stars” Really Pick Stocks? New Evidence from a Bootstrap Analysis | Robert Kosowski; Allan Timmermann; Russ Wermers; Hal White | 2006 | 10.1111/j.1540-6261.2006.01015.x | Alpha/Excess Return; Skill/Timing | Verlag | [2006_Kosowski_Mutual_Fund_Stars.pdf](2006_Kosowski_Mutual_Fund_Stars.pdf) | Erfolg | — |
| 3 | False Discoveries in Mutual Fund Performance: Measuring Luck in Estimated Alphas | Laurent Barras; Olivier Scaillet; Russ Wermers | 2010 | 10.1111/j.1540-6261.2009.01527.x | Alpha/Excess Return; Performance Evaluation | Verlag | [2010_Barras_False_Discoveries.pdf](2010_Barras_False_Discoveries.pdf) | Erfolg | — |
| 4 | Luck versus Skill in the Cross Section of Mutual Fund Returns: Reexamining the Evidence | Campbell R. Harvey; Yan Liu | 2022 | 10.1111/jofi.13123 | Performance Evaluation; Alpha/Excess Return | OA | [2022_Harvey_Luck_versus_Skill_Reexamining.pdf](2022_Harvey_Luck_versus_Skill_Reexamining.pdf) | Erfolg | — |
| 5 | Time-Varying Fund Manager Skill | Marcin Kacperczyk; Stijn van Nieuwerburgh; Laura Veldkamp | 2014 | 10.1111/jofi.12084 | Skill/Timing; Alpha/Excess Return | Verlag | [2014_Kacperczyk_Time_Varying_Skill.pdf](2014_Kacperczyk_Time_Varying_Skill.pdf) | Erfolg | — |
| 6 | Mutual Fund Performance: An Empirical Decomposition into Stock-Picking Talent, Style, Transactions Costs, and Expenses | Russ Wermers | 2000 | 10.1111/0022-1082.00263 | Performance Evaluation; Alpha/Excess Return | Verlag | [2000_Wermers_Performance_Decomposition.pdf](2000_Wermers_Performance_Decomposition.pdf) | Erfolg | — |
| 7 | Judging Fund Managers by the Company They Keep | Randolph B. Cohen; Joshua D. Coval; Ľuboš Pástor | 2005 | 10.1111/j.1540-6261.2005.00756.x | Performance Evaluation; Skill/Timing | Verlag | [2005_Cohen_Judging_Fund_Managers.pdf](2005_Cohen_Judging_Fund_Managers.pdf) | Erfolg | — |
| 8 | On the Industry Concentration of Actively Managed Equity Mutual Funds | Marcin Kacperczyk; Clemens Sialm; Lu Zheng | 2005 | 10.1111/j.1540-6261.2005.00785.x | Skill/Timing; Alpha/Excess Return | Verlag | [2005_Kacperczyk_Industry_Concentration.pdf](2005_Kacperczyk_Industry_Concentration.pdf) | Erfolg | — |
| 9 | On the Timing Ability of Mutual Fund Managers | Nicolas P. B. Bollen; Jeffrey A. Busse | 2001 | 10.1111/0022-1082.00356 | Skill/Timing; Performance Evaluation | Verlag | [2001_Bollen_Timing_Ability.pdf](2001_Bollen_Timing_Ability.pdf) | Erfolg | — |
| 10 | On Persistence in Mutual Fund Performance | Mark M. Carhart | 1997 | 10.1111/j.1540-6261.1997.tb03808.x | Performance Evaluation; Alpha/Excess Return | Verlag | [1997_Carhart_Performance_Persistence.pdf](1997_Carhart_Performance_Persistence.pdf) | Erfolg | — |

[Download-Protokoll als CSV](Download_Protokoll.csv). Vor jedem Download wurden bereits vorhandene DOI/Titel sowie vorhandene PDF-Texte kontrolliert. Alle zehn Dateinamen sind ASCII, höchstens 60 Zeichen lang und folgen `Jahr_Erstautor_KurzTitel.pdf`. Jede Datei wurde als echte PDF geöffnet; Artikel-Titel und erwartete Seitenzahl stimmen überein. [Prüfsummen](Pruefsummen.sha256).

## Feedback zum Workflow

- **Login:** Die manuell abgeschlossene FernUni-EZproxy-Anmeldung wurde weiterverwendet. Im Pilot war keine erneute Anmeldung und kein CAPTCHA nötig. Login-/CAPTCHA-Probleme würden als „manuell nachzuladen“ protokolliert und die übrigen Titel weiterbearbeitet.
- **Linkresolver:** Alle zehn DOIs führten auf Wiley. Der separate Zugriff auf die öffentliche Verlagsseite kann HTTP 403 liefern; die authentifizierte Verlagsseite war für sämtliche ausgewählten Artikel zugänglich.
- **PDF:** Der normale UI-Download war im vorausgehenden Zugangstest hängen geblieben. Wiley liefert unter `/doi/pdf/…` teilweise einen HTML-Viewer. Der darin ausgewiesene `/doi/pdfdirect/…`-Datenstrom funktionierte in derselben angemeldeten Sitzung für alle zehn PDFs. Keine PDF-Sperre bei den ausgewählten Artikeln.
- **Suche:** Ein Versuch mit 100 Ergebnissen pro Seite scheiterte am Zeitlimit von `Runtime.evaluate`. Mit 20 Ergebnissen pro Seite wurden die sieben dokumentierten Abfragen erfolgreich abgeschlossen. Der erfolglose Größenversuch zählt nicht als zusätzliche abgeschlossene Suche.
- **Metadaten:** Heftjahr, Online-Datum und Working-Paper-Fassung müssen auseinandergehalten werden. Berk/Green wurde nach Primärquellenprüfung ausgeschlossen, weil das Paper im *Journal of Political Economy* erschien; Harvey/Liu ergänzt die methodische Neubewertung. Eine ergänzende Crossref-Abfrage der Hintergrundrecherche traf HTTP 429; Wiley und die PDFs ermöglichten die Prüfung.
- **Vollausbau:** Kleine Ergebnisseiten vollständig auslesen, Suchläufe mit Datum/Parametern speichern und DOI-basiert zusammenführen. Die Screening-Entscheidung mit Grund erfassen, weitere Fonds-/Assetklassen gezielt ergänzen und bei neueren Replikationen prüfen, welche älteren Befunde sie verändern. Eine DOI-eindeutige Metadatentabelle, Dateiprüfsummen und eine manuelle Nachlade-Warteschlange machen spätere Aktualisierungen nachvollziehbar; erfolgreiche Dateien wiederverwenden.
- **Ablage:** Der im Prompt wörtlich genannte Pfad `/AssetManagement_Literatur/Test_JF/` ist wegen fehlender Schreibrechte im System-Hauptverzeichnis nicht anlegbar. Alle Ergebnisse liegen daher im vereinbarten Arbeitsordner unter `/home/user/Desktop/paper-database/AssetManagement_Literatur/Test_JF/`.

Die Beschaffung erfolgte ausschließlich über die regulären DOI-/Wiley-/Bibliothekswege. Es wurden keine Zugangsdaten exportiert oder in die Projektdateien aufgenommen. Die Skripte unter `../../scripts/` dokumentieren das Vorgehen; eine spätere Wiederholung benötigt eine gültige Bibliothekssitzung und den dann aktuellen Browseranschluss.
