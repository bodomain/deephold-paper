"""Build a DOI-keyed asset-pricing catalog and retain the existing archive entries."""
import argparse
from collections import Counter
import csv
import html
import json
from pathlib import Path
import re
import unicodedata

from fetch_asset_pricing_metadata import ARCHIVE, OUT, csv_rows, journals

THEMES = {
    'Asset Pricing und Faktorpreise': r'asset pricing|stochastic discount factors?|pricing kernels?|factor models?|factor zoo|factor pricing|risk factors?|cross section of (?:asset|expected|stock|equity) returns',
    'Risikoprämien und Renditeprognose': r'risk premi(?:a|um)|equity premi(?:a|um)|term premi(?:a|um)|variance premi(?:a|um)|liquidity premi(?:a|um)|return predictability|predictable returns?|expected (?:asset |stock |equity |bond )?returns?|excess returns?|abnormal returns?',
    'Renditeanomalien und Replikation': r'return anomal(?:y|ies)|pricing anomal(?:y|ies)|stock market anomal(?:y|ies)|calendar effects?|january effects?|weekend effects?|accrual anomal(?:y|ies)|post earnings announcement drift|earnings drift|dissecting anomalies|replicating anomalies|replication crisis|multiple testing|idiosyncratic volatility puzzle|lottery stocks?',
    'Momentum und Reversal': r'momentum|winner loser|trend following|return reversals?|short term reversals?|price reversals?|contrarian strateg(?:y|ies)',
    'Value, Größe, Qualität und Low Risk': r'value premi(?:a|um)|value and momentum|value investing|value factor|value strateg(?:y|ies)|book to market|size effect|size factor|quality minus junk|quality factor|profitability factor|gross profitability|low volatility|low risk anomaly|low beta|betting against beta',
    'Carry und Zinsstruktur': r'carry trad(?:e|es|ing)|carry strateg(?:y|ies)|currency carry|bond carry|yield curve|term structure of (?:interest rates|bond returns)|forward premi(?:a|um)|uncovered interest parity|covered interest parity',
    'Markteffizienz, Verhalten und Arbitrage': r'investor (?:attention|sentiment|behavior|behaviour|beliefs)|limited attention|limits (?:to|of) arbitrage|market efficiency|efficient markets?|overreaction|underreaction|disposition effect|noise traders?|price discovery|market (?:manipulation|fragmentation)|short sale constraints?',
    'Liquidität, Mikrostruktur und Handelskosten': r'market microstructure|market liquidity|liquidity risk|liquidity commonality|liquidity provision|illiquidity|market making|bid ask spreads?|order (?:flow|books?)|transaction costs?|trading costs?|price impact|algorithmic trad(?:ing|ers?)|high frequency trad(?:ing|ers?)',
    'Volatilität, Optionen und Tail Risk': r'volatility (?:risk|premi(?:a|um)|managed|timing|forecast(?:s|ing))|variance swaps?|implied volatility|option returns?|options pricing|tail risk|jump risk|volatility smiles?|volatility skew|disaster risk|option implied',
    'Portfolio und systematische Strategien': r'portfolio (?:construction|choice|selection|optimization|optimisation|weights?|sorts?)|asset allocation|portfolio strateg(?:y|ies)|investment strateg(?:y|ies)|quantitative investing|systematic investing|style premia|factor investing|tactical allocation|risk parity|smart beta|long short (?:portfolios?|strateg(?:y|ies))',
    'ML und empirische Methoden': r'machine learning|deep learning|neural networks?|out of sample|data snooping|cross validation|false discovery|high dimensional (?:asset pricing|factor models?)',
    'Klima und nachhaltige Strategien': r'carbon premi(?:a|um)|climate risk|climate hedg\w*|greenium|sustainable investing|responsible investing|esg efficient',
    'Rates, Credit und Anleihen': r'bond returns?|bond (?:markets?|pricing)|credit spreads?|credit risk premi(?:a|um)|treasury returns?|municipal bonds?|bond risk premi(?:a|um)|credit default swaps?',
    'Währung und internationale Märkte': r'exchange rate (?:returns?|predictability|risk premi(?:a|um))|currency returns?|currency markets?|foreign exchange|currency factors?|local currency bond|currency hedg\w*',
    'Rohstoffe und Futures': r'commodity futures|commodity returns?|commodit(?:y|ies) (?:markets?|portfolios?|risk premi(?:a|um))|futures returns?|futures markets?',
    'Immobilien und Private Markets': r'housing returns?|real estate returns?|real estate risk|reit returns?|real estate risk premi(?:a|um)|private equity returns?|private equity performance|private market returns?',
    'Krypto und digitale Märkte': r'cryptocurrenc(?:y|ies)|bitcoin|digital asset returns?|crypto assets?|crypto markets?|decentralized finance',
}
ASSETS = {
    'Aktien': r'equit(?:y|ies)|stock returns?|stocks?|share prices?',
    'Anleihen und Kredit': r'bonds?|credit spreads?|fixed income|treasur(?:y|ies)|credit default swaps?',
    'Währungen': r'currenc(?:y|ies)|exchange rate|foreign exchange',
    'Rohstoffe': r'commodit(?:y|ies)|oil futures|gold futures',
    'Immobilien': r'property markets?|real estate|housing|reits?|mortgage backed',
    'Krypto': r'cryptocurrenc(?:y|ies)|bitcoin|digital assets?|crypto|decentralized finance',
    'Derivate': r'options?|futures|derivatives|swaps?',
    'Private Markets': r'private equity|venture capital|private markets?|private credit',
}
EXACT_ASSET = re.compile(r'\basset pricing\b', re.I)
GENERAL_TERMS = re.compile(r'\b(stock|equity|financial|return|returns|risk|trading|security prices|investment|portfolio|capital markets|asset prices|bonds?|exchange rates?|futures|options)\b', re.I)
METHODS = 'ML und empirische Methoden'
MULTI = re.compile(r'\b(cross asset|multi asset|across asset classes|across markets|across eight markets)\b', re.I)
NON_ARTICLE = re.compile(r'^(?:erratum|corrigendum|correction:? |addendum|editorial(?: board)?$|front matter|back matter|masthead|table of contents|index to volume|book reviews?\b|call for papers\b)', re.I)
SOURCE = 'https://api.crossref.org/works/'


