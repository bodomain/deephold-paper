"""Compile the reproducible record of the journal searches and candidate pool."""
import collections
import csv
import json
import re
import unicodedata
from pathlib import Path

from archive_search import OUT, ROOT

def read(path):
    return json.loads(path.read_text())

def csv_write(name, fields, rows):
    with (OUT / name).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)

def norm(value):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD',value.lower())
                  .encode('ascii','ignore').decode())

def canonical(journal):
    return journal.removeprefix('The ').split(' / Zeitschrift')[0].replace(' and Finance',' & Finance')

files = sorted(OUT.glob('*.json'))
runs = [run for path in files if isinstance(run := read(path), dict) and run.get('search_id')]
runs.sort(key=lambda run: (canonical(run['journal']),run['provider'],run['clusters'],run['query']))
index = {}
by_journal = collections.defaultdict(list)
for run in runs:
    by_journal[canonical(run['journal'])].append(run)
    if run.get('error'):
        continue
    for article in run.get('articles',[]):
        doi = (article.get('doi') or '').lower()
        if not doi.startswith('10.') or '/' not in doi:
            continue
        item = index.setdefault(doi, dict(DOI=doi, Titel=article['title'],
             Journal=canonical(run['journal']), Link=article['url'], Suchlauf_IDs=[], Clusterpaare=[]))
        item['Suchlauf_IDs'].append(run['search_id'])
        item['Clusterpaare'].append(run['clusters'])
for item in index.values():
    for field in ('Suchlauf_IDs','Clusterpaare'):
        item[field] = ' | '.join(sorted(set(item[field])))

csv_write('Suchlaeufe.csv', ['Journal','Plattform','Clusterpaar','Suchstring','Abgesendete_Abfrage',
          'Lokaler_Filter','Zeitfenster','Verlags_Treffer','Crossref_Indextreffer','Abruf_Geprueft',
          'Ergebniszeilen','Ergebnisstatus','Fehler','Link','Suchlauf_ID','Zeitpunkt'], (
    dict(Journal=canonical(r['journal']),Plattform=r['provider'],Clusterpaar=r['clusters'],
         Suchstring=r['query'],Abgesendete_Abfrage=r.get('submitted_query',r['query']),
         Lokaler_Filter=r.get('exact_filter',''),Zeitfenster=r.get('window',''),
         Verlags_Treffer=r.get('total'),Crossref_Indextreffer=r.get('index_total'),
         Abruf_Geprueft=r.get('examined'),Ergebniszeilen=r.get('returned',0),
         Ergebnisstatus='Technisch offen' if r.get('error') else 'Ausgeführt',
         Fehler=r.get('error',''),Link=r.get('url',''),Suchlauf_ID=r['search_id'],
         Zeitpunkt=r.get('checked_at','')) for r in runs))
csv_write('Suchtreffer.csv', ['DOI','Titel','Journal','Link','Clusterpaare','Suchlauf_IDs'],
          sorted(index.values(),key=lambda a:(a['Journal'],a['Titel'].casefold())))

inventory_file = ROOT/'ActiveManagement_Literatur/00_JournalInventur/JournalInventur.csv'
with inventory_file.open(encoding='utf-8-sig') as stream:
    inventory = list(csv.DictReader(stream))
eligible = {canonical(r['Journal']) for r in inventory if r['Zugriffsstatus']!='kein Zugriff'}
eligible.discard('Zeitschrift für Betriebswirtschaft')

coverage = []
for journal in sorted(eligible | {'Journal of Investment Management','Zeitschrift für Betriebswirtschaft'}):
    all_runs = by_journal[journal]
    good = [r for r in all_runs if not r.get('error')]
    publisher = [r for r in good if r.get('index_total') is None]
    metadata = [r for r in good if r.get('index_total') is not None]
    explanation = {
       'Journal of Investment Management':'Keine Lizenz laut Inventur',
       'Zeitschrift für Betriebswirtschaft':'Gemeinsame ISSN und Recherche mit Journal of Business Economics',
    }.get(journal,'')
    if journal == 'Journal of Business Economics':
        explanation = 'Mit Vorgängertitel Zeitschrift für Betriebswirtschaft'
    if not explanation:
        explanation = 'Verlagssuche bestätigt' if publisher else 'ISSN-Suche in Verlagsmetadaten' if metadata else 'Technisch offen'
    coverage.append(dict(Journal=journal,Verlag_Suchlaeufe=len(publisher),
        Metadaten_Suchlaeufe=len(metadata),Technisch_offene_Versuche=len(all_runs)-len(good),
        Eindeutige_Treffer=sum(a['Journal']==journal for a in index.values()),Stand=explanation))
csv_write('Journalabdeckung.csv',list(coverage[0]),coverage)

candidates = {}
known_titles = set()
pilot = {r['doi'].lower() for r in read(ROOT/'jf_kandidaten.json')}
candidate_files = [ROOT/name for name in ('research_core.json','research_fixed_alternatives.json','research_esg_behavior_ml.json')]
candidate_files.append(OUT/'Methoden_Kandidaten.json')
for path in candidate_files:
    for paper in read(path):
        doi, title = paper['doi'].lower(),paper['title']
        key = norm(title)
        if doi in candidates or key in known_titles:
            continue
        known_titles.add(key)
        journal = canonical(paper['journal'])
        candidates[doi] = dict(DOI=doi,Titel=title,Autoren=' | '.join(paper['authors']),
            Jahr=paper['year'],Journal=paper['journal'],Band=paper.get('volume'),
            Heft=paper.get('issue'),Seiten=paper.get('pages'),
            Themenvorschlag=paper['primary_cluster'],Assetklassen=' | '.join(paper.get('asset_classes',[])),
            Quelle=paper.get('publisher_url') or paper.get('source_url'),
            Pilotbestand='Ja' if doi in pilot else 'Nein',
            Journal_in_Inventur='Ja' if journal in eligible else 'Nein',
            Suchlauf_IDs=index.get(doi,{}).get('Suchlauf_IDs',''),
            Stand='Weiter prüfen' if paper.get('candidate_only') else 'Kandidat')
