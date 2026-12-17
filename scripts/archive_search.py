#!/usr/bin/env python3
"""Observed publisher journal searches using the existing authenticated browser."""
import base64,hashlib,json,pathlib,re,subprocess,time
from jf_workflow import ROOT,CLUSTERS,query_string
OUT=ROOT/'ActiveManagement_Literatur'/'Recherche';OUT.mkdir(exist_ok=True)
BROWSER=['agent-browser','--session','inventur','--cdp','43237']
PAIRS=[('A','C'),('B','C'),('A','D'),('C','E'),('B','D')]
def browser_eval(js,timeout=55):
 r=subprocess.run(BROWSER+['eval','-b',base64.b64encode(js.encode()).decode()],capture_output=True,text=True,timeout=timeout)
 if r.returncode:raise RuntimeError((r.stderr or r.stdout)[-1000:])
 return json.loads(r.stdout)
def switch(origin_piece):
 r=subprocess.run(BROWSER+['tab','--json'],capture_output=True,text=True,timeout=15,check=True)
 tabs=json.loads(r.stdout)['data']['tabs'];t=next(t for t in tabs if origin_piece in t['url'])
 subprocess.run(BROWSER+['tab',t['tabId']],capture_output=True,text=True,timeout=15,check=True)
 actual=browser_eval('location.origin')
 if origin_piece not in actual:raise RuntimeError('Unexpected browser origin: '+actual)
 return actual
def save_record(rec):
 rec['checked_at']=time.strftime('%Y-%m-%dT%H:%M:%S%z')
 key=hashlib.sha256((rec['journal']+'|'+rec['query']).encode()).hexdigest()[:16]
 rec['search_id']=key
 (OUT/(key+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2))
 print(json.dumps({k:rec.get(k) for k in ['journal','clusters','total','returned','error']},ensure_ascii=False),flush=True)
 return rec
def already(journal,q):
 key=hashlib.sha256((journal+'|'+q).encode()).hexdigest()[:16];p=OUT/(key+'.json')
 if p.exists():return json.loads(p.read_text())
def wiley(journal,series):
 switch('onlinelibrary-wiley-com')
 for a,b in PAIRS:
  q=query_string(a,b)
  if already(journal,q):continue
  js=r'''(async()=>{const u=new URL('/action/doSearch',location.origin);u.searchParams.set('SeriesKey',SERIES);u.searchParams.set('AllField',QUERY);u.searchParams.set('pageSize','20');const r=await fetch(u,{credentials:'same-origin',signal:AbortSignal.timeout(25000)});const d=new DOMParser().parseFromString(await r.text(),'text/html');d.querySelectorAll('script,style,select').forEach(n=>n.remove());const text=d.body.textContent.replace(/\s+/g,' ').trim();return {url:u.href,http:r.status,title:d.title,total:(text.match(/([\d,]+)\s*results for/i)||[])[1]||null,articles:[...d.querySelectorAll('a.publication_title')].map(a=>({title:a.textContent.replace(/\s+/g,' ').trim(),doi:decodeURIComponent(a.getAttribute('href').split('/doi/')[1]),url:new URL(a.getAttribute('href'),r.url).href,context:a.closest('li')?.textContent.replace(/\s+/g,' ').trim().slice(0,1500)}))};})()'''.replace('SERIES',json.dumps(series)).replace('QUERY',json.dumps(q))
  rec={'journal':journal,'provider':'Wiley','clusters':a+' AND '+b,'query':q,'window':'All years searched; selection focus 2000-2026','page_limit':20}
  try:
   rec.update(browser_eval(js));rec['returned']=len(rec['articles'])
   if rec['http']!=200 or rec['total'] is None:rec['error']='Search response did not confirm results; manual follow-up'
  except Exception as e:rec['error']=str(e);rec['returned']=0
  save_record(rec)
if __name__=='__main__':
 import sys
 if sys.argv[1]=='wiley':
  for journal,series in [('Journal of Finance','15406261'),('European Financial Management','1468036x'),('Journal of Financial Research','14756803'),('Financial Review','15406288')]:wiley(journal,series)
