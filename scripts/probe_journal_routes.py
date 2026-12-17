"""Open catalogue-issued journal access routes; no topical article searches."""
import json,subprocess,time,sys
from jf_workflow import BROWSER,browser_eval,ROOT
OUT=ROOT/'ActiveManagement_Literatur'/'00_JournalInventur'
holdings={r['journal_id']:r for r in json.loads((OUT/'lizenzdetails.json').read_text())}
path=OUT/'zugangstests.json';records=json.loads(path.read_text()) if path.exists() else []
ids=[int(x) for x in sys.argv[1:]]
for jid in ids:
 r=holdings[jid];routes=[a for a in r['links'] if a['text'].startswith('Zu den Volltexten') or a['text']=='Zur Homepage der Zeitschrift']
 if not routes: continue
 url=routes[0]['href'];start=time.time()
 try:
  subprocess.run(BROWSER+['tab','new',url],capture_output=True,text=True,timeout=15,check=True)
  time.sleep(1)
  page=browser_eval(r'''({url:location.href,title:document.title,text:document.body.innerText.slice(0,12000),links:[...document.querySelectorAll('a[href]')].filter(a=>/pdf|article|issue|volltext|full.?text|content/i.test(a.getAttribute('href'))).slice(0,15).map(a=>({text:a.textContent.trim().slice(0,100),href:a.href}))})''',timeout=20)
  if page['title'] in ['','Redirecting'] or 'ub-proxy.fernuni-hagen.de/ezeit/warpto' in page['url']:
   time.sleep(2);page=browser_eval(r'''({url:location.href,title:document.title,text:document.body.innerText.slice(0,12000),links:[...document.querySelectorAll('a[href]')].filter(a=>/pdf|article|issue|volltext|full.?text|content/i.test(a.getAttribute('href'))).slice(0,15).map(a=>({text:a.textContent.trim().slice(0,100),href:a.href}))})''',timeout=20)
  rec={'journal_id':jid,'journal':r['title'].split(' | ')[0],'catalogue_route':url,'checked_at':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'seconds':round(time.time()-start,1),**page}
 except Exception as e:rec={'journal_id':jid,'catalogue_route':url,'error':str(e)}
 records=[x for x in records if x['journal_id']!=jid]+[rec];path.write_text(json.dumps(records,ensure_ascii=False,indent=2))
 print(json.dumps({k:rec.get(k) for k in ['journal_id','journal','url','title','error']}|{'text_start':rec.get('text','')[:500]},ensure_ascii=False),flush=True)
