from pathlib import Path

import requests,json,time,os,sys
BASE=str(Path(__file__).resolve().parents[1] / "crossref_esg_behavior_ml_cache")
for doi in sys.argv[1:]:
 p=BASE+'/direct_'+doi.replace('/','_')+'.json'
 if os.path.exists(p):continue
 try:
  r=requests.get('https://api.crossref.org/works/'+doi,headers={'User-Agent':'FundManagementBibliography/1.0'},timeout=40)
  print(r.status_code,doi,flush=True)
  if r.status_code==200:
   json.dump(r.json(),open(p,'w'),ensure_ascii=False)
   i=r.json()['message'];print(i.get('title'),i.get('container-title'),i.get('published'),i.get('volume'),i.get('issue'),i.get('page'),flush=True)
  else:print(r.text[:120],flush=True)
 except Exception as e:print(type(e).__name__,str(e),flush=True)
 time.sleep(2)