csv_write('Kandidaten.csv',list(next(iter(candidates.values()))),candidates.values())

good = [r for r in runs if not r.get('error')]
native_journals = {canonical(r['journal']) for r in good if r.get('total') is not None}
searched = {canonical(r['journal']) for r in good} & eligible
meta_only = searched - native_journals
missing = eligible - searched
usable = sum(x['Journal_in_Inventur']=='Ja' and x['Stand']=='Kandidat' for x in candidates.values())
themes = collections.Counter(x['Themenvorschlag'] for x in candidates.values())
totals = dict(eligible=len(eligible), searched=len(searched), publisher=len(native_journals),
              metadata_only=len(meta_only), runs=len(runs), executed=len(good),
              failed=len(runs)-len(good), unique_results=len(index), candidates=len(candidates),
              candidates_in_scope=usable, themes=dict(themes), unsearched=sorted(missing))
(OUT/'Suchstatus.json').write_text(json.dumps(totals,ensure_ascii=False,indent=2))
report = f"""# Systematische Suche zum aktiven Fondsmanagement

Recherchestand 22. November 2026. Für **{len(searched)} von {len(eligible)}** zur Suche vorgesehenen Journalreihen sind auswertbare Suchantworten gespeichert. Bei **{len(native_journals)}** davon liegt mindestens eine bestätigte Verlagssuche vor. Bei **{len(meta_only)}** stammen die auswertbaren Ergebnisse aus ISSN-gefilterten Crossref-Verlagsmetadaten. Die Zeitschrift für Betriebswirtschaft ist in der Suche zum Journal of Business Economics enthalten. JOIM hat laut Inventur keine FernUni-Lizenz.

Die {len(good)} ausgeführten Abfragen ergaben **{len(index)} eindeutige DOI-Treffer** in den abgerufenen Ergebnissen. Die separate fachliche Vorauswahl enthält **{len(candidates)} eindeutige Kandidaten** aus Suchtreffern und ergänzender Primärquellenrecherche. Davon liegen {usable} als Kandidaten in Journalreihen der Inventur vor. Die zehn PDFs aus dem Pilotbestand sind in der Kandidatenliste markiert. Kandidaten sind noch keine endgültige Auswahl.

- [Suchprotokoll mit den ausgeführten Suchstrings je Journal](Suchlaeufe.csv)
- [Abdeckung und technische Einschränkungen je Journal](Journalabdeckung.csv)
- [Erfasste DOI-Treffer mit Suchlaufbezug](Suchtreffer.csv)
- [Deduplizierter Kandidatenpool mit Quellen](Kandidaten.csv)

## Suchmethode und Grenzen

Die Verlagssuchen verwenden die angeforderten Clusterpaare A/C, B/C, A/D, C/E und B/D. Die erste Ergebnisseite wurde ausgewertet, gewöhnlich bis zu 20 Treffern je Abfrage. Verlagsabfragen umfassten verfügbare Jahrgänge. Der Auswahlfokus liegt ab 2000. Ältere Arbeiten kommen für eine Aufnahme nur als Grundlagenwerke infrage.

Bei langen Oxford- und ScienceDirect-Abfragen traten leere oder nicht auswertbare Ergebnisse auf. Ein kurzer Oxford-Test mit `alpha AND "mutual fund"` lieferte im RFS Treffer. Spätere Oxford-Abrufe scheiterten technisch. Bei einzelnen Springer-Zeitschriften erschien eine Sicherheitsprüfung. Für betroffene Journals und Zugänge mit SSO oder Weiterleitungsproblemen diente Crossref als ergänzender Suchweg.

Crossref suchte je Journal-ISSN nach Relevanz im Zeitraum 2000–2026. Der lokale Filter prüfte, ob im Titel oder vorhandenen Abstract mindestens ein Begriff aus jedem Cluster vorkam. Pro Abfrage wurden bis zu 35 Indexeinträge geprüft. Fehlende Abstracts, der begrenzte Abruf und die Relevanzsortierung können Treffer auslassen. Ein leerer Ergebnisauszug belegt daher keine Abwesenheit geeigneter Papers. Crossref-Relevanzzahlen und Verlagszahlen stehen in eigenen Spalten. Sie lassen sich wegen unterschiedlicher Indizes und Überschneidungen nicht zu einer Zahl eindeutiger Treffer addieren.

Ergänzende Abfragen verbinden Fonds und Assetklassen für ESG sowie Alpha und Methoden für ML. Der Pool enthält zusätzlich neun DOI-geprüfte Methodenkandidaten, deren fachliche Eignung für die Endauswahl noch zu prüfen ist.
"""
(OUT/'Bericht_Schritt_2.md').write_text(report)
print(json.dumps(totals,ensure_ascii=False,indent=2))
