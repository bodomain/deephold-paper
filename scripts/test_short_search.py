import json,sys
from urllib.parse import urlencode
import archive_search as a
p=sys.argv[1];a.BROWSER[2]='forms_'+p;a.switch('academic-oup-com' if p=='oup' else 'www-sciencedirect-com')
q='alpha AND "mutual fund"'
u=('/rfs/search-results?'+urlencode({'q':q})) if p=='oup' else ('/search?'+urlencode({'qs':q,'pub':'Journal of Financial Economics','cid':'271671'}))
js=r'''(async()=>{const r=await fetch(TARGET,{credentials:'same-origin',signal:AbortSignal.timeout(25000)});const raw=await r.text();const d=new DOMParser().parseFromString(raw,'text/html');const jsonscripts=[...d.querySelectorAll('script[type="application/json"]')].map(s=>{try{return{id:s.id,keys:Object.keys(JSON.parse(s.textContent))}}catch(e){return{id:s.id}}});const vars=[...raw.matchAll(/(?:window\.)?([A-Z_]{5,})\s*=\s*\{/g)].map(m=>m[1]);d.querySelectorAll('script,style,select,nav,header,footer').forEach(n=>n.remove());const text=d.body.textContent.replace(/\s+/g,' ').trim();return{url:r.url,http:r.status,title:d.title,tail:text.slice(-9500),jsonscripts,vars,articles:[...d.querySelectorAll('a[href]')].map(x=>({title:x.textContent.trim(),url:new URL(x.getAttribute('href'),r.url).href})).filter(x=>/\/article\/|\/pii\//.test(x.url)).slice(0,25)};})()'''.replace('TARGET',json.dumps(u))
r=a.browser_eval(js);(a.OUT/('short_'+p+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False,indent=2))
