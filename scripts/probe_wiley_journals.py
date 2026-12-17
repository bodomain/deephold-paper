import json,time
from jf_workflow import browser_eval,ROOT
import jf_workflow as wf
wf.BROWSER[2]="inventur"
assert "onlinelibrary-wiley-com" in browser_eval("location.hostname"), "Wrong browser origin"
out=ROOT/'ActiveManagement_Literatur'/'00_JournalInventur';rs=[]
for jid,series in [(4221,'1468036x'),(15866,'14756803'),(24762,'15406288')]:
 js=r'''(async()=>{const r=await fetch('/journal/'+SERIES,{credentials:'same-origin',signal:AbortSignal.timeout(15000)});const d=new DOMParser().parseFromString(await r.text(),'text/html');const a=[...d.querySelectorAll('a[href]')].find(a=>/^\/doi\/10\.1111\//.test(a.getAttribute('href'))&&a.textContent.trim().length>10);if(!a)return{journal_id:JID,title:d.title,error:'Kein Stichprobenartikel auf Journal-Startseite gefunden'};const u=new URL(a.getAttribute('href'),r.url);const doi=u.pathname.slice(5);const ar=await fetch(u,{credentials:'same-origin',signal:AbortSignal.timeout(15000)});const ad=new DOMParser().parseFromString(await ar.text(),'text/html');const pdf=await fetch('/doi/pdfdirect/'+doi,{credentials:'same-origin',headers:{Range:'bytes=0-1023'},signal:AbortSignal.timeout(20000)});const b=new Uint8Array(await pdf.arrayBuffer());return{journal_id:JID,journal_page:r.url,title:d.title,sample_url:u.href,sample_title:ad.querySelector('meta[name="citation_title"]')?.content,sample_journal:ad.querySelector('meta[name="citation_journal_title"]')?.content,pdf_url:pdf.url,pdf_http:pdf.status,pdf_ok:String.fromCharCode(...b.slice(0,5))==='%PDF-',institution_context:d.body.textContent.match(/.{0,30}Universitaetsbibliothek Hagen.{0,50}/)?.[0]};})()'''.replace('SERIES',json.dumps(series)).replace('JID',str(jid))
 try:r=browser_eval(js,timeout=55)
 except Exception as e:r={'journal_id':jid,'error':str(e)}
 r['checked_at']=time.strftime('%Y-%m-%dT%H:%M:%S%z');rs.append(r);(out/'probe_wiley.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False),flush=True)
