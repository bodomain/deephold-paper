from pathlib import Path

import requests,json,concurrent.futures,pathlib,time
R=pathlib.Path(__file__).resolve().parents[0]
Q=json.load(open(R/'research_core_queries.json'))
def f(q):
 try:
  x=requests.get('https://api.crossref.org/works',params={'query.title':q[0],'rows':3,'select':'DOI,title,author,container-title,published,published-print,published-online,volume,issue,page,resource,URL,abstract,link,license'},timeout=50)
  x.raise_for_status();return {'query':q[0],'cluster':q[1],'results':x.json()['message']['items']}
 except Exception as e:return {'query':q[0],'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 a=list(ex.map(f,Q))
(R/'research_core_crossref_search.json').write_text(json.dumps(a,indent=2,ensure_ascii=False))
for i,x in enumerate(a):
 print(i,x['query'])
 for z in x.get('results',[]):print(' ',z['DOI'],'|',z.get('title'),'|',z.get('container-title'),'|',z.get('published'))
