from pathlib import Path

import json,html,os,re
BASE=str(Path(__file__).resolve().parents[1])
OUT=BASE+'/research_esg_behavior_ml.json'
manual={
'10.1093/rfs/hhv044':('ESG',['Active Ownership','Engagement','Alpha'],['Aktien'],'Die Studie untersucht ESG-Engagements eines institutionellen Investors und deren Zusammenhang mit abnormalen Aktienrenditen. Erfolgreiche Engagements gehen mit positiven Renditen und Verbesserungen bei den Zielunternehmen einher.'),
'10.1111/jofi.12841':('ESG',['Nachhaltigkeitsratings','Fondsflüsse','Anlegerpräferenzen'],['Aktienfonds'],'Eine Änderung der Sichtbarkeit von Nachhaltigkeitsratings dient als natürliches Experiment für die Mittelzuflüsse zu US-Investmentfonds. Die Ergebnisse verbinden Nachhaltigkeitspräferenzen mit Fondsflüssen und Erwartungen über die spätere Performance.'),
'10.1016/j.jfineco.2021.09.009':('ESG',['ESG-Ratingunsicherheit','Portfoliokonstruktion'],['Aktien'],'Die Arbeit modelliert nachhaltige Portfolioentscheidungen bei unsicheren ESG-Ratings. Sie untersucht, wie sich unterschiedliche Einschätzungen der Nachhaltigkeit auf optimale Portfolios und die Bewertung von ESG-Anlagen auswirken.'),
'10.1007/s10551-006-9099-0':('ESG',['SRI-Fonds','Performanceevaluation','Kanada'],['Aktienfonds'],'Die Untersuchung vergleicht kanadische ethische Investmentfonds mit konventionellen Fonds und berücksichtigt Unterschiede im Anlagestil und zeitvariable Risiken. Sie liefert Evidenz zum risikobereinigten Performancevergleich nachhaltiger und konventioneller Fonds.'),
'10.1016/j.jbankfin.2008.06.002':('ESG',['SRI','Risiko','Performanceevaluation'],['Aktien'],'Die Studie untersucht Rendite und Risiko sozial verantwortlicher Aktienanlagen. Der Vergleich unterschiedlicher Auswahlkriterien ist für die Gestaltung nachhaltiger aktiver Portfolios relevant.'),
'10.1016/j.jfineco.2020.11.001':('ESG',['ESG-effiziente Grenze','Portfoliokonstruktion','Renditeprognose'],['Aktien'],'Die Studie entwickelt eine ESG-effiziente Portfoliogrenze zur gemeinsamen Betrachtung von Nachhaltigkeit und risikobereinigter Rendite. Sie untersucht, wann ESG-Informationen neben nichtfinanziellen Präferenzen auch die finanzielle Portfolioeffizienz verbessern können.'),
'10.1111/jofi.12547':('ESG',['SRI-Fonds','Anlegerpräferenzen','Gebühren'],['Aktienfonds'],'Administrative Fondsdaten werden mit Befragungen und Experimenten verknüpft, um die Motive nachhaltiger Fondsanleger zu bestimmen. Soziale Präferenzen und soziale Signale erklären die Auswahl nachhaltiger Fonds auch bei erwarteten Renditenachteilen.'),
'10.1093/rof/rfac064':('ESG',['PRI','Institutionelle Anleger','ESG-Portfolios'],['Aktien'],'Die Studie prüft, ob institutionelle PRI-Unterzeichner bessere ESG-Portfolios halten und Unternehmen nach dem Einstieg nachhaltiger werden. Die Ergebnisse unterscheiden sich nach Sitzland und den geschäftlichen Anreizen der Vermögensverwalter.'),
'10.1016/j.jbankfin.2004.06.035':('ESG',['Ethische Fonds','Performanceevaluation','Anlagestil'],['Aktienfonds'],'Eine internationale Stichprobe ethischer Fonds aus Deutschland, Großbritannien und den USA wird mit Mehrfaktormodellen untersucht. Nach Kontrolle des Anlagestils zeigen sich keine eindeutigen risikobereinigten Performanceunterschiede gegenüber konventionellen Fonds.'),
'10.1016/j.jfineco.2011.05.002':('BEH',['Anlegerbiases','Fondsauswahl','Performance Chasing'],['Aktienfonds','Investmentfonds'],'Die Studie verknüpft Verhaltensverzerrungen individueller Anleger mit deren konkreten Fondsentscheidungen. Verzerrungen hängen mit ungünstiger Fondsauswahl, höheren Kosten und schlechterem Handelstiming zusammen.'),
}
if os.path.exists(BASE+'/research_esg_behavior_ml_annotations.json'):
 manual.update(json.load(open(BASE+'/research_esg_behavior_ml_annotations.json')))
def row(x,v):
 c,t,a,s=v
 date=x.get('published-print',x.get('published-online',x.get('published',{}))).get('date-parts',[[None]])[0]
 return {'doi':x['DOI'],'title':html.unescape(x.get('title',[''])[0]),'authors':[' '.join([i.get('given',''),i.get('family','')]).strip() for i in x.get('author',[])], 'year':date[0],'journal':html.unescape(x.get('container-title',[''])[0]),'volume':x.get('volume',''),'issue':x.get('issue',''),'pages':x.get('page',x.get('article-number','')),'primary_cluster':{'ESG':'08_ESG_ActiveOwnership','BEH':'07_Behavioral_Biases','ML':'09_ML_AI_Fondsmanagement'}[c],'themes':t,'asset_classes':a,'abstract_de':s,'source_url':'https://api.crossref.org/works/'+x['DOI'],'publisher_url':x.get('resource',{}).get('primary',{}).get('URL','https://doi.org/'+x['DOI']),'legal_OA_pdf_url':None,'candidate_only':False,'verification':'Crossref-Verlagsmetadaten; Inhaltszusammenfassung aus Abstract oder vorsichtiger thematischer Einordnung; Volltextzugriff separat zu prüfen.'}
def build():
 items={}
 for fn in os.listdir(BASE+'/crossref_esg_behavior_ml_cache'):
  try:
   xx=json.load(open(BASE+'/crossref_esg_behavior_ml_cache/'+fn));xx=xx.get('message',xx) if isinstance(xx,dict) else xx
   if isinstance(xx,dict):xx=[xx]
   for i in xx:
    if i.get('DOI'):items[i['DOI'].lower()]=i
  except Exception:pass
 result=[]
 for doi,v in manual.items():
  if doi.lower() in items:result.append(row(items[doi.lower()],v))
 json.dump(result,open(OUT,'w'),ensure_ascii=False,indent=2)
 print('Saved',len(result),OUT)
if __name__=='__main__':build()
