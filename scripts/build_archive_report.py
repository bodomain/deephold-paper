"""Produce the final archive manifest from per-paper evidence."""
import collections
import csv
import json
import re

from archive_open_access import ARCHIVE, EVIDENCE, PAPERS, ROOT, filename, key, sha

TERMS = 'https://www.fernuni-hagen.de/bibliothek/einrichtung/regeln.shtml#nutzungsbedingungen'
manual_dir = ARCHIVE/'99_NichtBeschaffbar'
summaries_file = ARCHIVE/'Auswahl/Abstract_Ergaenzungen.json'
summaries = json.loads(summaries_file.read_text()) if summaries_file.exists() else {}
inventory_path = ARCHIVE/'00_JournalInventur/JournalInventur.csv'
with inventory_path.open(encoding='utf-8-sig') as stream:
    inventory = {r['Journal']:r for r in csv.DictReader(stream)}

def write_csv(path, rows, fields=None):
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def bib_escape(s):
    return re.sub(r'([&%$#_{}])',r'\\\1',str(s or ''))

def version_label(s):
    return {'acceptedVersion':'Akzeptiertes Manuskript','publishedVersion':'Verlagsfassung',
            'submittedVersion':'Eingereichtes Manuskript'}.get(s,s)

logs, metadata, open_items, bibliography = [], [], [], []
successes = []
for p in PAPERS:
    evidence = EVIDENCE/f"{p['rank']:03}.json"
    r = json.loads(evidence.read_text()) if evidence.exists() else {}
    status = r.get('status', 'Teilweise')
    rel_path = r.get('path','')
    if status == 'Erfolg':
        assert rel_path and r['doi']==p['doi']
        assert sha((ARCHIVE/rel_path).read_bytes())==r['sha256']
        successes.append((p,r))
    authors = ' | '.join(p['authors'])
    clusters = ' | '.join(dict.fromkeys([p['primary_cluster'],*p.get('secondary_clusters',[]),*p.get('themes',[])]))
    assets = ' | '.join(p['asset_classes'])
    doi_link = 'https://doi.org/'+p['doi']
    inv = inventory.get(p['journal']) or {}
    record = {'Nr.':p['rank'],'Titel':p['title'],'Autoren':authors,'Jahr':p['year'],
              'Journal':p['journal'],'DOI':p['doi'],'Themencluster':clusters,'Assetklassen':assets}
    abstract = p.get('abstract_de') or p.get('abstract') or summaries.get(str(p['rank']),{}).get('text','')
    abstract_source = (p.get('abstract_source_url') or (p.get('verification_evidence') or {}).get('abstract_source')
                        or summaries.get(str(p['rank']),{}).get('source') or p.get('metadata_source',''))
    metadata.append(dict(record,Volume=p.get('volume'),Issue=p.get('issue'),Seiten=p.get('pages'),
        Abstract=abstract,Abstractquelle=abstract_source if abstract else '',
        Abstractstatus='Vorhanden' if abstract else 'Quellengeprüfte Kurzfassung offen',
        Metadatenquelle=p['metadata_source'],Dateipfad=rel_path))
    attempts = r.get('attempts',[])
    reason = r.get('reason','')
    if status != 'Erfolg':
        why = ' | '.join(dict.fromkeys(a.get('outcome','') for a in attempts if a.get('outcome')))
        next_step = ('FernUni-EZB öffnen und den Artikel beim Verlag oder in der lizenzierten Datenbank '
                     'einzeln prüfen. Bei fehlender Deckung Repositorium, Fernleihe oder Anfrage beim Autor.')
        if inv.get('Zugriffsstatus') == 'Teilzugriff':
            next_step = ('Jahrgang in der FernUni-EZB prüfen. Bei Deckung den Artikel einzeln beim Verlag oder in der Datenbank abrufen. '
                         'Bei einer Lizenzlücke Fernleihe, Repositorium oder Autor anfragen.')
        open_items.append(dict(record,Status='Manuell nachzuladen',Grund=reason or 'Öffentliche Beschaffung offen',
                    OA_Index=r.get('oa_index','Offen'),OA_Abrufhinweise=why,
                    DOI_Link=doi_link,FernUni_EZB=inv.get('Link',''),
                    EZB_Zugriffsstatus=inv.get('Zugriffsstatus',''),
                    EZB_Jahrgaenge=inv.get('Abgedeckte_Jahrgaenge',''),
                    Vorgesehener_PDF_Pfad=f"{p['primary_cluster']}/{filename(p)}",
                    Oeffentliche_Titelnachsuche=r.get('title_index_followup',''),
                    Naechster_Schritt=next_step))
    logs.append(dict(record,Beschaffungsweg=r.get('route') or 'Manuell offen',
                     Dateiname_Pfad=rel_path,Status=status,Fehlermeldung=reason,
                     Fassung=version_label(r.get('version','')),Datei_Quelle=r.get('url',''),
                     DOI_Link=doi_link,FernUni_EZB=inv.get('Link',''),OA_Index=r.get('oa_index',''),
                     Abrufnachweis=str(evidence.relative_to(ARCHIVE)),SHA256=r.get('sha256','')))
    if status == 'Erfolg':
        fields = dict(author=' and '.join(p['authors']),title=p['title'],journal=p['journal'],
                      year=p['year'],volume=p.get('volume'),number=p.get('issue'),
                      pages=re.sub(r'[-–]+', '--', str(p.get('pages') or '')),
                      doi=p['doi'],url=doi_link,file=rel_path,note=version_label(r.get('version','')))
        citation = re.sub('[^A-Za-z0-9]','',p['authors'][0].split()[-1])+str(p['year'])+'_'+str(p['rank'])
        bibliography.append('@article{'+citation+',\n'+',\n'.join(
            f'  {k} = {{{v if k in {"file","doi","url"} else bib_escape(v)}}}'
            for k,v in fields.items() if v)+'\n}\n')

