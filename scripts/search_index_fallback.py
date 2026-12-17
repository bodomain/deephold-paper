"""Journal-scoped Crossref retrieval with a local Boolean screen."""
import concurrent.futures
import html
import re
import time
import sys

import requests

from archive_search import CLUSTERS, PAIRS, ROOT, already, query_string, save_record

EXTRA = {
    'Journal of Financial Markets': '1386-4181',
    'Financial Review': '1540-6288',
    'International Review of Financial Analysis': '1057-5219',
    'Journal of Sustainable Finance & Investment': '2043-0795',
    'Journal of Alternative Investments': '1520-3255',
    'Journal of Fixed Income': '1059-8596',
    'Quantitative Finance': '1469-7688',
    'Schmalenbach Journal of Business Research': '2366-6153',
}
import csv
import json

inventory = ROOT / 'ActiveManagement_Literatur/00_JournalInventur/JournalInventur.csv'
issns = {
    item['title_requested']: item['issn_print'] or item['issn_electronic']
    for item in json.loads((ROOT / 'journal_quellen.json').read_text())['journals']
}
issns.update(EXTRA)
SKIP = {'Journal of Investment Management', 'Zeitschrift für Betriebswirtschaft'}
EXACT = r'(?<!\w){}(?:s|es)?(?!\w)'
FIELDS = 'DOI,title,author,published,container-title,abstract,URL,ISSN,type'

def clean(value):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', value)).split())

def matches(corpus, cluster):
    return [term for term in CLUSTERS[cluster]
            if re.search(EXACT.format(re.escape(term)), corpus, re.I)]

def run(job):
    journal, a, b = job
    boolean = query_string(a, b)
    query = {('A','C'):'alpha mutual fund', ('B','C'):'manager skill mutual fund', ('A','D'):'performance hedge fund bond fund', ('C','E'):'mutual fund herding', ('B','D'):'market timing hedge fund', ('C','D'):'ESG sustainable mutual fund', ('A','E'):'machine learning alpha portfolio management'}[a,b]
    label = f'{boolean} [Crossref: kompakte Relevanzabfrage und lokaler Boolescher Filter]'
    record = dict(journal=journal, provider='Crossref (Verlagsmetadaten)', clusters=f'{a} AND {b}',
                  query=label, submitted_query=query, exact_filter=boolean,
                  page_limit=35, window='2000–2026', articles=[])
    if (previous := already(journal,label)) and not previous.get('error'):
        return None
    url = f'https://api.crossref.org/journals/{issns[journal]}/works'
    params = dict(filter='from-pub-date:2000-01-01,until-pub-date:2026-11-22,type:journal-article',
                  rows=35, select=FIELDS, **{'query.bibliographic':query})
    record['url'] = requests.Request('GET', url, params=params).prepare().url
    try:
        for delay in (0, 2, 5):
            time.sleep(delay)
            response = requests.get(url, params=params, timeout=18)
            if response.status_code not in (429, 502, 503, 504):
                break
        response.raise_for_status()
        body = response.json()['message']
        record.update(http=response.status_code, index_total=body['total-results'],
                      examined=len(body['items']))
        for item in body['items']:
            title = (item.get('title') or [''])[0]
            corpus = clean(title+' '+item.get('abstract','')).replace('–','-').replace('‑','-')
            left, right = matches(corpus,a), matches(corpus,b)
            if not title or not left or not right:
                continue
            record['articles'].append(dict(title=title, doi=item['DOI'], url=item.get('URL'),
                year=((item.get('published') or {}).get('date-parts') or [[None]])[0][0],
                matched_terms=left+right, container=(item.get('container-title') or [''])[0]))
    except (requests.RequestException, ValueError, KeyError) as exc:
        record.update(error=f'{type(exc).__name__}: {str(exc)[:200]}')
    record['returned'] = len(record['articles'])
    return record

if __name__ == '__main__':
    from archive_search import OUT
    completed = {r['journal'] for p in OUT.glob('*.json')
                 if (r := json.loads(p.read_text())).get('search_id') and not r.get('error')
                 and r.get('provider') in {'Wiley','taylor','springer'} and r.get('total') is not None}
    supplement = '--supplement' in sys.argv
    journals = [r['Journal'] for r in csv.DictReader(inventory.open(encoding='utf-8-sig'))
                if r['Journal'] not in SKIP and (supplement or r['Journal'] not in completed)]
    jobs = [(j,a,b) for j in journals for a,b in ([('C','D'),('A','E')] if supplement else PAIRS)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        for record in executor.map(run, jobs):
            if record:
                save_record(record)
