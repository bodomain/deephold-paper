"""Apply the documented selection criteria to the verified research records."""
import collections
import csv
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'ActiveManagement_Literatur'
OUT = ARCHIVE / 'Auswahl'

CLUSTERS = [
    '01_Alpha_ExcessReturn', '02_Skill_Timing', '03_FundFlows_Anlegerverhalten',
    '04_PerformanceEvaluation_Attribution', '05_FixedIncome_Liquiditaet',
    '06_HedgeFunds_Alternatives', '07_Behavioral_Biases', '08_ESG_ActiveOwnership',
    '09_ML_AI_Fondsmanagement', '10_Foundational',
]
CORE = {'Journal of Finance', 'Review of Financial Studies', 'Journal of Financial Economics',
        'Review of Finance', 'Financial Analysts Journal', 'Journal of Portfolio Management'}
DEFER = {
    '10.1111/j.1540-6261.1968.tb00815.x': 'Grundlagenwerk als Reserve. Bibliografisch belegt, die inhaltliche Verifikation im Kandidatenpool blieb offen.',
    '10.1111/j.1540-6261.1992.tb04692.x': 'Ältere Persistenzstudie. Carhart und die ausgewählten neueren Persistenzarbeiten decken dieselbe Leitfrage bereits ab.',
    '10.1080/0015198x.2025.2529143': 'Praxisperspektive zu KI. Empirische Manager- und Fondsauswahlstudien haben Vorrang.',
    '10.1093/rapstu/raaf005': 'Internationale Aktienrenditeprognosen. Direkte ML-Studien zu Fondsrenditen und Fondsauswahl haben Vorrang.',
    '10.1093/rfs/hhaf087': 'Allgemeine risikoprämienbasierte Anlagestrategie. Direkte Fondsanwendungen haben Vorrang.',
    '10.1111/j.1540-6261.2008.01368.x': 'Breiter Branchenüberblick als Reserve. Direkte empirische Alpha- und Kostenzerlegungen sind bereits vertreten.',
    '10.1016/j.jfineco.2015.08.010': 'Schwerpunkt auf Prüfung von Asset-Pricing-Modellen. Direktere Studien zu Fondsflüssen und Benchmarkwahl sind bereits vertreten.',
    '10.1016/j.jfineco.2011.05.011': 'Schwerpunkt auf Krisenübertragung. Die Auswahl deckt den Mechanismus mit direkteren Fonds- und Rückgabestudien ab.',
    '10.1016/j.jfineco.2015.07.003': 'Schwerpunkt auf Kapitalmarktanomalien. Die direktere Studie zu Anlegerflüssen von Frazzini und Lamont ist enthalten.',
}
METHODS = {
    '10.1111/eufm.12531': 'Empirische Portfoliokonstruktion mit ESG-, SDG- und Sentimentmerkmalen.',
    '10.1080/0015198x.2024.2350952': 'Methodenbeitrag für die Liquiditätsprognose im aktiven Unternehmensanleiheportfolio.',
    '10.1080/20430795.2024.2377551': 'Angewandter Methodenbeitrag zur Konstruktion nachhaltiger Portfolios.',
    '10.1287/mnsc.2020.3696': 'Direkte Anwendung von ML auf Hedgefondsrenditen und Fondsauswahl.',
    '10.1287/mnsc.2016.2644': 'Übertragbare Methodik zur Portfoliokonstruktion als Ergänzung zu den empirischen Fondsarbeiten.',
    '10.1080/14697688.2024.2357733': 'Angewandte Portfoliooptimierung unter Leverage- und Inflationsbedingungen.',
}
THEORY = {
    '10.1111/jofi.12140', '10.1111/0022-1082.00319', '10.1016/j.jfineco.2005.05.010',
    '10.1016/j.jfineco.2020.11.001', '10.1016/j.jfineco.2021.09.009',
    '10.1287/mnsc.2016.2644', '10.1080/14697688.2024.2357733',
    '10.1111/jofi.13123',
}
FOCUS = re.compile(r'\balphas?\b|skill|timing|stock.pick|excess return|active share|outperform',re.I)