def norm(value):
    value = html.unescape(re.sub(r'<[^>]*>', ' ', value or ''))
    value = unicodedata.normalize('NFKC', value)
    return ' '.join(re.sub(r'[-‐‑–—]', ' ', value).split())


def compiled(patterns):
    return {name: re.compile(r'\b(?:' + pattern + r')\b', re.I) for name, pattern in patterns.items()}


def encode_names(names):
    return ' | '.join(' '.join(filter(None, (a.get('given'), a.get('family'))))
                      for a in names if a.get('family') or a.get('given'))


def save(path, rows, fields=None):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def crossref_record(p, journal, inventory):
    doi = p['DOI'].casefold()
    versions = p.get('container-title') or [journal]
    return {'DOI': doi, 'Titel': ' '.join(p.get('title') or []),
            'Autoren': encode_names(p.get('author', [])),
            'Jahr': (p.get('published', {}).get('date-parts') or [['']])[0][0],
            'Journal': journal, 'Zeitschrift_laut_DOI': versions[0], 'Band': p.get('volume', ''),
            'Heft': p.get('issue', ''), 'Seiten_Artikelnummer': p.get('page') or p.get('article-number', ''),
            'Abstract_bei_Crossref': 'Ja' if norm(p.get('abstract')) else 'Nein',
            'Asset_Pricing_im_Titel': 'Ja' if EXACT_ASSET.search(norm(' '.join(p.get('title') or []))) else '',
            'Asset_Pricing_im_Abstract': 'Ja' if EXACT_ASSET.search(norm(p.get('abstract'))) else '',
            'Themen_Titel': '', 'Themen_Abstract': '', 'Assetklassen': '', 'Erfassungsgrund': '',
            'Metadatenquelle': SOURCE+doi, 'DOI_Link': 'https://doi.org/'+doi,
            'FernUni_Zugang_laut_Inventur': inventory.get('Zugriffsstatus', ''),
            'FernUni_EZB': inventory.get('Link', ''), 'Alternative_DOIs': ''}


def classify(p, row, theme_patterns, asset_patterns):
    title, abstract = norm(row['Titel']), norm(p.get('abstract'))
    if not title or NON_ARTICLE.search(title):
        return False
    corpus = title+' '+abstract
    titled = [name for name, rx in theme_patterns.items() if rx.search(title)]
    abstracted = [name for name, rx in theme_patterns.items() if rx.search(abstract)]
    # A generic ML or validation term needs a finance context.
    if not GENERAL_TERMS.search(corpus):
        titled = [name for name in titled if name != METHODS]
        abstracted = [name for name in abstracted if name != METHODS]
    assets = [name for name, rx in asset_patterns.items() if rx.search(corpus)]
    if MULTI.search(corpus):
        assets.append('Assetklassenübergreifend')
    row.update(Themen_Titel=' | '.join(titled), Themen_Abstract=' | '.join(abstracted),
               Assetklassen=' | '.join(assets))
    if titled:
        row['Erfassungsgrund'] = 'Thematisches Titelsignal'
    elif abstracted:
        row['Erfassungsgrund'] = 'Thematisches Abstractsignal'
    return bool(titled or abstracted)


