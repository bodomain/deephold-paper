# Fortschrittsbericht — Verlagsdownload-Lauf 15.12.2026

Automatisierter Abruf der im November als "Manuell offen" markierten Papers
über den FernUni-Hagen-ub-proxy (DOI-Resolver → Verlagsplattform), gesteuert
im eingelogten Browser.

## Ergebnis

- 68 offene Kandidaten durchlaufen
- **47 erfolgreich heruntergeladen** (alle als gültige PDFs geprüft, in Cluster sortiert, SHA256 protokolliert, BibTeX ergänzt)
- **21 verbleibend**: Verlags-PDF-Abruf durch Bot-Schutz/Sicherheitsprüfung blockiert → in `99_NichtBeschaffbar/Manuell_nachzuladen.csv` mit Direktlink über den FernUni-Proxy

Archivstand nach diesem Lauf: **138 Volltexte** (vorher 91) bei 159 Auswahl-Papers = 87 % Deckung.

## Funktionierende Verlagswege (automatisch)

| Verlag/Publikation | Weg | Treffer |
|---|---|---|
| Elsevier / ScienceDirect | Artikelseite → `pdfft`-Link → PDF | 20 |
| Wiley (JF, JFQA, JFR, EFМ, FAJ via TandF) | `/doi/pdfdirect/…` | 17 |
| Taylor & Francis (FAJ 2025+, JFIM) | `/doi/pdf/…` | 5 |
| Wiley-Sonstige (Fire, Quant. Finance) | `/doi/pdfdirect/…` | 5 |

## Blockierte Wege (Gründe)

- **OUP (RFS, RoF, RAPS)**: `/doi/pdf/` liefert Sicherheitsprüfung statt PDF — 8 Kandidaten
- **INFORMS (Management Science)**: Redirect/Session-Problematik — 4 Kandidaten
- **pm-research.com (JFI, JAI)**: Institutioneller Login nötig — 2 Kandidaten
- **Cambridge JFEE**: Paywall-Antwortseite — 1 Kandidat
- **Springer / zbw (JBE)**: Captcha — 1 Kandidat
- **Legacy-DOIs JF 1996/2001**: PDF nicht über aktuellen Wiley-Pfad erreichbar — 2 Kandidaten
- **Lawrence Erlbaum/alt (J. Sustainable Finance älter)**: 1 Kandidat

Für alle Blockierten: manueller Abruf im sichtbaren Browser mit eigenem
Login möglich; der `Naechster_Schritt`-Link in der CSV führt direkt
Proxy-umwickelt auf die Verlagsseite.

## Workflow-Feedback (für prompt.md-Punkt 6.7)

1. Der ub-proxy funktioniert sitzungsgebunden; reine curl-Replays ohne Browser-Cookies werden abgewehrt. Automatisierung braucht den echten Browserkontext (In-Page-Fetch).
2. ScienceDirect-PDF-URLs sind schema-abhängig (`…/pii/<PII>/pdfft`), nicht aus dem DOI ableitbar — Link muss aus der Artikelseite gelesen werden.
3. Wiley akzeptiert `pdfdirect` ohne Captcha, OUP nicht — OUP blockt automatisierte PDF-Requests systematisch (429/Sicherheitsseite), auch im Browserkontext nach navigierter Artikelseite.
4. Embargos spielten keine Rolle (ältere Jahrgänge überwiegend frei; Nationallizenzen griffen wie in der Inventur dokumentiert).
5. ~2 s Pause pro Abruf wurde von keinem Verlag bemängelt; aggressiveres Taktverhalten wurde nicht getestet.
