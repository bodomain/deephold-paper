from pathlib import Path

import json,pathlib,re,html
R=pathlib.Path(__file__).resolve().parents[0];out=json.load(open(R/'research_core.json'));ds=json.load(open(R/'research_core_descriptions.json'));ms=json.load(open(R/'research_core_crossref_records.json'));seen={x['doi'].lower() for x in out}
for m in ms:
 d=m['DOI'].lower()
 if d not in ds or d in seen:continue
 spec=ds[d];hasabstract=bool(m.get('abstract'));extraurl=spec[2] if len(spec)>2 else None
 y=m.get('published-print',m.get('published',{})).get('date-parts',[[None]])[0][0]
 row=dict(doi=d,title=html.unescape(re.sub('<[^>]+>','',m['title'][0])).replace('\n',' '),authors=[' '.join([a.get('given',''),a.get('family','')]).strip() for a in m.get('author',[])],journal=m.get('container-title',[None])[0],year=y,volume=m.get('volume'),issue=m.get('issue'),pages=m.get('page'),primary_cluster=spec[0],themes=['Aktives Fondsmanagement','Managerfähigkeit' if spec[0]=='02_Skill_Timing' else 'Performancemessung' if spec[0] in ['10_Foundational','04_PerformanceEvaluation_Attribution'] else 'Alpha und Persistenz'],asset_classes=['Aktien'],abstract=spec[1],source_url=extraurl or m.get('resource',{}).get('primary',{}).get('URL') or m['URL'],legal_OA_pdf_url=None,verified_metadata=True,candidate_only=not (hasabstract or extraurl),existing_pilot=False,verification_evidence={'method':'Crossref REST /works/{doi}; publisher-deposited metadata','url':'https://api.crossref.org/works/'+d,'verified_fields':['doi','title','authors','journal','year','volume','issue','pages'],'checked_on':'2026-11-22','abstract_source':('Crossref publisher-deposited abstract' if hasabstract else extraurl or 'Scope paraphrase; abstract not verified')},abstract_type='Eigene deutsche Paraphrase')
 row['title']=re.sub(r'\s+',' ',row['title']).strip();out.append(row);seen.add(d)
(R/'research_core.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('saved',len(out),'records;',sum(x['candidate_only'] for x in out),'with abstract validation outstanding')
