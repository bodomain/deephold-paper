"""Collect public open-access copies and reuse PDFs already in the archive.

No authenticated publisher requests are made.
"""
import collections
import concurrent.futures
import csv
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unicodedata
from urllib.parse import quote, urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'ActiveManagement_Literatur'
PAPERS = json.loads((ARCHIVE/'Auswahl/Priorisierte_Auswahl.json').read_text())
STATE = ARCHIVE/'99_NichtBeschaffbar'
EVIDENCE = STATE/'Abrufnachweise'
EVIDENCE.mkdir(parents=True, exist_ok=True)
PILOT = ARCHIVE/'Test_JF'
MANIFEST = {name: digest for digest,name in
            (line.split('  ',1) for line in (PILOT/'Pruefsummen.sha256').read_text().splitlines())}
HEADERS = {'User-Agent':'Personal academic bibliography / open-access reference retrieval'}
PUBLIC_WORKING_PAPER_HOSTS = {'www.nber.org','www.iza.org','docs.iza.org','arxiv.org','www.econstor.eu'}
PUBLIC_HOSTS = {'onlinelibrary.wiley.com','www.sciencedirect.com','link.springer.com',
                'academic.oup.com','www.tandfonline.com','www.cambridge.org','pubsonline.informs.org'}
BLOCK = re.compile(r'ub-proxy|sci.?hub|libgen|annas.archive', re.I)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def key(text):
    text = unicodedata.normalize('NFKD', html.unescape(text))
    text = text.replace('’', '').replace("'",'').casefold()
    return ''.join(c for c in text if c.isalnum() and c.isascii())

def filename(p):
    author = re.sub(r'[^a-zA-Z0-9]', '', unicodedata.normalize('NFKD',
        p['authors'][0].split()[-1].split(',')[0]).encode('ascii','ignore').decode())
    title = unicodedata.normalize('NFKD',p['title']).encode('ascii','ignore').decode()
    stem = re.sub(r'[^A-Za-z0-9]+','_',title).strip('_')
    prefix = f"{p['year']}_{author}_"
    return prefix + stem[:56-len(prefix)].rstrip('_') + '.pdf'

def allowed(url):
    parts = urlsplit(url or '')
    return parts.scheme == 'https' and bool(parts.hostname) and not BLOCK.search(parts.hostname)

def validate(data,p):
    if not data.startswith(b'%PDF-'):
        return None
    with tempfile.TemporaryDirectory(prefix='fonds_pdf_') as tmp:
        file = Path(tmp)/'paper.pdf'
        file.write_bytes(data)
        info = subprocess.run(['pdfinfo',str(file)],capture_output=True,timeout=10)
        if info.returncode:
            return None
        match = re.search(rb'^Pages:\s+(\d+)',info.stdout,re.M)
        if not match or int(match[1]) < 3:
            return None
        pages = int(match[1])
        result = subprocess.run(['pdftotext','-f','1','-l','4',str(file),'-'],
                                capture_output=True,timeout=12)
        text = result.stdout.decode('utf-8','replace')
        normalized = key(text)
        title = key(p['title'])
        surname = key(p['authors'][0].split()[-1])
        if title not in normalized or (surname and surname not in normalized):
            return None
        # A copyright cover or an online appendix alone is insufficient.
        if re.search(r'online appendix to|internet appendix to|supplementary material for',text[:650],re.I):
            return None
        return pages

def fetch_public(url):
    if not allowed(url):
        raise ValueError('Keine zulässige öffentliche URL')
    r = requests.get(url,headers=HEADERS,timeout=(5,10),stream=True)
    try:
        r.raise_for_status()
        if not allowed(r.url):
            raise ValueError('Weiterleitung außerhalb eines öffentlichen Zugangs')
        chunks = bytearray()
        for chunk in r.iter_content(65536):
            chunks.extend(chunk)
            if len(chunks)>30_000_000:
                raise ValueError('Datei über 30 MB')
        return r.url, bytes(chunks)
    finally:
        r.close()