assert len(PAPERS)==len({p['doi'] for p in PAPERS})==len(logs)<=200
assert len(PAPERS)==len({key(p['title']) for p in PAPERS})
assert len(successes)==len({r['path'] for _,r in successes})
assert len(successes)==len({r['sha256'] for _,r in successes})
found = {str(f.relative_to(ARCHIVE)) for f in ARCHIVE.glob('[0-1][0-9]_*/*.pdf')}
assert all(re.fullmatch(r'[A-Za-z0-9_]{1,56}\.pdf', rel.rsplit('/', 1)[-1]) for rel in found)
assert found == {r['path'] for _,r in successes}
write_csv(ARCHIVE/'Download_Protokoll.csv',logs)
write_csv(ARCHIVE/'Metadaten.csv',metadata)
write_csv(manual_dir/'Manuell_nachzuladen.csv',open_items)
(ARCHIVE/'Archiv.bib').write_text('\n'.join(bibliography))
(ARCHIVE/'Pruefsummen.sha256').write_text(''.join(f"{r['sha256']}  {r['path']}\n" for _,r in successes))
pilot_count=sum(bool(p['pilot_path']) for p,_ in successes)
routes=collections.Counter(r['route'] for _,r in successes)
new_count=len(successes)-pilot_count
followup_count = sum(bool(r.get('followup_pdf')) for _,r in successes)
followup_sentence = (f' Die zweite Beschaffungsrunde ergänzte {followup_count} PDFs durch eine Titelnachsuche '
                     'in OpenAlex und gezielte Recherche bei Hochschulen, Forschungseinrichtungen und Fachkonferenzen.'
                     if followup_count else '')
