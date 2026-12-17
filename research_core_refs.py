from pathlib import Path

import requests,json,pathlib,concurrent.futures
R=pathlib.Path(__file__).resolve().parents[0]
dois=[x['doi'] for x in json.load(open(R/'research_core.json'))]+['10.1093/rfs/hhp057','10.2469/faj.v69.n4.7','10.1016/j.jfineco.2015.05.002','10.1111/jofi.12509']
def f(d):
 r=requests.get('https://api.crossref.org/works/'+d,timeout=40)
 return r.json()['message'] if r.status_code==200 else None
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:ms=list(ex.map(f,dois))
(R/'research_core_crossref_records.json').write_text(json.dumps([m for m in ms if m],ensure_ascii=False,indent=2))
for m in ms:
 if not m:continue
 print('\nSOURCE',m['DOI'])
 for ref in m.get('reference',[]):
  title=ref.get('article-title','')
  if 'fund' in title.lower() or 'active' in title.lower() or 'manager' in title.lower():print(ref.get('DOI'),title,ref.get('author'),ref.get('journal-title'))
