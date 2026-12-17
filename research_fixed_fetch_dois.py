import requests,json,time,sys
from pathlib import Path
root=Path(__file__).resolve().parents[0]
p=root/'research_fixed_crossref_doi.json'
a=json.load(open(p)) if p.exists() else {}
for doi in sys.argv[2:]:
 if doi in a:continue
 for t in range(3):
  try:
   r=requests.get('https://api.crossref.org/works/'+doi,timeout=35);r.raise_for_status();a[doi]={'query_group':sys.argv[1],'items':[r.json()['message']]};break
  except Exception as e:
   print(doi,str(e),flush=True);time.sleep(2*(t+1))
 json.dump(a,open(p,'w'),ensure_ascii=False,indent=2)
 print('saved',doi,flush=True);time.sleep(.5)
