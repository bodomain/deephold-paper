Kontext: Du hast Zugriff auf das Journal of Finance (JF) über den Bibliothekszugang. Wir machen einen Testlauf für den Aufbau eines Volltext-Archivs zum Thema "Aktives Investment Management / Fondsmanagement". Der Test ist bewusst klein gehalten — Ziel ist es, den Workflow zu validieren, nicht die vollständige Literatur zu beschaffen.

## Auftrag für diesen Testlauf
1. Durchsuche das Journal of Finance (alle Jahrgänge, Fokus 2000–heute; ältere nur wenn foundational) nach Papers, die für aktives Fondsmanagement relevant sind. Nutze die JF-Suche mit folgenden Stichwort-Clustern (AND/OR kombiniert, Synonyme und Varianten einschließen):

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

   Kombiniere mindestens zwei Cluster pro Suchlauf (z. B. A AND C, B AND D), um die Treffermenge sinnvoll zu begrenzen.

2. Wähle die **10 relevantesten Treffer** aus. Kriterien: klarer Bezug zu aktivem Management/Fondsmanagement, empirische oder theoretische Substanz, JF-Publikation. Priorisiere Papers, die Alpha/Excess Return/Skill explizit untersuchen.

3. Für jedes der 10 Paper:
   a. Erfasse Metadaten: Titel, Autoren, Jahr, Volume/Issue, Seiten, DOI.
   b. Prüfe die Volltextverfügbarkeit über den Bibliothekszugang (DOI-Linkresolver → Verlagsplattform).
   c. Lade das PDF herunter, falls verfügbar.
   d. Benenne die Datei konsistent: `[Jahr]_[ErstautorNachname]_[KurzTitel].pdf` (keine Sonderzeichen, max. 60 Zeichen).
   e. Lege die Datei im Ordner `/ActiveManagement_Literatur/Test_JF/` ab.
4. Erstelle ein **Download-Protokoll** als Tabelle mit den Spalten:
   - Nr., Titel, Autoren, Jahr, DOI, Themencluster (grob: Alpha/Excess Return, Skill/Timing, Fund Flows, Performance Evaluation, Hedge Funds, Institutional Investors, Sonstiges), Beschaffungsweg (Verlag / OA / nicht verfügbar), Dateiname, Status (Erfolg / Fehlgeschlagen / Teilweise), ggf. Fehlermeldung.
5. Erstelle eine **Metadaten-Übersicht** (CSV) mit Titel, Autoren, Jahr, DOI, Abstract (max. 3 Sätze), Themencluster.

## Output für diesen Testlauf
1. Kurze Zusammenfassung: Wie viele Treffer insgesamt, wie viele davon heruntergeladen, wie viele nicht beschaffbar, Verteilung auf Themencluster. Nenne die verwendeten Suchstrings.
2. Die Liste der 10 Paper (Tabelle).
3. Das Download-Protokoll.
4. Die Metadaten-Übersicht (CSV).
5. Kurzes **Feedback zum Workflow**: Wo gab es technische Probleme (Login, Linkresolver, Captcha, PDF-Sperren)? Was hat gut funktioniert? Was sollte beim Vollausbau anders gemacht werden?

## Regeln
- Nur legale Beschaffungswege über den Bibliothekszugang. Keine Sci-Hub-ähnlichen Quellen.
- Erfinde keine Paper, DOIs oder Dateien. Wenn ein Download fehlschlägt, protokolliere es ehrlich mit Grund.
- Bei Login-/Captcha-Problemen: markiere als "manuell nachzuladen" und mache mit dem nächsten Paper weiter — nicht abbrechen.
- Keine Duplikate: Prüfe vor dem Download, ob DOI oder Titel bereits im Ordner vorhanden ist.
- Halte die Ausgabe kompakt — dieser Testlauf dient der Workflow-Validierung, nicht der inhaltlichen Tiefe.

Starte jetzt mit der Suche im Journal of Finance und liefere die Ergebnisse in der beschriebenen Struktur.