def main(cache):
    theme_patterns, asset_patterns = compiled(THEMES), compiled(ASSETS)
    inventory = {row['Journal']: row for row,_ in journals()}
    full_index, screened = {}, {}
    report = []
    for name, issn in ((row['Journal'], issn) for row,issn in journals()):
        status = json.loads((cache/(issn+'.status.json')).read_text())
        counts = Counter()
        indexed = cache/(issn+'.jsonl')
        with indexed.open(encoding='utf-8') as stream:
            for line in stream:
                w=json.loads(line)
                row=crossref_record(w,name,inventory[name])
                if row['DOI'] in full_index:
                    counts['other_issn']+=1
                    continue
                full_index[row['DOI']]=row
                if classify(w,row,theme_patterns,asset_patterns):
                    screened[row['DOI']]=row
                    counts['candidate']+=1
                    counts['title']+=bool(row['Themen_Titel'])
                    counts['exact']+=bool(row['Asset_Pricing_im_Titel'] or row['Asset_Pricing_im_Abstract'])
        status.update(Trefferdatensaetze=counts['candidate'],Mit_Themensignal_im_Titel=counts['title'],
                      Mit_Asset_Pricing_Wortgruppe=counts['exact'],DOI_schon_anderer_Reihe_zugeordnet=counts['other_issn'])
        report.append(status)
    reference_path=OUT/'Referenzarbeiten.csv'
    references = csv_rows(reference_path)
    catalog_references=[]
    for seed in references:
        doi=seed['DOI']
        row=full_index.get(doi)
        if row is None:
            source=cache/(doi.replace('/', '_')+'.reference.json')
            if not source.exists():
                continue
            record=json.loads(source.read_text())
            row=crossref_record(record,seed['Journal'],inventory.get(seed['Journal'],{}))
            classify(record,row,theme_patterns,asset_patterns)
        row['Erfassungsgrund']='Gezielt ausgewählte Referenzarbeit'
        row['Assetklassen']=seed['Assetklassen'] or row['Assetklassen']
        screened[doi]=row
        catalog_references.append(dict(row,Schwerpunkt=seed['Schwerpunkt']))
    existing = csv_rows(ARCHIVE/'Download_Protokoll.csv')
    status_by_doi = {}
    for article in existing:
        doi=article['DOI'].casefold()
        status_by_doi[doi] = article
        if doi in screened:
            continue
        row=full_index.get(doi) or crossref_record(
            {'DOI':doi,'title':[article['Titel']], 'published':{'date-parts':[[article['Jahr']]]}},
            article['Journal'],inventory.get(article['Journal'],{}))
        row.update(Autoren=article['Autoren'], Assetklassen=article['Assetklassen'],
                   Erfassungsgrund='Bestehender Fondsmanagement-Bestand')
        screened[doi]=row
    pdf_logs=OUT/'Volltext_Protokoll.csv'
    if pdf_logs.exists():
        status_by_doi.update({row['DOI']: row for row in csv_rows(pdf_logs)})
    master=[]
    bibliographic={}
    for row in sorted(screened.values(),key=lambda r:(r['DOI'] not in status_by_doi,
                                                       r['Erfassungsgrund']!='Gezielt ausgewählte Referenzarbeit',
                                                       -int(r['Jahr'] or 0),r['Titel'])):
        active=status_by_doi.get(row['DOI'], {})
        row.update(PDF_Pfad=active.get('Dateiname_Pfad',''), Fassung=active.get('Fassung',''),
                   PDF_Quelle=active.get('Datei_Quelle',''),
                   Status_Volltext='PDF geprüft' if active.get('Dateiname_Pfad') else
                   ('Einzelabruf offen' if active else 'Volltext noch nicht geprüft'))
        author = row['Autoren'].split(' | ')[0]
        key=(norm(row['Titel']).casefold(),norm(author).casefold(),int(row['Jahr'] or 0))
        if key in bibliographic and key[1]:
            prev=bibliographic[key]
            prev['Alternative_DOIs']=' | '.join(filter(None,(prev['Alternative_DOIs'],row['DOI'])))
            continue
        bibliographic[key]=row
        master.append(row)
    for row in catalog_references:
        current=next((m for m in master if m['DOI']==row['DOI']),None)
        if current:
            row.update(PDF_Pfad=current['PDF_Pfad'],Status_Volltext=current['Status_Volltext'])
        else:
            row.update(PDF_Pfad='',Status_Volltext='Bibliografisch zusammengeführt')
    save(OUT/'Paper_Datenbank.csv',master)
    save(OUT/'Referenzarbeiten_Metadaten.csv',catalog_references)
    save(OUT/'Journalabdeckung.csv',report)
    save(OUT/'Suchmuster.csv',[{'Thema':k,'Regex':v,'Felder':'Titel und verfügbarer Abstract'} for k,v in THEMES.items()])
    print('Katalog',len(master),'DOI im geprüften Rohbestand',len(full_index),
          'Abstracts im Rohbestand',sum(row['Abstract_bei_Crossref']=='Ja' for row in full_index.values()),
          'Referenzen',len(catalog_references),'PDF',sum(bool(r['PDF_Pfad']) for r in master),
          'Journalreihen',len(report),'vollständige Cursor',sum(r['Status']=='Cursor vollständig' for r in report))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    main(parser.parse_args().cache)
