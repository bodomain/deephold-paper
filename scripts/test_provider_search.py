import sys,json
from urllib.parse import urlencode
import archive_search as a
provider=sys.argv[1];a.BROWSER[2]='forms_'+provider
config={'oup':('academic-oup-com','/rfs/search-results',{'q':a.query_string('A','C')}),'springer':('link-springer-com','/search',{'query':a.query_string('A','C'),'facet-journal-id':'41260','search-within':'Journal','sortBy':'relevance'}),'taylor':('www-tandfonline-com','/action/doSearch',{'AllField':a.query_string('A','C'),'SeriesKey':'ufaj20','pageSize':'20'}),'elsevier':('www-sciencedirect-com','/search',{'qs':a.query_string('A','C'),'pub':'Journal of Financial Economics','cid':'271671'})}
origin,path,params=config[provider];a.switch(origin);url=path+'?'+urlencode(params)
js=r'''(async()=>{const r=await fetch(TARGET,{credentials:'same-origin',signal:AbortSignal.timeout(30000)});const d=new DOMParser().parseFromString(await r.text(),'text/html');d.querySelectorAll('script,style,select,noscript').forEach(n=>n.remove());return{url:r.url,status:r.status,title:d.title,text:d.body?.textContent.replace(/\s+/g,' ').trim().slice(0,35000),links:[...d.querySelectorAll('a[href]')].map(a=>({title:a.textContent.replace(/\s+/g,' ').trim(),url:new URL(a.getAttribute('href'),r.url).href})).filter(a=>/\/article\/|\/doi\/|\/content\/|\/article\//.test(a.url)).slice(0,70),inputs:[...d.querySelectorAll('input')].filter(i=>!i.type.match(/password|hidden/)).map(i=>({name:i.name,type:i.type}))};})()'''.replace('TARGET',json.dumps(url))
try:r=a.browser_eval(js,timeout=50)
except Exception as e:r={'error':str(e)}
(a.OUT/('sample_'+provider+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False,indent=2))