def read(path):
    return json.loads(path.read_text())

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

def write(name,data):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

def clean(value):
    return ' '.join(re.sub(r'</?(?:i|b|em|strong|sup|sub)>','',html.unescape(value)).split())

def title_key(value):
    return re.sub(r'[^a-z0-9]', '',unicodedata.normalize('NFKD',clean(value).casefold())
                  .encode('ascii','ignore').decode())

def journal(value):
    return clean(value).removeprefix('The ')

inventory = {title_key(r['Journal']): r for r in
             rows(ARCHIVE/'00_JournalInventur/JournalInventur.csv')}
hits = {r['DOI']:r for r in rows(ARCHIVE/'Recherche/Suchtreffer.csv')}
pilot_dir = ARCHIVE/'Test_JF'
pilot = {r['doi'].lower(): r for r in read(ROOT/'jf_kandidaten.json')}
hashes = {name: digest for digest,name in
          (line.split('  ',1) for line in (pilot_dir/'Pruefsummen.sha256').read_text().splitlines())}
for p in pilot.values():
    path = pilot_dir / p['filename']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes[path.name]

sources = [
    ROOT/'research_core.json', ROOT/'research_fixed_alternatives.json',
    ROOT/'research_esg_behavior_ml.json', ARCHIVE/'Recherche/Methoden_Kandidaten.json',
    OUT/'Ergaenzungen_geprueft.json',
]
included, excluded = [], []
seen_doi, seen_title = {}, {}
for source in sources:
    for item in read(source):
        doi = item['doi'].lower()
        hit = hits.get(doi,{})
        title = clean(item.get('title') or hit.get('Titel',''))
        j = journal(item.get('journal') or hit.get('Journal',''))
        inv = inventory.get(title_key(j))
        key = title_key(title)
        reason = DEFER.get(doi)
        status = 'Reserve'
        if item.get('error'):
            reason = 'DOI-Abgleich offen: ' + item['error'].split(' for url:')[0]
            status = 'Metadaten offen'
        elif doi in seen_doi or key in seen_title:
            reason = 'Bereits berücksichtigt unter ' + (seen_doi.get(doi) or seen_title[key])
            status = 'Dublette'
            retained = next(r for r in included if r['doi']==(seen_doi.get(doi) or seen_title[key]))
            other = item.get('primary_cluster')
            if other and other != retained['primary_cluster'] and other not in retained['secondary_clusters']:
                retained['secondary_clusters'].append(other)
            retained['asset_classes'] = list(dict.fromkeys(retained['asset_classes'] + item.get('asset_classes',[])))
        elif not inv or inv['Zugriffsstatus']=='kein Zugriff':
            reason = 'Journal liegt außerhalb der geprüften und zur Suche freigegebenen Inventur.'
            status = 'Außerhalb der geprüften Inventur'
        elif item.get('candidate_only') and doi not in METHODS and not reason:
            reason = 'Inhaltliche Prüfung noch offen.'
        if reason:
            excluded.append(dict(DOI=doi,Titel=title,Journal=j,Jahr=item.get('year'),
                                 Status=status,Grund=reason,Quelle=item.get('metadata_source') or item.get('source_url','')))
            continue
        primary = item.get('primary_cluster')
        if item.get('cluster_override'):
            primary = next(c for c in CLUSTERS if c.startswith(item['cluster_override']+'_'))
        secondary = [x for x in [item.get('primary_cluster')] if x and x != primary]
        if item['year'] < 2000 and primary != '10_Foundational':
            secondary.append(primary)
            primary = '10_Foundational'
        assert primary in CLUSTERS
        pilot_path = str((pilot_dir / pilot[doi]['filename']).relative_to(ARCHIVE)) if doi in pilot else ''
        empirical = doi not in THEORY and not item.get('candidate_only')
        if doi in METHODS:
            empirical = doi in {'10.1111/eufm.12531','10.1080/0015198x.2024.2350952',
                                '10.1080/20430795.2024.2377551','10.1287/mnsc.2020.3696'}
        core = j in CORE
        focus = bool(FOCUS.search(title))
        reason = item.get('selection_reason') or METHODS.get(doi)
        if not reason:
            reason = ('Grundlagenarbeit zur Fondsperformance und Benchmarkwahl.' if item['year'] < 2000
                      else 'Direkter Beitrag zu Überrendite, Anlagefähigkeit oder Timing.' if focus
                      else 'Ergänzt die Evidenz im Themencluster anhand von Fonds oder institutionellen Portfolios.')
        included.append(dict(item,doi=doi,title=title,journal=j,primary_cluster=primary,
            secondary_clusters=secondary,selection_reason=reason,core=core,focus=focus,
            study_type='Empirisch oder datenbasiert' if empirical else 'Methodik oder gemischter Ansatz',
            empirical=empirical,pilot_path=pilot_path,inventory_status=inv['Zugriffsstatus'],
            search_ids=hit.get('Suchlauf_IDs',''),
            metadata_source=item.get('metadata_source') or (item.get('verification_evidence') or {}).get('url') or
            'https://api.crossref.org/works/'+doi))
        seen_doi[doi] = seen_title[key] = doi