def obtain(p):
    doi = p['doi']
    result = dict(doi=doi, rank=p['rank'], status='Teilweise', path='', route='',
                  version='', attempts=[], next_step='Manuell über FernUni prüfen',
                  resolver='https://doi.org/'+doi)
    url = 'https://api.openalex.org/works/https://doi.org/'+quote(doi,safe='/')
    locations = []
    try:
        response = requests.get(url,params={'select':'doi,locations,best_oa_location'},timeout=(5,9))
        response.raise_for_status()
        record = response.json()
        if (record.get('doi') or '').lower() != 'https://doi.org/'+doi:
            raise ValueError('DOI stimmt im OA-Index nicht überein')
        locations = record.get('locations') or []
        result['oa_index'] = 'Geprüft'
    except (requests.RequestException,ValueError) as error:
        result['oa_index'] = f'Technisch offen ({type(error).__name__}, HTTP {getattr(getattr(error,"response",None),"status_code","–")})'
    ordered = sorted(locations,key=lambda l:({'publishedVersion':0,'acceptedVersion':1,'submittedVersion':2}.get(l.get('version'),3),
                                              not bool(l.get('pdf_url'))))
    candidates, used = [], set()
    if p.get('legal_OA_pdf_url'):
        candidates.append((p['legal_OA_pdf_url'],'Repositorium','Fassung laut Quelle',None))
    for loc in ordered:
        source = loc.get('source') or {}
        if not loc.get('is_oa'):
            continue
        repository = source.get('type') == 'repository'
        landing = loc.get('landing_page_url')
        pdf = loc.get('pdf_url')
        lic = loc.get('license')
        version = loc.get('version') or 'Fassung laut Quelle offen'
        if not repository and not (lic or '').startswith('cc-'):
            if landing:
                result['attempts'].append(dict(url=landing,outcome='Öffentlicher Hinweis ohne bestätigte offene Verlagslizenz'))
            continue
        if pdf:
            candidates.append((pdf,'Repositorium' if repository else 'OA',version,lic))
        if repository and landing:
            candidates.append((landing,'Repositorium',version,lic))
    for url, route, version, license_name in candidates[:10]:
        if not allowed(url) or url in used:
            continue
        used.add(url)
        attempt = dict(url=url)
        result['attempts'].append(attempt)
        try:
            final, data = fetch_public(url)
            if not data.startswith(b'%PDF-') and route=='Repositorium':
                soup = BeautifulSoup(data,'html.parser')
                meta = soup.find('meta',attrs={'name':re.compile('^citation_pdf_url$',re.I)})
                destination = meta.get('content') if meta else None
                if not destination and urlsplit(final).hostname in PUBLIC_WORKING_PAPER_HOSTS:
                    link = soup.find('a',href=re.compile(r'\.pdf(?:[?#]|$)',re.I))
                    destination = link.get('href') if link else None
                if destination:
                    destination = urljoin(final,destination)
                    if urlsplit(destination).hostname in PUBLIC_HOSTS:
                        raise ValueError('Repositorio­rium verweist auf die Verlagsplattform')
                    final,data = fetch_public(destination)
            pages = validate(data,p)
            if not pages:
                attempt['outcome'] = 'Kein anhand von Titel, Autor und PDF-Struktur bestätigter Volltext'
                continue
            attempt['outcome'] = 'PDF geprüft'
            result.update(status='Erfolg',route=route,version=version,url=final,license=license_name,
                          pages=pages,sha256=sha(data),next_step='')
            return result, data
        except (requests.RequestException,ValueError,subprocess.SubprocessError) as error:
            if isinstance(error,requests.HTTPError):
                attempt['outcome'] = f'HTTP {error.response.status_code}'
            else:
                attempt['outcome'] = str(error)[:160]
    reason = 'Kein verified publicly downloadable PDF'
    result['reason'] = ('Kein geprüfter frei abrufbarer Volltext. Lizenzierte Fassung manuell prüfen.'
                         if result['oa_index']=='Geprüft' else
                         'OA-Index technisch offen. Repositorium oder Bibliotheksvolltext manuell prüfen.')
    return result, None

def migrate(p, target):
    source = ARCHIVE/p['pilot_path']
    expected = MANIFEST[source.name]
    found = source if source.exists() else target
    assert found.is_file() and sha(found.read_bytes())==expected, source
    if found == source:
        assert not target.exists(), target
        source.rename(target)
    return dict(doi=p['doi'],rank=p['rank'],status='Erfolg',route='Verlag (Pilotbestand)',
                version='Verlagsfassung',path=str(target.relative_to(ARCHIVE)),sha256=expected,
                attempts=[],next_step='',resolver='https://doi.org/'+p['doi'])

def run():
    used_paths = set()
    work = []
    for p in PAPERS:
        dest = ARCHIVE/p['primary_cluster']
        dest.mkdir(exist_ok=True)
        target = dest/(Path(p['pilot_path']).name if p['pilot_path'] else filename(p))
        if target in used_paths:
            target = target.with_name(target.stem[:47] + '_' + sha(p['doi'].encode())[:8] + '.pdf')
        assert len(target.name)<=60 and target not in used_paths and target.name.isascii()
        used_paths.add(target)
        snapshot = EVIDENCE/f"{p['rank']:03}.json"
        if snapshot.exists():
            record = json.loads(snapshot.read_text())
            if record['doi'] != p['doi']:
                raise ValueError('Beschaffungsnachweis gehört zu anderer Auswahl')
            if record['status']=='Erfolg':
                assert target.is_file() and sha(target.read_bytes())==record['sha256']
                continue
            if os.environ.get('RETRY_OPEN_ACCESS') != '1':
                continue
        if p['pilot_path']:
            result = migrate(p,target)
            snapshot.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        else:
            if target.exists():
                raise FileExistsError(target)
            work.append((p,target,snapshot))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(obtain,p):(p,target,snapshot) for p,target,snapshot in work}
        for future in concurrent.futures.as_completed(futures):
            p,target,snapshot = futures[future]
            try:
                result, data = future.result()
            except Exception as error:
                result = dict(doi=p['doi'],rank=p['rank'],status='Teilweise',path='',route='',
                              next_step='Manuell prüfen',reason=type(error).__name__,
                              resolver='https://doi.org/'+p['doi'],attempts=[])
                data = None
            if data:
                with target.open('xb') as stream:
                    stream.write(data)
                result['path'] = str(target.relative_to(ARCHIVE))
            snapshot.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
            print(p['rank'],result['status'],result.get('route'),result.get('oa_index',''),flush=True)

if __name__=='__main__':
    run()
