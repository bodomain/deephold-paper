"""Verify targeted additions against publisher-deposited DOI records."""
import csv
import html
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

DEST = Path('ActiveManagement_Literatur/Auswahl')
items = list(csv.DictReader((DEST/'Ergaenzungen.tsv').open(), delimiter='\t'))

def verify(item):
    url = 'https://api.crossref.org/works/' + item['DOI']
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        record = response.json()['message']
        assert record['DOI'].lower() == item['DOI'].lower()
        assert record['type'] == 'journal-article'
        return {
            'doi': record['DOI'].lower(),
            'title': html.unescape(record['title'][0]),
            'authors': [' '.join(a[key] for key in ('given','family') if a.get(key))
                        or a['name'] for a in record['author']],
            'journal': html.unescape(record['container-title'][0]),
            'year': (record.get('published-print') or record['published'])['date-parts'][0][0],
            'volume': record.get('volume'),
            'issue': record.get('issue'),
            'pages': record.get('page') or record.get('article-number'),
            'asset_classes': item['Assetklassen'].split(' | '),
            'cluster_override': item['Cluster'],
            'selection_reason': item['Auswahlgrund'],
            'source_url': record['URL'],
            'metadata_source': url,
        }
    except (requests.RequestException, ValueError, KeyError, AssertionError) as exc:
        return {'doi':item['DOI'], 'error':str(exc), 'metadata_source':url}

with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(verify, items))
(DEST/'Ergaenzungen_geprueft.json').write_text(json.dumps(results, ensure_ascii=False, indent=2))
print('Geprüft:', len(results), 'Fehler:', [r['doi'] for r in results if 'error' in r])
