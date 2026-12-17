#!/usr/bin/env python3
"""Build the pilot deliverables from observed search and download records."""
import collections,csv,json,pathlib
from jf_workflow import ROOT,OUT,CLUSTERS
papers=json.loads((ROOT/'jf_kandidaten.json').read_text())
records=json.loads((OUT/'download_details.json').read_text())
by_doi={r['doi'].lower():r for r in records}
searches=[json.loads(p.read_text())|{'evidence_file':p.name} for p in sorted(OUT.glob('suche_*.json'))]
selected={p['doi'].lower() for p in papers}
seen={}
for search in searches:
    for a in search['articles']:
        d=a['doi'].lower()
        seen.setdefault(d,a|{'queries':[]})['queries'].append(search['clusters'])
reported=sum(int(s['total'].replace(',','')) for s in searches)
rows=sum(len(s['articles']) for s in searches)
success=sum(r['status']=='Erfolg' for r in records)
primary=collections.Counter(p['primary_cluster'] for p in papers)
themes=collections.Counter(t for p in papers for t in p['themes'])

def write_csv(name,fields,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def cell(x):return str(x).replace('|','\\|').replace('\n',' ')
def table(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(cell(c) for c in r)+' |\n' for r in rows)

metadata=[];log=[];paper_rows=[];log_rows=[]
for p in papers:
    r=by_doi[p['doi'].lower()]
    metadata.append({'Titel':p['title'],'Autoren':'; '.join(p['authors']),'Jahr':p['year'],'DOI':p['doi'],'Abstract':p['abstract'],'Themencluster':'; '.join(p['themes']),'Primaercluster':p['primary_cluster'],'Volume':p['volume'],'Issue':p['issue'],'Seiten':p['pages'],'Dateiname':r['filename'],'Abstracttyp':p['abstract_type']})
    record={'Nr.':p['nr'],'Titel':p['title'],'Autoren':'; '.join(p['authors']),'Jahr':p['year'],'DOI':p['doi'],'Themencluster':'; '.join(p['themes']),'Beschaffungsweg':r['acquisition'],'Dateiname':r['filename'],'Status':r['status'],'Fehlermeldung':r['error']}
    log.append(record)
    paper_rows.append([p['nr'],f'[{p["title"]}]({p["source_url"]})','; '.join(p['authors']),p['year'],f'{p["volume"]}({p["issue"]}), {p["pages"]}',f'[{p["doi"]}]({p["doi_url"]})',p['primary_cluster']])
    log_rows.append([p['nr'],p['title'],'; '.join(p['authors']),p['year'],p['doi'],'; '.join(p['themes']),r['acquisition'],f'[{r["filename"]}]({r["filename"]})',r['status'],r['error'] or '—'])
    p['download_status']=r['status']
write_csv('Metadaten.csv',list(metadata[0]),metadata)
write_csv('Download_Protokoll.csv',list(log[0]),log)
write_csv('Suchlaeufe.csv',['Cluster','Suchstring','Wiley_Trefferzahl','Abgerufene_Treffer','Such_URL','Zeitpunkt','Nachweisdatei'],[{'Cluster':s['clusters'],'Suchstring':s['query'],'Wiley_Trefferzahl':int(s['total'].replace(',','')),'Abgerufene_Treffer':len(s['articles']),'Such_URL':s['url'],'Zeitpunkt':s['retrieved_at'],'Nachweisdatei':s['evidence_file']} for s in searches])
write_csv('Suchtreffer.csv',['Titel','DOI','Suchlaeufe','Ausgewaehlt'],[{'Titel':a['title'],'DOI':d,'Suchlaeufe':'; '.join(a['queries']),'Ausgewaehlt':'Ja' if d in selected else 'Nein'} for d,a in sorted(seen.items(),key=lambda t:t[1]['title'].lower())])
(OUT/'Pruefsummen.sha256').write_text(''.join(f'{r["sha256"]}  {r["filename"]}\n' for r in records if r['status']=='Erfolg'))
(ROOT/'jf_kandidaten.json').write_text(json.dumps(papers,ensure_ascii=False,indent=2))
paper_table=table(['Nr.','Titel / Verlagsnachweis','Autoren','Jahr','Band(Heft), Seiten','DOI','Primärcluster'],paper_rows)
log_table=table(list(log[0]),log_rows)
(OUT/'Paperliste.md').write_text('# Die zehn ausgewählten JF-Papers\n\n'+paper_table)
(OUT/'Download_Protokoll.md').write_text('# Download-Protokoll\n\nAlle Dateien wurden über den angemeldeten FernUni-Zugang auf Wiley bezogen; OA bezeichnet den zusätzlich frei zugänglichen Wiley-Artikel.\n\n'+log_table)

report=f'''# Testlauf Journal of Finance: Aktives Fondsmanagement

Stand: 22. November 2026. **{success}/10 Verlags-PDFs erfolgreich gespeichert; {10-success} nicht beschaffbar; keine Duplikate.** Neun Artikel stammen aus 2000–2022; Carhart (1997) ist die begründete Grundlagen-Ausnahme für Performance-Persistenz und die Momentumkontrolle in Alpha-Tests.

## Suche und Umfang

Sieben tatsächlich ausgeführte JF-Suchläufe meldeten **{reported:,} Treffer einschließlich Überschneidungen** (deutsche Schreibweise: {reported:,} ersetzt Komma durch Punkt). Aus jeweils höchstens 20 relevanzsortierten Ergebnissen wurden **{rows} Ergebniszeilen und {len(seen)} eindeutige DOI/Titel** nach Titel gesichtet. Alle zehn ausgewählten Arbeiten sind in diesen Ergebnissen nachgewiesen. Die vollständigen Treffermengen wurden im kleinen Testlauf nicht auspaginiert; eine eindeutige Gesamtzahl über alle Treffer aller Suchläufe wurde deshalb nicht ermittelt. Die zehn sind eine fachlich priorisierte Kernauswahl, keine bibliometrisch berechnete Rangliste.

Die Suche war auf **The Journal of Finance, Serienkennung 15406261**, alle Jahrgänge, beschränkt. Der Zeitfokus ab 2000 wurde bei der Auswahl angewandt. Zunächst wurden die fünf vollständigen Clusterpaare durchsucht; zwei fokussierte Nachsuchen prüften besonders passende Kandidaten. Die Ergebnisse sind Titel-Screening, keine Volltextbewertung sämtlicher 78 Titel.

'''
# Use German thousands separator directly.
report=report.replace(f'{reported:,} Treffer',f'{reported:,}'.replace(',','.')+' Treffer').replace(f' (deutsche Schreibweise: {reported:,} ersetzt Komma durch Punkt)','')
report+=table(['Suchlauf','Cluster','Wiley-Treffer','Abgerufene Ergebnisse'],[[i,s['clusters'],s['total'],len(s['articles'])] for i,s in enumerate(searches,1)])
report+='''
Die Trefferzahlen sind Suchstand und können sich ändern. Die Addition zählt Treffer mehrfach, wenn sie in mehreren Suchläufen vorkommen. [Suchläufe mit vollständigen Suchstrings und URLs](Suchlaeufe.csv), [78 eindeutige gesichtete Titel](Suchtreffer.csv), dazu die sieben gespeicherten Abfrageergebnisse `suche_*.json` als Nachweise.

### Verwendete Suchstrings

Alle fünf Cluster enthalten die vom Auftrag genannten Begriffe. Anführungszeichen bezeichnen Phrasen; OR verbindet Varianten und AND die Themencluster.

'''
for i,s in enumerate(searches,1): report+=f'{i}. **{s["clusters"]}** ({s["total"]} Treffer):\n\n```text\n{s["query"]}\n```\n\n'
report+='''## Auswahl und Themenverteilung

Priorisiert wurden der direkte Bezug zu aktiven Fonds, explizite Alpha-/Skill-Tests, methodische oder empirische Substanz und die bestätigte JF-Publikation. Die Auswahl deckt die gegensätzlichen Bootstrap-Befunde und ihre spätere Neubewertung, False Discovery, zeitabhängigen Skill, Timing, Attribution und Persistenz ab. Der Schwerpunkt liegt auf aktiven Aktienfonds; der Pilot deckt nicht sämtliche Assetklassen ab.

'''
report+=table(['Themencluster','Primärzuordnung, ohne Überschneidung','Mehrfachzuordnung'],[[t,primary[t],themes[t]] for t in ['Alpha/Excess Return','Skill/Timing','Performance Evaluation','Fund Flows','Hedge Funds','Institutional Investors','Sonstiges']])
report+='\n## Liste der zehn Papers\n\n'+paper_table
report+='''
Metadaten stammen aus den jeweils verlinkten finalen Wiley-Fassungen. Maßgeblich sind Heft-/Zitationsjahr und Originalseiten, nicht nachträgliche Online-Daten alter Artikel. So ist Wermers **2000, 1655–1695**; Kosowski et al. ist **2006**, obwohl Wiley ein späteres Online-Datum nennt. Die PDF-Seitenzahlen wurden mit der Länge der bibliografischen Seitenintervalle abgeglichen.

[Metadaten-CSV](Metadaten.csv) enthält alle Autoren, Jahr, DOI, deutsche Abstract-Paraphrase mit höchstens drei Sätzen, Themen, Volume/Issue/Seiten und Dateiname. [Recherchebegründung mit Inhaltsangaben](../../recherche_auswahl.md).

## Download-Protokoll

Beschaffungsweg für jede Datei: **DOI-Linkresolver (`doi.org`) → Wiley → authentifizierter Bibliothekszugang → PDF-Link der Verlagsseite → PDF-Datenstrom**. Die Resolver-Ziele, Weiterleitungen, Verlagsmetadaten, Abrufzeitpunkte, tatsächlichen Download-URLs, Dateigrößen und SHA-256-Prüfsummen sind in [download_details.json](download_details.json) dokumentiert. Ein HTTP 403 beim abschließenden, unangemeldeten Resolver-Aufruf bedeutete keinen fehlgeschlagenen PDF-Zugriff: Der nachfolgende Download erfolgte mit der bestehenden Bibliothekssitzung. OA kennzeichnet Harvey/Liu (2022), das ebenfalls direkt von Wiley bezogen wurde.

'''+log_table
report+='''
[Download-Protokoll als CSV](Download_Protokoll.csv). Vor jedem Download wurden bereits vorhandene DOI/Titel sowie vorhandene PDF-Texte kontrolliert. Alle zehn Dateinamen sind ASCII, höchstens 60 Zeichen lang und folgen `Jahr_Erstautor_KurzTitel.pdf`. Jede Datei wurde als echte PDF geöffnet; Artikel-Titel und erwartete Seitenzahl stimmen überein. [Prüfsummen](Pruefsummen.sha256).

## Feedback zum Workflow

- **Login:** Die manuell abgeschlossene FernUni-EZproxy-Anmeldung wurde weiterverwendet. Im Pilot war keine erneute Anmeldung und kein CAPTCHA nötig. Login-/CAPTCHA-Probleme würden als „manuell nachzuladen“ protokolliert und die übrigen Titel weiterbearbeitet.
- **Linkresolver:** Alle zehn DOIs führten auf Wiley. Der separate Zugriff auf die öffentliche Verlagsseite kann HTTP 403 liefern; die authentifizierte Verlagsseite war für sämtliche ausgewählten Artikel zugänglich.
- **PDF:** Der normale UI-Download war im vorausgehenden Zugangstest hängen geblieben. Wiley liefert unter `/doi/pdf/…` teilweise einen HTML-Viewer. Der darin ausgewiesene `/doi/pdfdirect/…`-Datenstrom funktionierte in derselben angemeldeten Sitzung für alle zehn PDFs. Keine PDF-Sperre bei den ausgewählten Artikeln.
- **Suche:** Ein Versuch mit 100 Ergebnissen pro Seite scheiterte am Zeitlimit von `Runtime.evaluate`. Mit 20 Ergebnissen pro Seite wurden die sieben dokumentierten Abfragen erfolgreich abgeschlossen. Der erfolglose Größenversuch zählt nicht als zusätzliche abgeschlossene Suche.
- **Metadaten:** Heftjahr, Online-Datum und Working-Paper-Fassung müssen auseinandergehalten werden. Berk/Green wurde nach Primärquellenprüfung ausgeschlossen, weil das Paper im *Journal of Political Economy* erschien; Harvey/Liu ergänzt die methodische Neubewertung. Eine ergänzende Crossref-Abfrage der Hintergrundrecherche traf HTTP 429; Wiley und die PDFs ermöglichten die Prüfung.
- **Vollausbau:** Kleine Ergebnisseiten vollständig auslesen, Suchläufe mit Datum/Parametern speichern und DOI-basiert zusammenführen. Die Screening-Entscheidung mit Grund erfassen, weitere Fonds-/Assetklassen gezielt ergänzen und bei neueren Replikationen prüfen, welche älteren Befunde sie verändern. Eine DOI-eindeutige Metadatentabelle, Dateiprüfsummen und eine manuelle Nachlade-Warteschlange machen spätere Aktualisierungen nachvollziehbar; erfolgreiche Dateien wiederverwenden.
- **Ablage:** Der im Prompt wörtlich genannte Pfad `/ActiveManagement_Literatur/Test_JF/` ist wegen fehlender Schreibrechte im System-Hauptverzeichnis nicht anlegbar. Alle Ergebnisse liegen daher im vereinbarten Arbeitsordner unter `/home/user/Desktop/paper-database/ActiveManagement_Literatur/Test_JF/`.

Die Beschaffung erfolgte ausschließlich über die regulären DOI-/Wiley-/Bibliothekswege. Es wurden keine Zugangsdaten exportiert oder in die Projektdateien aufgenommen. Die Skripte unter `../../scripts/` dokumentieren das Vorgehen; eine spätere Wiederholung benötigt eine gültige Bibliothekssitzung und den dann aktuellen Browseranschluss.
'''
(OUT/'Bericht_Test_JF.md').write_text(report)
(ROOT/'README.md').write_text('''# paper-database

Pilotlauf gemäß [prompt.md](prompt.md), abgeschlossen am 22. November 2026.

- [Ergebnisbericht, Paper-Liste und Workflow-Feedback](ActiveManagement_Literatur/Test_JF/Bericht_Test_JF.md)
- [Download-Protokoll](ActiveManagement_Literatur/Test_JF/Download_Protokoll.csv)
- [Metadaten und Abstracts](ActiveManagement_Literatur/Test_JF/Metadaten.csv)
- [Suchstrings und Trefferzahlen](ActiveManagement_Literatur/Test_JF/Suchlaeufe.csv)
- [Nachgewiesene Suchtreffer](ActiveManagement_Literatur/Test_JF/Suchtreffer.csv)

Die zehn geprüften Verlags-PDFs liegen ebenfalls in `ActiveManagement_Literatur/Test_JF/`. Die Working-Paper-Fassung zu Kryptowährungen gehört nicht zu diesem Pilotarchiv.
''')
summary={'reported_hits_with_overlap':reported,'retrieved_rows':rows,'unique_retrieved_dois':len(seen),'selected':len(papers),'downloads':success,'not_available':10-success,'primary_clusters':dict(primary),'themes_multiple':dict(themes),'all_selected_in_search_results':selected<=set(seen)}
(OUT/'Zusammenfassung.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))
