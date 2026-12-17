"""Match the selected papers against public NBER metadata and verified author links."""
import csv
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from archive_open_access import ARCHIVE, EVIDENCE, PAPERS, fetch_public, filename, key, sha, validate

NBER_METADATA = 'https://data.nber.org/nber_paper_chapter_metadata/tsv/ref.tsv'
AUTHORS = {
    '10.1016/j.jfineco.2015.05.002': (
        'https://w4.stern.nyu.edu/finance/docs/pdfs/Seminars/1301w-binsbergen.pdf', 'Working Paper'),
    '10.2469/faj.v69.n4.7': (
        'https://www.petajisto.net/papers/petajisto%202013%20faj%20-%20active%20share.pdf', 'Verlagsfassung auf Autorenseite'),
}

PUBLIC_SOURCES = {
    1: ('https://www.nber.org/system/files/working_papers/w29723/w29723.pdf',
        'NBER Working Paper w29723', NBER_METADATA),
    5: ('https://phildybvig.com/teaching/topicsquantfin17-1/papers/informative%20fund%20size.pdf',
        'Working Paper', 'Öffentliche Seminarunterlagen'),
    8: ('https://www.aqr.com/-/media/AQR/Documents/Insights/Working-Papers/AQR-Deactivating-Active-Share.pdf',
        'Working Paper', 'AQR Capital Management'),
    14: ('https://pages.stern.nyu.edu/eelton/MutualFundTimingAbility.pdf',
         'Verlagsfassung (Advance Access) auf Autorenseite', 'NYU Stern'),
    27: ('https://moninp.github.io/files/pdf/research/LTCM_Redux_draft.pdf',
         'Working Paper', 'Öffentliche Autorenseite'),
    30: ('https://jfe-journal.org/wp-content/uploads/Monetary-policy-and-fragility-in-corporate-bond.pdf',
         'Verlagsfassung', 'Website des Journal of Financial Economics'),
    36: ('https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2020/12/21-20.Zeng2_.pdf',
         'Working Paper', 'Wharton Rodney L. White Center for Financial Research'),
}

def work(job):
    paper, state, record, urls = job
    used = {a['url'] for a in record['attempts']}
    for url,version,source in urls:
        if url in used:
            continue
        result = dict(url=url,discovery_source=source)
        record['attempts'].append(result)
        try:
            final, data = fetch_public(url)
            pages = validate(data,paper)
            if not pages:
                result['outcome'] = 'PDF-Identität oder Vollständigkeit nicht bestätigt'
                continue
            target = ARCHIVE/paper['primary_cluster']/filename(paper)
            if target.exists():
                raise FileExistsError(target)
            with target.open('xb') as stream:
                stream.write(data)
            result['outcome'] = 'PDF geprüft'
            record.update(status='Erfolg', route='Repositorium' if source==NBER_METADATA or source.startswith('Repositorium') else 'OA',
                          path=str(target.relative_to(ARCHIVE)), version=version, next_step='',
                          reason='', url=final,pages=pages,sha256=sha(data))
            break
        except Exception as error:
            result['outcome'] = str(error)[:220]
    state.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(paper['rank'],record['status'],record.get('url',''),flush=True)

def main(path, extra_sources=None):
    extra = defaultdict(list)
    if extra_sources:
        with Path(extra_sources).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                extra[int(row["rank"])].append((row["url"], row["version"], row["source"]))
    titles = defaultdict(list)
    with Path(path).open(encoding='utf-8-sig',errors='replace') as stream:
        for row in csv.DictReader(stream,delimiter='\t'):
            if row['paper'].startswith('w'):
                titles[key(row['title'])].append(row)
    jobs = []
    for p in PAPERS:
        state = EVIDENCE/f"{p['rank']:03}.json"
        r = json.loads(state.read_text())
        if r['status']=='Erfolg':
            continue
        urls = list(extra[p['rank']])
        if p['rank'] in PUBLIC_SOURCES:
            urls.append(PUBLIC_SOURCES[p['rank']])
        if p['doi'] in AUTHORS:
            url,version = AUTHORS[p['doi']]
            urls.append((url,version,'Öffentliche Autorenseite bzw. Universitätsseminar'))
        for row in titles[key(p['title'])]:
            if key(p['authors'][0].split()[-1]) not in key(row['author']):
                continue
            wp = row['paper']
            urls.append((f'https://www.nber.org/system/files/working_papers/{wp}/{wp}.pdf',
                         'NBER Working Paper '+wp,NBER_METADATA))
        if urls:
            jobs.append((p,state,r,urls))
    print('Gezielte Zusatzprüfung für',len(jobs),'Papers',flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(work,jobs))

if __name__=='__main__':
    import sys
    main(*sys.argv[1:])
