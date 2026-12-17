import sys,json
import archive_search as a
a.BROWSER[2]='forms_'+sys.argv[1]
origin=a.switch(sys.argv[2])
js=r'''({origin:location.origin,url:location.href,forms:[...document.querySelectorAll('form')].filter(f=>/search|Search/.test(f.action)).map(f=>({action:f.action,method:f.method,fields:[...f.querySelectorAll('input,select')].map(i=>({name:i.name,type:i.type,value:i.type==='hidden'&&['SeriesKey','pub','cid','origin','zone'].includes(i.name)?i.value:undefined,options:i.tagName==='SELECT'?[...i.options].slice(0,12).map(o=>({text:o.text,value:o.value})):undefined}))})),search_links:[...document.querySelectorAll('a[href]')].filter(a=>/search|Search/.test(a.href)).slice(0,10).map(a=>({text:a.textContent.trim(),url:a.href}))})'''
r=a.browser_eval(js);(a.OUT/('forms_'+sys.argv[1]+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False,indent=2))