included.sort(key=lambda p: (not p['core'],not p['focus'],not p['empirical'],-p['year'],p['doi']))
for paper in included[200:]:
    excluded.append(dict(DOI=paper['doi'],Titel=paper['title'],Journal=paper['journal'],
                         Jahr=paper['year'],Status='Obergrenze',Grund='Nachrangig in der dokumentierten Reihenfolge.',
                         Quelle=paper['metadata_source']))
included = included[:200]
for rank, p in enumerate(included,1):
    p['rank']=rank
    p['priority']='Kernbestand' if p['pilot_path'] else 'Hoch' if p['core'] and p['focus'] else 'Regulär'
assert len(included) == len({p['doi'] for p in included}) == len({title_key(p['title']) for p in included})
assert sum(bool(p['pilot_path']) for p in included)==10
assert set(CLUSTERS)=={p['primary_cluster'] for p in included}
write('Priorisierte_Auswahl.csv',[
    dict(Rang=p['rank'],Titel=p['title'],Autoren=' | '.join(p['authors']), Jahr=p['year'],Journal=p['journal'],
         Volume=p.get('volume'),Issue=p.get('issue'),Seiten=p.get('pages'), DOI=p['doi'],
         Primaercluster=p['primary_cluster'],Querverweise=' | '.join(dict.fromkeys(p['secondary_clusters']+p.get('themes',[]))),
         Assetklassen=' | '.join(p['asset_classes']),Studientyp=p['study_type'],
         Kernjournal='Ja' if p['core'] else 'Nein',Expliziter_Alpha_Skill_Timing_Bezug='Ja' if p['focus'] else 'Weitere Relevanz',
         Begruendung=p['selection_reason'],Prioritaet=p['priority'],Inventurstatus=p['inventory_status'],
         Pilot_Datei=p['pilot_path'],Suchlauf_IDs=p['search_ids'],Verlagsnachweis='https://doi.org/'+p['doi'],
         Metadatenquelle=p['metadata_source']) for p in included])
