#!/usr/bin/env python3
"""Inspect journal-level catalogue holdings, without any subject/paper search."""
import json,pathlib,time,sys
from jf_workflow import browser_eval,ROOT
OUT=ROOT/'ActiveManagement_Literatur'/'00_JournalInventur'
JOURNALS=['Journal of Finance','Review of Financial Studies','Journal of Financial Economics','Review of Finance','Financial Analysts Journal','Journal of Portfolio Management','Journal of Asset Management','Financial Markets and Portfolio Management','Journal of Banking & Finance','Journal of Financial and Quantitative Analysis','Review of Asset Pricing Studies','Journal of Investment Management','Journal of Empirical Finance','European Financial Management','Journal of Financial Research','Management Science','Review of Economics and Statistics','Journal of Business Economics','Zeitschrift für Betriebswirtschaft','Schmalenbach Business Review','Journal of Financial Markets','Financial Review','International Review of Financial Analysis','Journal of Sustainable Finance & Investment','Journal of Alternative Investments','Journal of Fixed Income','Quantitative Finance']

def catalogue(name):
 js=r'''(async()=>{const u=new URL('/ezeit/searchres.phtml',location.origin);u.searchParams.set('bibid','FUH');u.searchParams.set('colors','7');u.searchParams.set('lang','de');u.searchParams.set('jq_type1','QS');u.searchParams.set('jq_term1',NAME);const r=await fetch(u,{credentials:'same-origin',signal:AbortSignal.timeout(20000)});const b=await r.arrayBuffer();let h=new TextDecoder().decode(b);if(h.includes('\uFFFD'))h=new TextDecoder('windows-1252').decode(b);const d=new DOMParser().parseFromString(h,'text/html');d.querySelectorAll('script,style,noscript').forEach(n=>n.remove());return {journal:NAME,url:u.href,status:r.status,title:d.title,text:d.body.textContent.replace(/\s+/g,' ').trim(),entries:[...d.querySelectorAll('a[href*="detail.phtml"]')].map(a=>({title:a.textContent.trim(),url:new URL(a.getAttribute('href'),r.url).href,row:a.closest('tr')?.textContent.replace(/\s+/g,' ').trim(),images:[...a.closest('tr')?.querySelectorAll('img')||[]].map(i=>({alt:i.alt,src:i.getAttribute('src'),title:i.title}))}))};})()'''.replace('NAME',json.dumps(name))
 return browser_eval(js,timeout=35)
def detail(url):
 js=r'''(async()=>{const r=await fetch(TARGET,{credentials:'same-origin',signal:AbortSignal.timeout(20000)});const b=await r.arrayBuffer();let h=new TextDecoder().decode(b);if(h.includes('\uFFFD'))h=new TextDecoder('windows-1252').decode(b);const d=new DOMParser().parseFromString(h,'text/html');d.querySelectorAll('script,style,noscript').forEach(n=>n.remove());return {url:r.url,status:r.status,title:d.title,text:d.body.textContent.replace(/\s+/g,' ').trim(),links:[...d.querySelectorAll('a[href]')].map(a=>({text:a.textContent.replace(/\s+/g,' ').trim(),href:new URL(a.getAttribute('href'),r.url).href})).filter(a=>/warpto|readme|login\?url|jstor|ebsco|proquest/i.test(a.href)),images:[...d.querySelectorAll('img')].map(i=>({alt:i.alt,src:i.getAttribute('src'),title:i.title}))};})()'''.replace('TARGET',json.dumps(url))
 return browser_eval(js,timeout=35)
if __name__=='__main__':
 records=json.loads((OUT/'katalogsuche.json').read_text()) if (OUT/'katalogsuche.json').exists() else []
 indices=[int(i) for i in sys.argv[1:]] if len(sys.argv)>1 else range(len(JOURNALS))
 for i in indices:
  name=JOURNALS[i]
  if any(r.get('journal')==name and r.get('entries') for r in records):continue
  try:r=catalogue(name)
  except Exception as e:r={'journal':name,'error':str(e)}
  records=[x for x in records if x['journal']!=name]+[r]
  (OUT/'katalogsuche.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
  print(json.dumps({'index':i,'journal':name,'error':r.get('error'),'entries':r.get('entries',[])[:4]},ensure_ascii=False),flush=True)
