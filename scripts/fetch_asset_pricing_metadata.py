"""Fetch every Crossref journal-article record in the catalog's date window."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date
import json
from pathlib import Path
import time

import requests

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'ActiveManagement_Literatur'
OUT = ARCHIVE / 'Recherche/Asset_Pricing'
INDEX = 'https://api.crossref.org'
FIELDS = 'DOI,title,author,published,container-title,abstract,URL,volume,issue,page,article-number,ISSN'
EXTRA = {
    'Journal of Financial Markets': '1386-4181',
    'Financial Review': '1540-6288',
    'International Review of Financial Analysis': '1057-5219',
    'Journal of Sustainable Finance & Investment': '2043-0795',
    'Journal of Alternative Investments': '1520-3255',
    'Journal of Fixed Income': '1059-8596',
    'Quantitative Finance': '1469-7688',
    'Schmalenbach Journal of Business Research': '2366-6153',
    'Financial Markets and Portfolio Management': '2373-8529',
    'Journal of Finance': '1540-6261',
}
PREDECESSOR = {
    'Financial Markets and Portfolio Management': ('1555-497X',),
    'Review of Finance': ('1382-6662',),
}
SKIP = {'Zeitschrift für Betriebswirtschaft'}


def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def journals():
    raw = json.loads((ROOT / 'journal_quellen.json').read_text())['journals']
    issns = {r['title_requested']: r['issn_print'] or r['issn_electronic'] for r in raw}
    issns.update(EXTRA)
    inventory = csv_rows(ARCHIVE / '00_JournalInventur/JournalInventur.csv')
    extra_inventory = OUT / 'Journal_Ergaenzungen.csv'
    if extra_inventory.exists():
        additions = csv_rows(extra_inventory)
        issns.update({row['Journal']: row['ISSN'] for row in additions})
        inventory.extend(additions)
    return [(row, issns[row['Journal']]) for row in inventory
            if row['Zugriffsstatus'] in {'Vollzugriff', 'Teilzugriff'} and row['Journal'] not in SKIP]


def get(session, url, params):
    for delay in (0, 2, 7):
        if delay:
            time.sleep(delay)
        try:
            response = session.get(url, params=params, timeout=(8, 35))
            response.raise_for_status()
            return response.json()['message']
        except requests.HTTPError as exc:
            if exc.response.status_code not in {429, 500, 502, 503, 504} or delay == 7:
                raise
        except (requests.ConnectionError, requests.Timeout):
            if delay == 7:
                raise


def fetch(job):
    row, issn, cache, end = job
    journal = row['Journal']
    results_path = cache / (issn + '.jsonl')
    state_path = cache / (issn + '.status.json')
    feed = (issn, *PREDECESSOR.get(journal, ()))
    if results_path.exists() and state_path.exists():
        prior = json.loads(state_path.read_text())
        if (prior['Bis'] == end and prior['Status'] == 'Cursor vollständig'
                and prior['Abgerufene_ISSN'] == ' | '.join(feed)):
            return prior
    works = {}
    feeds = []
    totals = 0
    error = ''
    with requests.Session() as session:
        session.headers['User-Agent'] = 'Academic journal bibliography metadata catalog/1.0'
        for feed_issn in feed:
            cursor = '*'
            retrieved = set()
            url = f'{INDEX}/journals/{feed_issn}/works'
            params = {'filter': f'from-pub-date:2000-01-01,until-pub-date:{end},type:journal-article',
                      'rows': 500, 'select': FIELDS}
            feeds.append(requests.Request('GET', url, params=params).prepare().url)
            try:
                while True:
                    body = get(session, url, dict(params, cursor=cursor))
                    batch = body['items']
                    before = len(retrieved)
                    for item in batch:
                        doi = item['DOI'].casefold()
                        retrieved.add(doi)
                        works[doi] = item
                    if len(batch) < params['rows'] or len(retrieved) >= body['total-results']:
                        totals += body['total-results']
                        if len(retrieved) != body['total-results']:
                            error = f'Indexzahl und eindeutige DOI weichen für {feed_issn} ab'
                        break
                    if not body.get('next-cursor'):
                        error = f'Cursor für {feed_issn} vorzeitig beendet'
                        break
                    if len(retrieved) == before:
                        error = f'Keine DOI-Fortschritte für {feed_issn}'
                        break
                    cursor = body['next-cursor']
                    time.sleep(.5)
            except (requests.RequestException, KeyError, ValueError) as exc:
                error = f'{feed_issn}: {str(exc).split(" for url:")[0][:240]}'
    state = {'Journal': journal, 'ISSN': issn, 'Abgerufene_ISSN': ' | '.join(feed),
             'Von': 2000, 'Bis': end, 'Indexzahl_vor_ISSN_Deduplizierung': totals if not error else '',
             'Eindeutige_DOIs': len(works), 'Mit_Abstract': sum(bool(w.get('abstract')) for w in works.values()),
             'Status': 'Cursor vollständig' if not error else 'Technisch offen',
             'Hinweis': error, 'Quelle': ' | '.join(feeds), 'FernUni_EZB': row['Link'],
             'Zugriffsstatus_laut_Inventur': row['Zugriffsstatus'], 'Jahrgaenge_laut_Inventur': row['Abgedeckte_Jahrgaenge']}
    temp = results_path.with_suffix('.tmp')
    with temp.open('w', encoding='utf-8') as stream:
        for item in works.values():
            stream.write(json.dumps(item, ensure_ascii=False)+'\n')
    temp.replace(results_path)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2)+'\n')
    print(journal, state['Eindeutige_DOIs'], state['Mit_Abstract'], state['Status'], error, flush=True)
    return state


def fetch_reference_records(cache):
    seed_file = OUT / 'Referenzarbeiten.csv'
    if not seed_file.exists():
        return
    records = set()
    for path in cache.glob('*.jsonl'):
        with path.open(encoding='utf-8') as stream:
            records.update(json.loads(line)['DOI'].casefold() for line in stream)
    with requests.Session() as session:
        for row in csv_rows(seed_file):
            doi = row['DOI']
            target = cache / (doi.replace('/', '_') + '.reference.json')
            if doi in records or target.exists():
                continue
            try:
                data = get(session, f'{INDEX}/works/{doi}', {})
                if data['DOI'].casefold() == doi:
                    target.write_text(json.dumps(data, ensure_ascii=False))
            except (requests.RequestException, KeyError, ValueError) as exc:
                print('DOI-Einzelprüfung offen', doi, type(exc).__name__, flush=True)
            time.sleep(.5)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--until', default=date.today().isoformat())
    options = parser.parse_args()
    options.cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(fetch, ((row, issn, options.cache, options.until) for row, issn in journals())))
    fetch_reference_records(options.cache)
