"""Register the successful Oxford test and enrich the methods shortlist with DOI metadata."""
import csv
import json
import re

import requests

from archive_search import OUT, save_record

short = json.loads((OUT/'short_oup.json').read_text())
schema = json.loads((OUT/'schema_oup.json').read_text())
assert short['http'] == 200
total = next(re.search(r'1-20 of ([\d,]+)', line)[1] for line in schema['count_context'] if '1-20 of' in line)
articles = []
for article in short['articles']:
    title, url = article['title'], article['url']
    if not title or '#' in url or '/rfs/article/' not in url:
        continue
    record = dict(article)
    match = re.search(re.escape(title)+r'.{0,450}?doi-org\.ub-proxy\.fernuni-hagen\.de/(10\.\d{4,9}/[\w.]+)',short['tail'])
    if match:
        record['doi'] = match[1]
    elif title == schema['chain'][0]['text']:
        record['doi'] = schema['chain'][2]['doi_links'][0].split('.de/',1)[1]
    articles.append(record)
save_record(dict(journal='Review of Financial Studies',provider='Oxford Academic',clusters='A AND C',
    query='alpha AND "mutual fund"', window='Alle Jahrgänge; Fokus ab 2000',page_limit=20,
    url=short['url'],http=200,total=total,articles=articles,returned=len(articles),
    evidence=['short_oup.json','schema_oup.json']))

methods = {
    '10.1111/eufm.12531':['Aktien','ESG'],
    '10.1080/0015198x.2024.2350952':['Unternehmensanleihen'],
    '10.1080/0015198x.2025.2529143':['Assetklassenübergreifend'],
    '10.1080/20430795.2024.2377551':['Aktien','ESG'],
    '10.1287/mnsc.2020.3696':['Hedgefonds'],
    '10.1287/mnsc.2016.2644':['Aktien'],
    '10.1080/14697688.2024.2357733':['Assetklassenübergreifend'],
    '10.1093/rapstu/raaf005':['Internationale Aktien'],
    '10.1093/rfs/hhaf087':['Aktien'],
}
papers = []
for doi, assets in methods.items():
    url = 'https://api.crossref.org/works/'+doi
    try:
        response = requests.get(url,timeout=8)
        response.raise_for_status()
        item = response.json()['message']
        assert item['DOI'].lower() == doi
    except (requests.RequestException, ValueError, KeyError, AssertionError) as exc:
        print(doi,type(exc).__name__,flush=True)
        continue
    year = (item.get('published-print') or item['published'])['date-parts'][0][0]
    papers.append(dict(doi=doi,title=item['title'][0],authors=[
        ' '.join(a[key] for key in ('given','family') if a.get(key)) or a['name']
        for a in item['author']],year=year,journal=item['container-title'][0],
        volume=item.get('volume'),issue=item.get('issue'),pages=item.get('page') or item.get('article-number'),
        primary_cluster='09_ML_AI_Fondsmanagement', asset_classes=assets,
        source_url='https://doi.org/'+doi, metadata_source=url, candidate_only=True))
(OUT/'Methoden_Kandidaten.json').write_text(json.dumps(papers,ensure_ascii=False,indent=2))
print('Methods candidates',len(papers))