write('Nicht_in_der_Auswahl.csv', excluded)
(OUT/'Priorisierte_Auswahl.json').write_text(json.dumps(included,ensure_ascii=False,indent=2)+'\n')
clusters = collections.Counter(p['primary_cluster'] for p in included)
assets = collections.Counter(a for p in included for a in set(p['asset_classes']))
counts = collections.Counter(x['Status'] for x in excluded)
lines = '\n'.join(f'| {c} | {clusters[c]} |' for c in CLUSTERS)
asset_lines = '\n'.join(f'| {a} | {count} |' for a,count in assets.most_common())
report = f"""# Auswahl und Priorisierung für das Volltext-Archiv

**{len(included)} eindeutige Papers** aus {len({p['journal'] for p in included})} Journalreihen bilden die Auswahl. Darin sind die **zehn geprüften PDFs aus dem JF-Testlauf** enthalten. Die übrigen **{len(included)-10}** gehen in die Volltextprüfung. Die Auswahl bleibt unter der Obergrenze von 200.

- [Priorisierte Auswahlliste](Priorisierte_Auswahl.csv)
- [Zurückgestellte, ausgeschlossene oder zusammengeführte Kandidaten](Nicht_in_der_Auswahl.csv)
- [Maschinenlesbare Auswahl](Priorisierte_Auswahl.json)

## Auswahlmaßstab

Die Prüfung ging vom Pool mit 148 Kandidaten aus Schritt 2 aus. Zusätzlich wurden 29 Treffer gezielt gegen Verlagsmetadaten geprüft, um spezialisierte Fonds und Assetklassen besser abzudecken. Die Liste enthält nur Journals mit einem Voll- oder Teilzugang laut Inventur. Der Inventurstatus beschreibt den Journalzugang. Die Verfügbarkeit eines einzelnen Papers wird erst bei der Beschaffung geprüft.

Für die Reihenfolge zählen zuerst die sechs im Auftrag genannten Kernjournals, dann ein expliziter Bezug zu Überrenditen, Anlagefähigkeit oder Timing und danach die empirische Substanz als Arbeitsklassifikation. Die Titelmerkmale wurden als Signal für die Reihenfolge genutzt. Die fachliche Aufnahme berücksichtigt auch fondsbezogene Fragen zu Liquidität, Governance, Anlegerverhalten und Methoden. Das Jahr löst Gleichstände. Ältere Beiträge sind auf Grundlagenarbeiten begrenzt.

Die Liste enthält {sum(p['core'] for p in included)} Arbeiten aus den sechs Kernjournals und {sum(p['focus'] for p in included)} mit explizitem Alpha-, Skill- oder Timing-Signal im Titel. Sie umfasst {sum(p['year']<2000 for p in included)} Grundlagenarbeiten vor 2000. Bibliografische Nachweise stehen pro Eintrag in der CSV. Zwei ältere Fassungen mit der gleichen DOI oder einem gleich normalisierten Titel werden als ein Paper behandelt. Die Prüfsummen aller zehn Pilot-PDFs stimmen mit dem Pilotprotokoll überein.

## Themen

| Primärcluster | Papers |
| --- | ---: |
{lines}

## Assetklassen und Fondssegmente

Die Zuordnungen können sich überschneiden. „ESG“, „Aktive ETFs“ und ähnliche Angaben bezeichnen zusätzlich Strategien oder Anlagesegmente.

| Zuordnung | Papers |
| --- | ---: |
{asset_lines}

## Offene Einträge

Die Tabelle der zurückgestellten Kandidaten nennt den Grund je Datensatz. Sie enthält {counts['Dublette']} zusammengeführte Dubletten, {counts['Außerhalb der geprüften Inventur']} Einträge außerhalb der geprüften Inventur, {counts['Reserve']} Reserveeinträge sowie {counts['Metadaten offen']} bei der DOI-Prüfung technisch offene Ergänzungen. {counts['Obergrenze']} Einträge wurden wegen der Obergrenze abgeschnitten.

Die Auswahl deckt alle zehn vorgesehenen Primärcluster ab. Aktienfonds bleiben der größte Teil. Immobilien-, Rohstoff- und Währungsstrategien sind gezielt vertreten. Der Pool enthält keine ausreichend gut belegte Arbeit mit direktem Bezug zu aktiv gemanagten Kryptofonds.
"""
report = report.replace('Zwei ältere Fassungen mit der gleichen DOI oder einem gleich normalisierten Titel werden als ein Paper behandelt.',
                        'Die Deduplizierung erfolgte anhand der DOI und des normalisierten Titels.')
(OUT/'Bericht_Schritt_3.md').write_text(report)
print(json.dumps(dict(selected=len(included),journals=len({p['journal'] for p in included}),
                      pilot=10,clusters=clusters,excluded=counts),ensure_ascii=False,indent=2))