publications=len({p['journal'] for p in PAPERS})
abstract_open=sum(not m['Abstract'] for m in metadata)
both=collections.Counter(p['primary_cluster'] for p in PAPERS)
done=collections.Counter(p['primary_cluster'] for p,_ in successes)
assets_count=collections.Counter(a for p in PAPERS for a in set(p['asset_classes']))
assets_done=collections.Counter(a for p,_ in successes for a in set(p['asset_classes']))
search = json.loads((ARCHIVE/'Recherche/Suchstatus.json').read_text())
asset_lines='\n'.join(f'| {a} | {n} | {assets_done[a]} |' for a,n in assets_count.most_common())
cluster_lines='\n'.join(f'| {c} | {both[c]} | {done[c]} |' for c in sorted(both))
report=f"""# Volltext-Archiv zum aktiven Investmentmanagement

**{len(successes)} von {len(PAPERS)} ausgewählten Studien liegen als geprüfte PDF-Datei vor.** Zehn Verlagsfassungen wurden aus dem Pilotbestand übernommen. {new_count} Fassungen stammen aus öffentlichen Quellen.{followup_sentence} Für {len(open_items)} Titel ist die manuelle Beschaffung offen.

- [Journal-Inventur](00_JournalInventur/JournalInventur.csv)
- [Bericht zur systematischen Suche](Recherche/Bericht_Schritt_2.md)
- [Suchstrings und Trefferzahlen pro Journal](Recherche/Suchlaeufe.csv)
- [Priorisierte Auswahl](Auswahl/Priorisierte_Auswahl.csv)
- [Download-Protokoll](Download_Protokoll.csv)
- [Metadaten](Metadaten.csv)
- [Manuelle Beschaffungsliste](99_NichtBeschaffbar/Manuell_nachzuladen.csv)
- [BibTeX der vorhandenen Volltexte](Archiv.bib)
- [Prüfsummen der vorhandenen PDFs](Pruefsummen.sha256)

In {search['searched']} Journalreihen wurden {search['unique_results']} eindeutige DOI-Treffer erfasst. Der erste Kandidatenpool umfasste {search['candidates']} Arbeiten. Die priorisierte Auswahl aus {publications} Journalreihen berücksichtigt zusätzliche verifizierte Treffer zur Abdeckung von Assetklassen. In {search['publisher']} Journalreihen gab es Verlagsabfragen. Für {search['metadata_only']} Journalreihen stützte sich die Suche auf Metadaten. {search['failed']} Suchläufe scheiterten technisch. Der Bericht zu Schritt 2 erläutert die Suchabdeckung. Jede Datei liegt genau einmal im Primärcluster. Querverweise, Dateipfade und Fassungen stehen im Protokoll.

Die BibTeX-Einträge zitieren die Journalpublikation. Die PDF-Datei kann ein früheres Manuskript sein. Die Fassung steht im BibTeX-Feld `note` und in der Protokollspalte `Fassung`. Die Metadatenübersicht enthält {len(metadata)-abstract_open} quellenbasierte Kurzfassungen.

## Themenabdeckung

| Themencluster | Ausgewählt | PDF vorhanden |
| --- | ---: | ---: |
{cluster_lines}

## Assetklassen und Anlagesegmente

Mehrfachzuordnungen sind möglich.

| Zuordnung | Ausgewählt | PDF vorhanden |
| --- | ---: | ---: |
{asset_lines}

## Beschaffungsweg und technische Befunde

Die FernUni untersagt den automatisierten Download lizenzierter digitaler Medien und das systematische Herunterladen größerer Datenmengen. Der Abruf ergänzte den Pilotbestand daher mit öffentlich bereitgestellten Fassungen. [Nutzungsbedingungen der FernUni]({TERMS})

Die Volltextsuche nutzte OpenAlex, NBER, Autorenseiten und weitere institutionelle Quellen. Titel, Erstautor, Dateiformat und Prüfsumme wurden vor der Übernahme kontrolliert. Die Prüfsummen des Pilotbestands wurden beim Verschieben verifiziert. [NBER-Metadatensatz](https://www.nber.org/research/data/nber-working-papers-and-chapters-metadata)

Zu nicht gespeicherten Volltexten enthält die manuelle Liste DOI, den FernUni-EZB-Einstieg, die Jahrgangsabdeckung laut EZB und den vorgesehenen Dateipfad. Sie unterscheidet fehlende öffentliche Funde von technisch offenen Abrufen. Ein Protokollstatus `Teilweise` bedeutet vorhandene Metadaten bei offenem Volltext. Der individuelle Bibliothekszugang ist für diese Titel noch zu prüfen. Öffentliche Links zu SSRN lieferten häufig HTTP 403. Einige institutionelle Seiten lieferten HTML, einen gesperrten Zugriff oder ein nicht sicher identifizierbares Dokument. Die einzelnen Befunde stehen in den Abrufnachweisen.

Bei künftigen Läufen können DOI-basierte OA-Prüfung und Suche in fachlichen Repositorien bereits vor der endgültigen Auswahl laufen. Dadurch lässt sich sichtbarer machen, bei welchen priorisierten Titeln ein Einzelabruf nötig ist.

Für die weitere Beschaffung kann die manuelle Liste der Priorität nach abgearbeitet werden. Bei einem lizenzierten Titel erfolgt der Einzelabruf durch die berechtigte Person. Bei einer Jahrgangslücke kommen Fernleihe, ein autorisiertes Repositorium oder eine Anfrage beim Autor infrage. Die historischen Testlauf-Protokolle liegen unter `Test_JF`. Die aktuellen Dateipfade stehen im Download-Protokoll des Archivs.
"""
(ARCHIVE/'Archiv_Bericht.md').write_text(report)
(ARCHIVE/'Archivstatus.json').write_text(json.dumps(dict(ausgewaehlt=len(PAPERS),pdf=len(successes),
    pilot=pilot_count,public_new=new_count,nachsuche_neu=followup_count,manuell_offen=len(open_items),abstract_offen=abstract_open,
    beschaffungswege=routes),ensure_ascii=False,indent=2)+'\n')
readme = ROOT/'README.md'
section = '\n\n## Volltext-Archiv\n\n[Archivbericht und Dateilinks](ActiveManagement_Literatur/Archiv_Bericht.md).\n'
base = readme.read_text().split('\n\n## Volltext-Archiv\n')[0].rstrip()
base = base.replace('Vollausbau: Freigabepunkt', 'Recherche und Auswahl')
base = base.replace('Die zehn geprüften Verlags-PDFs liegen ebenfalls in `ActiveManagement_Literatur/Test_JF/`.',
                    'Die zehn geprüften Verlags-PDFs sind in die Clusterstruktur umgezogen. Aktuelle Pfade stehen im Download-Protokoll des Archivs.')
readme.write_text(base+section)
inventory_status = ARCHIVE/'00_JournalInventur/Status.json'
project_status = json.loads(inventory_status.read_text())
project_status.update(archive_migration_started=True, archive_migration_completed=True,
                      public_acquisition_completed=True, archive_manual_remaining=len(open_items),
                      archive_report='ActiveManagement_Literatur/Archiv_Bericht.md')
inventory_status.write_text(json.dumps(project_status,ensure_ascii=False,indent=2)+'\n')
print((ARCHIVE/'Archivstatus.json').read_text(),end='')
