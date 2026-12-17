import json,sys
from urllib.parse import urlencode
import archive_search as a
provider=sys.argv[1];a.BROWSER[2]='forms_'+provider
if provider=='springer':
 a.switch('link-springer-com');journals=[('Journal of Asset Management','41260'),('Financial Markets and Portfolio Management','11408'),('Journal of Business Economics / Zeitschrift für Betriebswirtschaft','11573'),('Schmalenbach Business Review','41464'),('Schmalenbach Journal of Business Research','41471')]
else:
 a.switch('www-tandfonline-com');journals=[('Financial Analysts Journal','ufaj20'),('Quantitative Finance','rquf20'),('Journal of Sustainable Finance & Investment','tsfi20')]
for journal,code in journals:
 for c1,c2 in a.PAIRS:
  q=a.query_string(c1,c2)
  if a.already(journal,q):continue
  if provider=='springer':target='/search?'+urlencode({'query':q,'facet-journal-id':code,'search-within':'Journal','sortBy':'relevance'})
  else:target='/action/doSearch?'+urlencode({'AllField':q,'SeriesKey':code,'pageSize':20})
  js=r'''(async()=>{const r=await fetch(TARGET,{credentials:'same-origin',signal:AbortSignal.timeout(25000)});const d=new DOMParser().parseFromString(await r.text(),'text/html');d.querySelectorAll('script,style,select,noscript').forEach(n=>n.remove());const t=d.body?.textContent.replace(/\s+/g,' ').trim()||'';const articles=[];const seen=new Set();for(const x of d.querySelectorAll('a[href]')){const h=new URL(x.getAttribute('href'),r.url).href;const title=x.textContent.replace(/\s+/g,' ').trim();const m=h.match(/\/(?:article|doi\/(?:full\/|abs\/)?)\/(10\.[^?#]+)$/)||h.match(/\/article\/(10\.[^?#]+)$/)||h.match(/\/doi\/(?:abs\/|full\/)?(10\.[^?#]+)$/);if(!m||title.length<10||/^(Full Text|Abstract|PDF|Download|Permissions)/i.test(title)||seen.has(m[1].toLowerCase()))continue;seen.add(m[1].toLowerCase());articles.push({title,doi:decodeURIComponent(m[1]),url:h,context:x.closest('li,article')?.textContent.replace(/\s+/g,' ').trim().slice(0,1500)})}return{url:r.url,http:r.status,title:d.title,total:(t.match(/Showing\s+[\d,]+\s*[-–]\s*[\d,]+\s+of\s+([\d,]+)\s+results/i)||[])[1]||((/0 results|No results/i.test(t))?'0':null),articles,text_excerpt:t.slice(0,1500)};})()'''.replace('TARGET',json.dumps(target))
  rec={'journal':journal,'provider':provider,'clusters':c1+' AND '+c2,'query':q,'window':'All years searched; selection focus 2000-2026','page_limit':20}
  try:
   rec.update(a.browser_eval(js));rec['returned']=len(rec['articles'])
   if rec['http']!=200 or rec['total'] is None:rec['error']='Search result count not confirmed; manual follow-up'
  except Exception as e:rec.update(error=str(e),returned=0)
  a.save_record(rec)
