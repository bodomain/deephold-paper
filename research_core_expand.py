from pathlib import Path

import requests,json,pathlib,time
R=pathlib.Path(__file__).resolve().parents[0];P=R/'research_core_crossref_records.json';ms=json.load(open(P));seen={m['DOI'].lower() for m in ms}
refs=[]
for m in ms:
 for x in m.get('reference',[]):
  d=x.get('DOI','')
  if d.lower() in seen or not d:continue
  if any(z in d.lower() for z in ['ssrn','3905','3982','1142/978','1561','jep.']):continue
  seen.add(d.lower());refs.append(d)
print('fetching',len(refs),flush=True)
for i,d in enumerate(refs):
 try:
  r=requests.get('https://api.crossref.org/works/'+d,timeout=20)
  if r.status_code==200:
   m=r.json()['message'];ms.append(m);P.write_text(json.dumps(ms,ensure_ascii=False,indent=2));print(i,d,m.get('title'),flush=True)
  else:print(i,d,r.status_code,flush=True)
 except Exception as e:print(i,d,str(e),flush=True)
 time.sleep(.5)
