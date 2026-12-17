import json,re,csv
from pathlib import Path
root=Path(__file__).resolve().parents[0]
a=json.load(open(root/'research_fixed_crossref_raw.json'))
a.update(json.load(open(root/'research_fixed_crossref_doi.json')))
s=json.load(open(root/'research_fixed_summaries.json'))
inv={i['Journal']:i for i in csv.DictReader(open(root/'ActiveManagement_Literatur/00_JournalInventur/JournalInventur.csv',encoding='utf-8-sig'))}
items={x['DOI'].lower():(v['query_group'],x) for v in a.values() for x in v.get('items',[])}
res=[]
for doi,abstract in s.items():
 if doi not in items: print('MISSING',doi);continue
 group,x=items[doi];journal=x.get('container-title',[''])[0]
 journal=journal.removeprefix('The ')
 year=(x.get('published-print') or x.get('published') or x.get('issued'))['date-parts'][0][0]
 dates=x.get('published-print',{}).get('date-parts')
 info=inv.get(journal,{})
 primary={'bond':'05_FixedIncome_Liquiditaet','hedge':'06_HedgeFunds_Alternatives','flows':'03_FundFlows_Anlegerverhalten'}[group]
 res.append({'doi':doi,'title':x['title'][0].replace('☆','').strip(),'authors':[' '.join(filter(None,[z.get('given'),z.get('family')])) for z in x.get('author',[])],'year':year,'journal':journal,'volume':x.get('volume',''),'issue':x.get('issue',''),'pages':x.get('page',x.get('article-number','')),'primary_cluster':primary,'themes':{'bond':['Liquiditätsmanagement','Rücknahmerisiko','Rentenfonds'],'hedge':['Hedgefonds','Risikobereinigte Performance','Managerentscheidungen'],'flows':['Institutionelle Anleger','Fondsflüsse','Managerauswahl']}[group],'asset_classes':{'bond':['Unternehmensanleihen','Fixed Income'],'hedge':['Hedgefonds','Alternative Anlagen'],'flows':['Aktienfonds','Institutionelle Mandate']}[group],'abstract_de':abstract,'source_url':x.get('resource',{}).get('primary',{}).get('URL',f'https://doi.org/{doi}'),'metadata_source':f'https://api.crossref.org/works/{doi}','legal_OA_pdf_url':None,'candidate_only':False,'fernuni_inventory_status':info.get('Zugriffsstatus','Kein Inventur-Match'),'fernuni_inventory_note':info.get('Technischer_Pruefstatus_Hinweise',''),'abstract_source_url':x.get('resource',{}).get('primary',{}).get('URL',f'https://doi.org/{doi}')})
json.dump(res,open(root/'research_fixed_alternatives.json','w'),ensure_ascii=False,indent=2)
print('Saved',len(res))
