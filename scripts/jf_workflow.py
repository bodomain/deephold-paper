#!/usr/bin/env python3
"""JF pilot: use the user's authenticated browser without exporting credentials."""
import base64,json,subprocess,pathlib,time
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'ActiveManagement_Literatur'/'Test_JF'
BROWSER=['agent-browser','--session','fernuni-recover','--cdp','43237']
CLUSTERS={
'A':['alpha','excess return','abnormal return','risk-adjusted return','performance evaluation','performance attribution','performance persistence','benchmark','tracking error','information ratio','Sharpe ratio'],
'B':['manager skill','managerial ability','market timing','security selection','stock picking','investment skill','superior performance','active share'],
'C':['mutual fund','active management','active investing','fund performance','fund flows','flow-performance','redemption risk','investor behavior','institutional investors','fund governance','managerial incentives'],
'D':['hedge fund','bond fund','fixed income','equity fund','alternative investments','multi-asset','ESG','sustainable investing','quantitative active','smart beta'],
'E':['behavioral finance','overconfidence','sentiment','herding','reaching for yield','machine learning','artificial intelligence','big data','text analysis','portfolio optimization']}
def browser_eval(js, timeout=75):
    encoded=base64.b64encode(js.encode()).decode()
    r=subprocess.run(BROWSER+['eval','-b',encoded],capture_output=True,text=True,timeout=timeout)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-1500:])
    return json.loads(r.stdout)
def query_string(a,b):
    group=lambda c:'('+' OR '.join('"'+x+'"' for x in CLUSTERS[c])+')'
    return group(a)+' AND '+group(b)
def search_query(q, label, filename):
    js=(ROOT/'scripts'/'search_page.js').read_text().replace('QUERY',json.dumps(q))
    r=browser_eval(js)
    r.update(clusters=label,query=q,retrieved_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
    (OUT/filename).write_text(json.dumps(r,ensure_ascii=False,indent=2))
    return {k:r.get(k) for k in ['clusters','status','title','total']}|{'article_count':len(r['articles']),'articles':r['articles']}
def search(a,b):
    return search_query(query_string(a,b), a+' AND '+b, f'suche_{a}_{b}.json')
if __name__=='__main__':
    import sys
    if sys.argv[1]=='search': print(json.dumps(search(*sys.argv[2:4]),ensure_ascii=False,indent=2))
