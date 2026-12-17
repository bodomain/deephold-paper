import json,subprocess,time
from jf_workflow import BROWSER,browser_eval,ROOT
out=ROOT/'ActiveManagement_Literatur'/'00_JournalInventur';path=out/'zugangstests.json';rs=json.loads(path.read_text())
mapping={2112:'t3',9597:'t4',19097:'t5',93425:'t6',1301:'t7',17637:'t8',499383:'t9',12102:'t10',42124:'t11'}
for jid,tab in mapping.items():
 try:
  subprocess.run(BROWSER+['tab',tab],capture_output=True,text=True,timeout=15,check=True)
  r=browser_eval(r'''({url:location.href,title:document.title,readyState:document.readyState,text:(document.body?.innerText||'').slice(0,14000),links:[...document.querySelectorAll('a[href]')].filter(a=>/pdf|article|issue|volltext|full.?text|content/i.test(a.getAttribute('href'))).slice(0,15).map(a=>({text:a.textContent.trim().slice(0,100),href:a.href}))})''',timeout=20)
  old=next(x for x in rs if x['journal_id']==jid);old.pop('error',None);old.update(r);old['refreshed_at']=time.strftime('%Y-%m-%dT%H:%M:%S%z')
  print(json.dumps({'id':jid,'title':r['title'],'url':r['url'],'text_start':r['text'][:1000]},ensure_ascii=False),flush=True)
 except Exception as e:print(jid,str(e),flush=True)
 path.write_text(json.dumps(rs,ensure_ascii=False,indent=2))
