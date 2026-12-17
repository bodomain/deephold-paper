Kontext: Der Testlauf im Journal of Finance war erfolgreich. Jetzt bauen wir das Volltext-Archiv zum Thema "Aktives Investment Management / Fondsmanagement über alle Assetklassen" über alle Journals aus, auf die wir Zugriff haben.

## Bibliothekszugang (verbindlich)
- Nutze ausschließlich den Bibliothekszugang der **FernUniversität in Hagen** (https://www.fernuni-hagen.de/bibliothek/).
- Gehe vor wie beim Testlauf im Journal of Finance: Login über die FernUni-Hagen-Bibliotheksplattform, dann DOI-Linkresolver bzw. EZB, dann Verlagsplattform.
- Falls ein Journal über die FernUni Hagen nicht zugänglich ist: als "kein Zugriff über FernUni Hagen" markieren, nicht auf andere Quellen ausweichen.
- Open-Access-Versionen (SSRN, arXiv, Repositorien, Unpaywall) sind nur als Fallback erlaubt, wenn der FernUni-Zugang nicht greift — und müssen im Protokoll als solcher gekennzeichnet werden.
- Keine Sci-Hub-ähnlichen Quellen, keine Wege außerhalb des FernUni-Zugangs oder legitimer Open-Access-Repositorien.

## Ziel
Ein vollständiges, sauber strukturiertes Volltext-Archiv mit den relevantesten Papers zum aktiven Fondsmanagement aus allen über die FernUni Hagen verfügbaren Fachzeitschriften — inklusive Download-Protokoll, Metadaten-Übersicht und einer Liste nicht beschaffbarer Paper.

## Schritt 1: Journal-Inventur
1. Ermittle über das FernUni-Hagen-Bibliotheksportal (EZB, SFX, Journalsuche), auf welche Journals du tatsächlich Zugriff hast. Prüfe insbesondere folgende Kern-Journals (und weitere, die du findest):
   - Journal of Finance
   - Review of Financial Studies
   - Journal of Financial Economics
   - Review of Finance
   - Financial Analysts Journal
   - Journal of Portfolio Management
   - Journal of Asset Management
   - Financial Markets and Portfolio Management
   - Journal of Banking & Finance
   - Journal of Financial and Quantitative Analysis
   - Review of Asset Pricing Studies
   - Journal of Investment Management
   - Journal of Empirical Finance
   - European Financial Management
   - Journal of Financial Research
   - Weitere relevante Journals, die über FernUni Hagen zugänglich sind (z. B. Management Science, Review of Economics and Statistics, Journal of Business Economics, Zeitschrift für Betriebswirtschaft, Schmalenbach Business Review)
2. Erstelle eine **Journal-Inventur-Tabelle**: Journal, Verlag, Zugriffsstatus über FernUni Hagen (Vollzugriff / Teilzugriff / kein Zugriff), abgedeckte Jahrgänge, Link zum FernUni-Portal.

## Schritt 2: Systematische Suche pro Journal
Durchsuche jedes Journal mit Voll- oder Teilzugriff über FernUni Hagen (Fokus 2000–heute; ältere nur wenn foundational) mit folgenden Stichwort-Clustern (AND/OR kombiniert, mindestens zwei Cluster pro Suchlauf):

   **Cluster A — Performance & Alpha:**
   "alpha" OR "excess return" OR "abnormal return" OR "risk-adjusted return" OR "performance evaluation" OR "performance attribution" OR "performance persistence" OR "benchmark" OR "tracking error" OR "information ratio" OR "Sharpe ratio"

   **Cluster B — Skill & Timing:**
   "manager skill" OR "managerial ability" OR "market timing" OR "security selection" OR "stock picking" OR "investment skill" OR "superior performance" OR "active share"

   **Cluster C — Fonds & Anleger:**
   "mutual fund" OR "active management" OR "active investing" OR "fund performance" OR "fund flows" OR "flow-performance" OR "redemption risk" OR "investor behavior" OR "institutional investors" OR "fund governance" OR "managerial incentives"

   **Cluster D — Assetklassen & Strategien:**
   "hedge fund" OR "bond fund" OR "fixed income" OR "equity fund" OR "alternative investments" OR "multi-asset" OR "ESG" OR "sustainable investing" OR "quantitative active" OR "smart beta"

   **Cluster E — Verhalten & Methoden:**
   "behavioral finance" OR "overconfidence" OR "sentiment" OR "herding" OR "reaching for yield" OR "machine learning" OR "artificial intelligence" OR "big data" OR "text analysis" OR "portfolio optimization"

## Schritt 3: Auswahl & Priorisierung
- Priorisierung der Treffer:
   1. Journals mit hohem Impact (JF, RFS, JFE, Review of Finance, FAJ, JPM).
   2. Papers, die Alpha/Excess Return/Skill explizit untersuchen.
   3. Empirische Substanz vor rein theoretischen oder Survey-Arbeiten.
   4. Abdeckung aller Themencluster und Assetklassen sicherstellen.
- Duplikatprüfung: DOI oder Titel bereits im Archiv (auch aus Testlauf JF) → nicht erneut aufnehmen.

## Schritt 4: Volltext-Download über FernUni Hagen
Für jedes ausgewählte Paper:
   a. Metadaten erfassen: Titel, Autoren, Jahr, Journal, Volume/Issue, Seiten, DOI.
   b. Volltextverfügbarkeit über FernUni-Hagen-Zugang prüfen (DOI-Linkresolver → Verlagsplattform).
   c. Falls nicht verfügbar: Open-Access-Fallback prüfen (SSRN, arXiv, Repositorium, Unpaywall) und als OA kennzeichnen.
   d. Falls weder noch: als "nicht beschaffbar über FernUni Hagen" markieren.
   e. PDF herunterladen, benennen: `[Jahr]_[ErstautorNachname]_[KurzTitel].pdf` (keine Sonderzeichen, max. 60 Zeichen).
   f. Im passenden Cluster-Ordner ablegen.

## Schritt 5: Ordnerstruktur

/ActiveManagement_Literatur/
00_JournalInventur_FernUniHagen/
01_Alpha_ExcessReturn/
02_Skill_Timing/
03_FundFlows_Anlegerverhalten/
04_PerformanceEvaluation_Attribution/
05_FixedIncome_Liquiditaet/
06_HedgeFunds_Alternatives/
07_Behavioral_Biases/
08_ESG_ActiveOwnership/
09_ML_AI_Fondsmanagement/
10_Foundational/
99_NichtBeschaffbar/

- Testlauf-Ordner `Test_JF` in die Cluster-Struktur überführen (bestehende Dateien wiederverwenden).
- Jedes Paper in genau einen primären Cluster; Querverweise im Protokoll vermerken.

## Schritt 6: Protokolle & Output
1. **Journal-Inventur-Tabelle** (Journal, Verlag, Zugriffsstatus über FernUni Hagen, Jahrgänge, Link).
2. **Download-Protokoll** (CSV): Nr., Titel, Autoren, Jahr, Journal, DOI, Themencluster, Assetklasse(n), Beschaffungsweg (FernUni Verlag / FernUni OA / externes OA-Repositorium / nicht beschaffbar), Dateiname/Pfad, Status (Erfolg / Fehlgeschlagen / Teilweise), ggf. Fehlermeldung.
3. **Metadaten-Übersicht** (CSV): Titel, Autoren, Jahr, Journal, DOI, Abstract (max. 3 Sätze), Themencluster, Assetklasse(n).
4. **Liste nicht beschaffbarer Paper** mit Grund und Vorschlag (Fernleihe über FernUni Hagen, Autor kontaktieren, Preprint suchen).
5. **BibTeX-Export** aller beschafften Paper.
6. **Zusammenfassung**: Anzahl Journals durchsucht, Kandidaten, erfolgreich beschafft, nicht beschaffbar, Verteilung auf Cluster und Assetklassen, verwendete Suchstrings pro Journal.
7. **Workflow-Feedback**: Technische Probleme mit dem FernUni-Zugang (Login, Linkresolver, Captcha, Embargo), Verbesserungsvorschläge.

## Regeln
- Ausschließlich FernUni-Hagen-Bibliothekszugang; Open Access nur als gekennzeichneter Fallback.
- Keine Sci-Hub-ähnlichen Quellen.
- Erfinde keine Paper, DOIs oder Dateien. Fehlschläge ehrlich protokollieren.
- Bei Login-/Captcha-Problemen: als "manuell nachzuladen" markieren und weitermachen.
- Keine Duplikate (DOI- und Titelprüfung vor jedem Download).
- Tabellen als CSV, nicht als Fließtext.

## Vorgehen
1. Journal-Inventur über das FernUni-Hagen-Portal erstellen und mir kurz zur Freigabe zeigen, bevor du mit den Suchen beginnst.
2. Nach Freigabe: Suchen, Auswahl, Download, Ablage, Protokolle.
3. Am Ende alle Outputs (Schritt 6) liefern.

Starte jetzt mit Schritt 1 (Journal-Inventur über FernUni Hagen).
