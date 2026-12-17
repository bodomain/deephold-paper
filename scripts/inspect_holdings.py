import json,sys,re
from journal_inventory import detail,catalogue,OUT
MAIN=[4254,3652,2112,40384,19097,10206,9597,60105,2910,93425,149907,42124,3324,4221,15866,5632,1301,15113,15113,231720,3511,24762,6844,167377,10442,10444,9744]
EXTRA=[7578,7580,7579,110411,19040,7576,31570,126438,63278,11870,35444,499383,12102,29218,20411,12067,18428,473577,41177,55760,499375,82153,499380,12068]
ids=[int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else list(dict.fromkeys(MAIN+EXTRA))
path=OUT/'lizenzdetails.json'
records=json.loads(path.read_text()) if path.exists() else []
for jid in ids:
 if any(r.get('journal_id')==jid and 'text' in r for r in records):continue
 try:
  r=detail(f'https://ezb-ur-de.ub-proxy.fernuni-hagen.de/ezeit/detail.phtml?bibid=FUH&colors=7&lang=de&jour_id={jid}')
  r['journal_id']=jid
 except Exception as e:r={'journal_id':jid,'error':str(e)}
 records=[x for x in records if x['journal_id']!=jid]+[r]
 path.write_text(json.dumps(records,ensure_ascii=False,indent=2))
 t=r.get('text','');a=t.find('Online-Verfügbarkeit:');b=t.find('Veröffentlichen in dieser Zeitschrift',a)
 print(json.dumps({'id':jid,'title':r.get('title'),'holdings':[l['text'] for l in r.get('links',[]) if l['text'].startswith('Zu den Volltexten')],'notice':t[a:b if b>=0 else a+1200],'error':r.get('error')},ensure_ascii=False),flush=True)
