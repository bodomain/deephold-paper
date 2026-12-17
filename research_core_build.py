from pathlib import Path

import requests,json,time,re,concurrent.futures, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[0]
PILOT=json.load(open(ROOT/'jf_kandidaten.json'))
clmap={'Alpha/Excess Return':'01_Alpha_ExcessReturn','Skill/Timing':'02_Skill_Timing','Performance Evaluation':'04_PerformanceEvaluation_Attribution'}
def get(doi):
 for k in range(3):
  try:
   r=requests.get('https://api.crossref.org/works/'+doi,timeout=40);r.raise_for_status();return r.json()['message']
  except Exception: time.sleep(1)
 return None
out=[]
for p in PILOT:
 m=get(p['doi'])
 if not m:continue
 row={key:m.get(key) for key in []}
 row.update(title=m['title'][0],authors=[' '.join([a.get('given',''),a.get('family','')]).strip() for a in m.get('author',[])],journal=m.get('container-title',[None])[0],year=m.get('published-print',m.get('published',{})).get('date-parts',[[None]])[0][0],volume=m.get('volume'),issue=m.get('issue'),pages=m.get('page'),doi=m['DOI'],primary_cluster='10_Foundational' if p['year']<2000 else clmap[p['primary_cluster']],themes=p['themes'],asset_classes=['Aktien'],abstract=p['abstract'],source_url=m.get('resource',{}).get('primary',{}).get('URL') or m['URL'],legal_OA_pdf_url=None,verified_metadata=True,candidate_only=False,existing_pilot=True,verification_evidence={'method':'Crossref REST /works/{doi}; publisher-deposited metadata','url':'https://api.crossref.org/works/'+m['DOI'],'verified_fields':['doi','title','authors','journal','year','volume','issue','pages'],'checked_on':'2026-11-22'},abstract_type='Deutsche Paraphrase; aus geprüftem Pilotbestand übernommen')
 out.append(row)
 (ROOT/'research_core.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('saved',len(out),'verified pilot records')
