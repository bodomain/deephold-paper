"""Archive verified public versions without opening licensed publisher sessions."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import re
import time
from urllib.parse import quote

from archive_open_access import ARCHIVE, fetch_public, filename, key, sha, validate
from build_asset_pricing_catalog import OUT, csv_rows, save

PUBLIC = {
    '10.1111/jofi.12021': (
        'https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf',
        'Akzeptiertes Manuskript', 'Copenhagen Business School Research Portal'),
    '10.1016/j.jfineco.2011.11.003': (
        'https://w4.stern.nyu.edu/facdir/lpederse/papers/TimeSeriesMomentum.pdf',
        'Verlagsfassung auf Autorenseite', 'NYU Stern'),
    '10.1016/j.jfineco.2017.11.002': (
        'https://research-api.cbs.dk/ws/files/57294842/lasse_heje_pedersen_et_al_carry_acceptedmanuscript.pdf',
        'Akzeptiertes Manuskript', 'Copenhagen Business School Research Portal'),
    '10.1111/jofi.13395': (
        'https://lbsresearch.london.edu/id/eprint/3716/1/The%20Journal%20of%20Finance%20-%202024%20-%20DeMIGUEL%20-%20A%20Multifactor%20Perspective%20on%20Volatility%E2%80%90Managed%20Portfolios.pdf',
        'Verlagsfassung laut Repositorium', 'London Business School Research Online'),
    '10.1111/j.1540-6261.2006.00885.x': (
        'https://pages.stern.nyu.edu/~jwurgler/papers/wurgler_baker_cross_section.pdf',
        'Autorenfassung', 'NYU Stern'),
    '10.1093/rfs/hhy131': (
        'https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2019rfs.pdf',
        'Verlagsfassung auf Forschungsseite', 'Global-q, Forschungsseite der Autoren'),
    '10.1111/j.1540-6261.2011.01655.x': (
        'https://web.mit.edu/wangj/www/pap/BaoPanWang11.pdf',
        'Verlagsfassung auf Autorenseite', 'MIT'),
    '10.1016/j.jfineco.2014.10.010': (
        'https://breesefine7110.tulane.edu/wp-content/uploads/sites/16/2019/09/Fama-French-5-factor-model-JFE.pdf',
        'Verlagsfassung aus öffentlichen Seminarunterlagen', 'Tulane University'),
    '10.1561/104.00000112': (
        'https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf',
        'FEDS Working Paper 2021-037', 'Federal Reserve Board'),
    '10.1093/rapstu/raac007': ('https://rcea.org/wp-content/uploads/2021/05/Borri.pdf', 'Working Paper', 'Rimini Centre for Economic Analysis'),
    '10.1111/jofi.12096': ('https://www.tias.edu/docs/default-source/Kennisartikelen/an-anatomy-of-commodity-futures-risk-premia-szymanowska-and-de-roon-and-nijman-and-van-den-goorbergh-%282013%29.pdf?sfvrsn=19f459dd_6', 'Autorenfassung', 'TIAS School for Business and Society'),
    '10.1111/jofi.12845': ('https://www.carloalberto.org/wp-content/uploads/2018/11/Liquidityprovision-Luxembourg2.pdf', 'Working Paper', 'Collegio Carlo Alberto'),
    '10.1016/j.jfineco.2012.06.009': ('https://faculty.washington.edu/ss1110/IF/Sarno%20Currency%20Momentum%20JFE%20%281%29.pdf', 'Verlagsfassung aus öffentlichen Seminarunterlagen', 'University of Washington'),
    '10.1017/s0022109017000801': ('https://www.anderson.ucla.edu/documents/areas/fac/finance/mikhail%20Chernov.pdf', 'Working Paper', 'UCLA Anderson'),
    '10.1017/s0022109010000700': ('https://ruslangoyenko.com/wp-content/uploads/2019/07/Goyenko-Subrahmanyam-Ukhov-JFQA-2011.pdf', 'Verlagsfassung auf Autorenseite', 'Ruslan Goyenko'),
    '10.1111/jofi.12718': ('https://www.anderson.ucla.edu/documents/areas/adm/Anomalies%20and%20News.pdf', 'Working Paper', 'UCLA Anderson'),
    '10.1016/j.jfineco.2013.01.003': ('https://mysimon.rochester.edu/novy-marx/research/OSoV.pdf', 'Autorenfassung', 'University of Rochester'),
    '10.1111/j.1540-6261.1952.tb01525.x': ('https://traders.berkeley.edu/papers/Markowitz.pdf', 'Verlagsfassung aus öffentlichen Lehrunterlagen', 'University of California, Berkeley'),
    '10.1111/j.1540-6261.1993.tb04702.x': ('https://www.bauer.uh.edu/rsusmel/phd/jegadeesh-titman93.pdf', 'Verlagsfassung aus öffentlichen Lehrunterlagen', 'University of Houston'),
    '10.1016/0304-405x(93)90023-5': ('https://people.duke.edu/~charvey/Teaching/BA453_2006/FF_Common_risk.pdf', 'Verlagsfassung aus öffentlichen Lehrunterlagen', 'Duke University'),
    '10.1086/260061': ('https://people.hec.edu/rosu/wp-content/uploads/sites/43/2023/09/Fama-MacBeth-Risk-return-and-equilibrium-Empirical-tests-1973.pdf', 'Verlagsfassung aus öffentlichen Lehrunterlagen', 'HEC Paris'),
    '10.1287/mnsc.2016.2602': ('https://www.oar-rao.bank-banque-canada.ca/record/2431/files/wp2014-13.pdf', 'Bank of Canada Working Paper 2014-13', 'Bank of Canada'),
    '10.3905/jpm.2017.44.1.015': ('https://fairmodel.econ.yale.edu/ec439/hurst.pdf', 'Verlagsfassung aus öffentlichen Lehrunterlagen', 'Yale University'),
    '10.3905/jpm.2014.40.5.075': ('https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JPM-Fact-Fiction-and-Momentum-Investing.pdf', 'Verlagsfassung auf Autorenseite', 'AQR Capital Management'),
    '10.2469/faj.v67.n1.4': ('https://pages.stern.nyu.edu/~jwurgler/papers/faj-benchmarks.pdf', 'Verlagsfassung (Advance Access) auf Autorenseite', 'NYU Stern'),
    '10.1111/j.1540-6261.1997.tb03807.x': ('https://web.stanford.edu/~piazzesi/Reading/ShleiferVishny1997.pdf', 'Verlagsfassung aus öffentlichen Lehrunterlagen', 'Stanford University'),
    '10.1016/s0304-405x(98)00027-0': (
        'https://www.nber.org/system/files/working_papers/w5926/w5926.pdf',
        'NBER Working Paper w5926', 'National Bureau of Economic Research'),
}
NBER = 'https://www.nber.org/research/data/nber-working-papers-and-chapters-metadata'
BUCKETS = {
    'Krypto': 'Krypto', 'Immobilien': 'Immobilien', 'Private Markets': 'Private_Markets',
    'Rohstoffe': 'Rohstoffe', 'Währungen': 'Waehrungen', 'Anleihen und Kredit': 'Anleihen_Kredit',
    'Assetklassenübergreifend': 'Assetklassenuebergreifend', 'Aktien': 'Aktien', 'Derivate': 'Derivate',
}

def wp_index(path):
    out = defaultdict(list)
    with path.open(encoding='utf-8-sig', errors='replace', newline='') as stream:
        for r in csv.DictReader(stream, delimiter='\t'):
            if re.fullmatch(r'w\d+', r['paper']):
                out[key(r['title'])].append(r)
    return out


def sources(row, index):
    doi = row['DOI']
    candidates = [PUBLIC[doi]] if doi in PUBLIC else []
    author = row['Autoren'].split(' | ')[0]
    surname = key(author.split()[-1]) if author.split() else ''
    for record in index[key(row['Titel'])]:
        if surname and surname in key(record['author']):
            wp = record['paper']
            candidates.append((f'https://www.nber.org/system/files/working_papers/{wp}/{wp}.pdf',
                               f'NBER Working Paper {wp}', NBER))
    return candidates


def load_state(path):
    return json.loads(path.read_text()) if path.exists() else None


def work(job):
    row, urls, directory = job
    doi = row['DOI']
    state_path = directory / (quote(doi, safe='')+'.json')
    state = load_state(state_path)
    if state:
        if state['Status'] == 'Erfolg':
            return state
        urls = [entry for entry in urls if entry[0] not in state['Versuche']]
        if not urls:
            return state
    attempts = []
    record = dict(DOI=doi, Titel=row['Titel'], Autoren=row['Autoren'], Jahr=row['Jahr'],
                  Journal=row['Journal'], Assetklassen=row['Assetklassen'], DOI_Link=row['DOI_Link'],
                  FernUni_EZB=row['FernUni_EZB'], Status='Einzelabruf offen', Dateiname_Pfad='',
                  Datei_Quelle='', Fassung='', SHA256='', Seiten_PDF='', Recherchequellen='',
                  Versuche='', Abrufnachweis=str(state_path.relative_to(ARCHIVE)))
    if not urls:
        record['Versuche']='Öffentlicher Direktfund in den abgeglichenen Quellen offen'
    paper = {'title':row['Titel'], 'authors':row['Autoren'].split(' | '),'year':row['Jahr']}
    for url, version, source in urls:
        try:
            time.sleep(.25)
            final, data=fetch_public(url)
            pages=validate(data,paper)
            if not pages:
                attempts.append((url,source,'PDF-Titel, Erstautor oder Volltextstruktur nicht bestätigt'))
                continue
            known = row['Assetklassen'].split(' | ')[0]
            folder = ARCHIVE/'Asset_Pricing_Volltexte'/BUCKETS.get(known,'Allgemein')
            folder.mkdir(parents=True, exist_ok=True)
            target = folder/filename(paper)
            if target.exists():
                suffix = sha(doi.encode())[:8]
                target = target.with_name(target.stem[:47]+'_'+suffix+'.pdf')
            with target.open('xb') as stream:
                stream.write(data)
            record.update(Status='Erfolg',Dateiname_Pfad=str(target.relative_to(ARCHIVE)),Datei_Quelle=final,
                          Fassung=version,SHA256=sha(data),Seiten_PDF=pages)
            attempts.append((url,source,'PDF geprüft'))
            break
        except Exception as exc:
            attempts.append((url,source,str(exc).split(' for url:')[0][:195]))
    record['Recherchequellen']=' | '.join(dict.fromkeys(filter(None,
        [(state or {}).get('Recherchequellen',''),*(s for _,s,_ in attempts)])))
    prior = (state or {}).get('Versuche','')
    if not prior.startswith('Öffentlicher Direktfund'):
        record['Versuche'] = prior
    record['Versuche']=' | '.join(filter(None,
        [record['Versuche'],*(f'{result}: {url}' for url,_,result in attempts)]))
    state_path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(doi,record['Status'],record['Fassung'],flush=True)
    return record


def main(nber_metadata, cap, retry=False, extend=False):
    directory = OUT/'Abrufnachweise'
    directory.mkdir(exist_ok=True)
    legacy = csv_rows(ARCHIVE/'Download_Protokoll.csv')
    known_dois = {r['DOI'].casefold() for r in legacy}
    known_titles = {key(r['Titel']) for r in legacy}
    free = cap-sum(bool(r['Dateiname_Pfad']) for r in legacy)
    index = wp_index(nber_metadata)
    catalog = csv_rows(OUT/'Paper_Datenbank.csv')
    by_doi = {row['DOI']:row for row in catalog}
    reference_dois = [r['DOI'] for r in csv_rows(OUT/'Referenzarbeiten_Metadaten.csv') if r['DOI'] in by_doi]
    seen_titles = known_titles.copy()
    selected=[]

    def eligible(row):
        return row['DOI'] not in known_dois and key(row['Titel']) not in seen_titles and bool(row['Autoren'])

    def add(row, urls):
        selected.append((row,urls,directory))
        seen_titles.add(key(row['Titel']))

    prior_log = OUT/'Volltext_Protokoll.csv'
    selection_limit = free
    if retry or extend:
        prior_rows = csv_rows(prior_log)
        for prior in prior_rows:
            row = by_doi[prior['DOI']]
            add(row,sources(row,index) if retry else [])
        selection_limit = len(prior_rows) + max(0, free-sum(bool(row['Dateiname_Pfad']) for row in prior_rows))
    elif prior_log.exists():
        raise ValueError('Bestehendes Protokoll mit --retry-prioritized oder --extend-to-cap fortsetzen')

    for doi in ([] if retry else reference_dois):
        row = by_doi[doi]
        if len(selected) < selection_limit and eligible(row):
            add(row,sources(row,index))
    candidates=[]
    for row in ([] if retry else catalog):
        if eligible(row) and (row['Themen_Titel'] or row['Asset_Pricing_im_Abstract']):
            available=sources(row,index)
            if available:
                candidates.append((row,available))
    candidates.sort(key=lambda item:(not item[0]['Asset_Pricing_im_Titel'],
                                     not item[0]['Themen_Titel'],
                                     -len(item[0]['Themen_Titel'].split(' | ')),
                                     -int(item[0]['Jahr'] or 0)))
    grouped=defaultdict(list)
    for row,urls in candidates:
        group = row['Assetklassen'].split(' | ')[0] or 'Allgemein'
        grouped[group].append((row,urls))
    while len(selected)<selection_limit and any(grouped.values()):
        for group in list(grouped.values()):
            if not group or len(selected)>=selection_limit:
                continue
            row,urls=group.pop(0)
            if eligible(row):
                add(row,urls)
    print('Zur Volltextbeschaffung priorisiert',len(selected),'Höchstzahl neuer Dateien',free,flush=True)
    with ThreadPoolExecutor(max_workers=3) as executor:
        log=list(executor.map(work,selected))
    done=[r for r in log if r['Status']=='Erfolg']
    assert len(done)+sum(bool(r['Dateiname_Pfad']) for r in legacy)<=cap
    original_hashes = {r['SHA256'] for r in legacy if r['SHA256']}
    assert len({r['SHA256'] for r in done})==len(done)
    assert not original_hashes.intersection(r['SHA256'] for r in done)
    assert all(sha((ARCHIVE/r['Dateiname_Pfad']).read_bytes())==r['SHA256'] for r in done)
    save(OUT/'Volltext_Protokoll.csv',log)
    manual=[]
    for row in log:
        if row['Status']=='Erfolg':
            continue
        manual.append(dict(row,Naechster_Schritt=('FernUni-EZB und DOI einzeln prüfen, bei Lizenzlücke autorisierte '
                    'Fassung suchen oder Fernleihe anfragen.' if row['FernUni_EZB'] else
                    'Zugang für das Journal manuell prüfen oder eine autorisierte Fassung beziehungsweise Fernleihe suchen.')))
    if manual:
        save(OUT/'Volltext_Offen.csv',manual)
    print('Neue geprüfte Volltexte',len(done),'Offen unter den priorisierten',len(manual),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('nber_metadata',type=Path)
    parser.add_argument('--pdf-cap',type=int,default=200)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--retry-prioritized',action='store_true')
    modes.add_argument('--extend-to-cap',action='store_true')
    opt=parser.parse_args()
    main(opt.nber_metadata,opt.pdf_cap,opt.retry_prioritized,opt.extend_to_cap)
