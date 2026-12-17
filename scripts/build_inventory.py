import collections,csv,json,pathlib,re,time
from jf_workflow import ROOT
OUT=ROOT/'ActiveManagement_Literatur'/'00_JournalInventur'
source={j['title_requested']:j for j in json.loads((ROOT/'journal_quellen.json').read_text())['journals']}
licenses={r['journal_id']:r for r in json.loads((OUT/'lizenzdetails.json').read_text())}
# Status is coverage of the requested 2000-present window, or the journal's shorter lifespan.
rowspec=[
('Journal of Finance','Wiley',4254,[4254,7578],'Vollzugriff','1946–heute; Wiley ab 1997, davor JSTOR','PDFs im Test_JF bereits erfolgreich geprüft'),
('Review of Financial Studies','Oxford University Press',3652,[3652,7580,126438],'Vollzugriff','1988–heute','HTML-Volltext-Stichprobe 2026 erreichbar; PDF-Abruf technisch noch unbestätigt'),
('Journal of Financial Economics','Elsevier',2112,[2112],'Vollzugriff','1974–heute; Nationallizenz, Freedom Collection und DEAL kombiniert','ScienceDirect erkennt Universitätsbibliothek Hagen'),
('Review of Finance','Oxford University Press',40384,[40384,63278],'Vollzugriff','1997–heute; inklusive damaliger Titelhistorie','HTML-Volltext-Stichprobe 2026 erreichbar; PDF-Abruf technisch noch unbestätigt'),
('Financial Analysts Journal','Taylor & Francis / CFA Institute',19097,[19097,110411,35444,11870],'Vollzugriff','1945–heute; laufende Verlagslizenz ab 1997','Verlagsseite: Access provided by FernUniversitaet'),
('Journal of Portfolio Management','Portfolio Management Research / With Intelligence',499383,[10206,499383,12102],'Teilzugriff','ProQuest 01.10.1987–30.11.2021 mit dokumentierter Volltextlücke 01.01.2020–21.11.2021; EBSCO ab 01.02.2022','Kein direkter PMR-Verlagszugang. EBSCO verlangt zusätzliche SSO-Anmeldung; alter ProQuest-Link liefert Browserfehler. Manuell prüfen; Übergang 12/2021–01/2022 unbestätigt.'),
('Journal of Asset Management','Springer Nature / Palgrave Macmillan',9597,[9597,20411,29218],'Vollzugriff','2000–heute','PDF-Stichprobe und FernUni-Zuordnung erfolgreich'),
('Financial Markets and Portfolio Management','Springer Nature',60105,[60105,31570],'Teilzugriff','2001–heute; älteres OA-Archiv 1987–2004 mit EZB-Unterbrechungshinweis (Vermerk 21.04.2020), aktuell nicht bestätigt','PDF-Stichprobe erfolgreich. Jahr 2000 nicht über die laufende Lizenz gedeckt; Altarchiv nur auf Anfrage.'),
('Journal of Banking & Finance','Elsevier',2910,[2910],'Vollzugriff','1977–heute; Nationallizenz, Freedom Collection und DEAL kombiniert','Lizenz nachgewiesen; Einzelartikelprüfung folgt nach Freigabe'),
('Journal of Financial and Quantitative Analysis','Cambridge University Press',93425,[93425,7579,18428,12067],'Vollzugriff','1966–heute; Nationallizenz bis 2021 und laufende Lizenz ab 2004','Lizenz nachgewiesen; Journal-Zugang technisch manuell zu prüfen'),
('Review of Asset Pricing Studies','Oxford University Press',149907,[149907,473577],'Vollzugriff','2011–heute, seit Erscheinungsbeginn','HTML-Volltext-Stichprobe 2026 erreichbar; PDF-Abruf technisch noch unbestätigt'),
('Journal of Investment Management','Journal of Investment Management (JOIM)',42124,[42124],'kein Zugriff','Keine FernUni-Volltextlizenz im EZB-Eintrag','Öffentliche Heftübersicht erreichbar; kein Nachweis eines Bibliotheks-Volltextzugangs. Einzelne OA-Titel erst nach Freigabe prüfen.'),
('Journal of Empirical Finance','Elsevier',3324,[3324],'Vollzugriff','1993–heute; Nationallizenz, Freedom Collection und DEAL kombiniert','Lizenz nachgewiesen; Einzelartikelprüfung folgt nach Freigabe'),
('European Financial Management','Wiley',4221,[4221],'Vollzugriff','1995–heute; Nationallizenz und DEAL kombiniert','Lizenz nachgewiesen; Verlags-Stichprobe separat dokumentiert'),
('Journal of Financial Research','Wiley',15866,[15866],'Vollzugriff','1998–heute laut geprüftem direkten DEAL-Zugang','Lizenz nachgewiesen; Verlags-Stichprobe separat dokumentiert'),
('Management Science','INFORMS; Volltext über EBSCO',17637,[5632,17637,19040,33412],'Vollzugriff','EBSCO ab 01.10.1954 laufend; kein Embargo in diesem EZB-Eintrag','Direkter Verlagseintrag nicht lizenziert. EBSCO fordert zusätzliche FernUni-SSO-Anmeldung: manuell freizuschalten.'),
('Review of Economics and Statistics','MIT Press',1301,[1301,7576],'Vollzugriff','1997–heute beim Verlag; JSTOR ab 1919 mit 6 Jahren Moving Wall','Verlagsroute landet in Cloudflare-Sicherheitsprüfung: manuell nachzuladen; keine fehlende Lizenz daraus ableitbar'),
('Journal of Business Economics','Springer Nature / Gabler',15113,[15113,652412],'Vollzugriff','2013–heute unter diesem Titel; gemeinsame Verlagsreihe ab 2006','PDF-Stichprobe erfolgreich, dabei OA-Artikel; institutionelle Lizenz zusätzlich im EZB-Eintrag bestätigt. Gleiche Titelreihe wie ZfB.'),
('Zeitschrift für Betriebswirtschaft','Springer Nature / Gabler',15113,[15113,652412],'Teilzugriff','2006–2012 als Vorgängertitel; 2000–2005 durch die geprüften Zugänge nicht nachgewiesen','Ab 2013 Journal of Business Economics. In der späteren Suche als eine Titelreihe behandeln; DOI-Deduplizierung.'),
('Schmalenbach Business Review','Springer Nature',231720,[231720,41177,55760],'Vollzugriff','2000–2020, abgeschlossener Erscheinungszeitraum','Lizenz und Verlagsarchiv bestätigt. Ab 2021 Nachfolger Schmalenbach Journal of Business Research, separat behandeln.'),
('Journal of Financial Markets','Elsevier',3511,[3511],'Vollzugriff','1998–heute','Lizenz nachgewiesen; Einzelartikelprüfung folgt nach Freigabe'),
('Financial Review','Wiley',24762,[24762],'Vollzugriff','1997–heute laut geprüftem direkten DEAL-Zugang','Lizenz nachgewiesen; Verlags-Stichprobe separat dokumentiert'),
('International Review of Financial Analysis','Elsevier',6844,[6844],'Vollzugriff','1992–heute; Nationallizenz, Freedom Collection und DEAL kombiniert','Lizenz nachgewiesen; Einzelartikelprüfung folgt nach Freigabe'),
('Journal of Sustainable Finance & Investment','Taylor & Francis',167377,[167377],'Vollzugriff','2011–heute, seit Erscheinungsbeginn','Lizenz nachgewiesen; Einzelartikelprüfung folgt nach Freigabe'),
('Journal of Alternative Investments','Portfolio Management Research / With Intelligence',499375,[10442,499375,82153],'Teilzugriff','ProQuest 01.07.2005–01.09.2021; EBSCO ab 01.04.2022','Kein direkter PMR-Zugang; Zeitlücke 09/2021–03/2022 und Jahre 2000–2004 nicht bestätigt. EBSCO zusätzliches SSO nötig.'),
('Journal of Fixed Income','Portfolio Management Research / With Intelligence',499380,[10444,499380,12068],'Teilzugriff','ProQuest 01.06.1997–01.09.2021; EBSCO ab 01.04.2022','Kein direkter PMR-Zugang; Zeitlücke 09/2021–03/2022 nicht bestätigt. EBSCO zusätzliches SSO nötig.'),
('Quantitative Finance','Taylor & Francis / Routledge',9744,[9744],'Vollzugriff','2001–heute, seit Erscheinungsbeginn','Lizenz nachgewiesen; Einzelartikelprüfung folgt nach Freigabe'),
]
# Overlay technical probes; successful OA samples demonstrate delivery, not institutional rights by themselves.
probes=[]
for name in ['probe_wiley.json','probe_springer.json']:
 p=OUT/name
 if p.exists():probes+=json.loads(p.read_text())
probe_by_id={r['journal_id']:r for r in probes if r.get('journal_id')}
rows=[]
for i,(journal,publisher,jid,ids,status,years,note) in enumerate(rowspec,1):
 proof=licenses[jid]
 lic=[l['text'].removeprefix('Zu den Volltexten: ') for x in ids for l in licenses[x]['links'] if l['text'].startswith('Zu den Volltexten')]
 if journal!='Zeitschrift für Betriebswirtschaft' and jid in probe_by_id:
  p=probe_by_id[jid]
  if p.get('pdf_ok'):note+='; PDF-Stichprobe erfolgreich: '+p.get('sample_url','')
  elif p.get('error'):note+='; technische Stichprobe nicht abgeschlossen (siehe Prüfnachweis)'
 row={'Nr.':i,'Journal':journal,'Verlag':publisher,'Zugriffsstatus':status,'Abgedeckte_Jahrgaenge':years,'Link':f'https://ezb.ur.de/detail.phtml?jour_id={jid}&bibid=FUH','Zugangsweg':'; '.join('EBSCO' if 'EBSCO' in licenses[x]['title'] else 'ProQuest' if 'ProQuest' in licenses[x]['title'] else 'JSTOR' if 'JSTOR' in licenses[x]['title'] else 'WISO' if 'wiso' in licenses[x]['title'] else 'Verlag / EZB' for x in ids),'Technischer_Pruefstatus_Hinweise':note,'EZB_Lizenzangaben':'; '.join(lic) or 'Volltexte nicht lizenziert','EZB_Quellen':'; '.join(f'https://ezb.ur.de/detail.phtml?jour_id={x}&bibid=FUH' for x in ids),'Verlagslink':source.get(journal,{}).get('publisher_journal_url',''),'Pruefdatum':'2026-11-22'}
 rows.append(row)
# Include the legally available OA successor only when the publisher itself and a PDF were verified.
successor=next((p for p in probes if p.get('series')=='41471' and p.get('pdf_ok') and 'Open access' in p.get('publishing_model','')),None)
if successor:
 rows.append({'Nr.':len(rows)+1,'Journal':'Schmalenbach Journal of Business Research','Verlag':'Springer Nature','Zugriffsstatus':'Vollzugriff','Abgedeckte_Jahrgaenge':'2021–heute, Open Access seit Gründung als fusionierter Nachfolger','Link':'https://link.springer.com/journal/41471','Zugangsweg':'Verlag / Open Access','Technischer_Pruefstatus_Hinweise':'Verlagsmodell Open access und PDF-Stichprobe bestätigt; Nachfolger von SBR und Schmalenbachs Zeitschrift für betriebswirtschaftliche Forschung.','EZB_Lizenzangaben':'Keine FernUni-Lizenz erforderlich: Open Access laut Verlagsseite','EZB_Quellen':'','Verlagslink':'https://link.springer.com/journal/41471','Pruefdatum':'2026-11-22'})
with (OUT/'JournalInventur.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(OUT/'JournalInventur.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
counts=dict(collections.Counter(r['Zugriffsstatus'] for r in rows));summary={'journal_entries':len(rows),'status':counts,'subject_search_started':False,'archive_migration_started':False,'approval':'Ausstehend: Journal-Inventur vor Beginn von Schritt 2 freigeben'}
(OUT/'Status.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
# One row per licensed route retains embargoes and source-side gaps without assuming seamless coverage.
routes=[]
for r in licenses.values():
 for a in r['links']:
  if a['text'].startswith('Zu den Volltexten'):
   routes.append({'EZB_ID':r['journal_id'],'EZB_Titel':r['title'].split(' | ')[0],'Lizenz_Jahrgaenge':a['text'].removeprefix('Zu den Volltexten: '),'Zugangslink':a['href'],'EZB_Quelle':r['url']})
with (OUT/'Zugangswege_Jahrgaenge.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(routes[0]));w.writeheader();w.writerows(routes)

def table(headers,rr):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(c).replace('|','\\|').replace('\n',' ') for c in row)+' |\n' for row in rr)
report=f'''# Journal-Inventur: FernUniversität in Hagen

Prüfdatum: 22. November 2026. **{len(rows)} Journal-/Titelhistorien-Einträge**, davon {counts.get('Vollzugriff',0)} Vollzugriff, {counts.get('Teilzugriff',0)} Teilzugriff und {counts.get('kein Zugriff',0)} ohne nachgewiesene FernUni-Volltextlizenz. Die Vorgänger-/Nachfolgertitel JBE und ZfB sind entsprechend dem Auftrag getrennt aufgeführt, müssen bei der Recherche aber gemeinsam behandelt werden.

**Freigabepunkt erreicht:** Es wurde keine thematische Papersuche, Paper-Auswahl oder Migration des Testarchivs für den Vollausbau begonnen. Journal-Heftseiten und einzelne beliebig gewählte Artikel wurden ausschließlich zur technischen Zugangsprüfung geöffnet; die Stichproben-PDFs wurden nicht ins Archiv aufgenommen.

## Bedeutung des Status

- **Vollzugriff**: Die aktuell in der FernUni-EZB ausgewiesenen Zugänge decken den Fokus 2000 bis heute ab, beziehungsweise den späteren Beginn oder früheren Abschluss des jeweiligen Titels. Es bedeutet nicht, dass sämtliche historischen Jahrgänge vor 2000 lizenziert sind. Die tatsächlich ausgewiesenen Zeiträume stehen je Zeile.
- **Teilzugriff**: Es gibt nachgewiesene Lizenzzeiträume, aber Lücken im Fokuszeitraum oder Einschränkungen beim Vorgängertitel. Embargo und Datenbanklücken werden nicht mit einem kontinuierlichen Zugang gleichgesetzt.
- **kein Zugriff**: Für den richtigen Journal-Titel ist in der FernUni-EZB keine Volltextlizenz ausgewiesen. Einzelne frei zugängliche Artikel bleiben dadurch möglich; eine OA-Prüfung ausgewählter Papers folgt erst nach Freigabe.

**Lizenz und technische Auslieferung sind getrennt dokumentiert.** Der Status beruht auf den live aus dem angemeldeten FernUni-Zugang gelesenen EZB-Lizenzangaben; die zusätzliche CSV-Spalte `Technischer_Pruefstatus_Hinweise` nennt tatsächliche Stichproben, noch nicht einzeln getestete Zeitschriften und technische Hürden. Ein Katalogeintrag allein garantiert keinen erfolgreichen Download jedes Artikels. Ein CAPTCHA oder zusätzliches SSO ist umgekehrt kein Beleg für fehlende Lizenzrechte. Bei OA-Stichproben wird daraus keine Bibliothekslizenz abgeleitet.

## Übersicht zur Freigabe

'''
report+=table(['Journal','Verlag','Status','Abgedeckte Jahrgänge','Quelle'],[[r['Journal'],r['Verlag'],r['Zugriffsstatus'],r['Abgedeckte_Jahrgaenge'],f'[EZB / Verlag]({r["Link"]})'] for r in rows])
report+='''
## Relevante Einschränkungen und technische Befunde

- **JPM:** Der direkte PMR-Eintrag ist nicht lizenziert, die aggregierten Zugänge sind jedoch verfügbar. ProQuest weist eine ausdrückliche Volltextlücke **01.01.2020–21.11.2021** aus. Ab Februar 2022 besteht ein EBSCO-Zugang. Eine lückenlose Deckung des Jahreswechsels 2021/2022 ist nicht nachgewiesen.
- **Journal of Alternative Investments / Journal of Fixed Income:** Teilzugriff über ProQuest und EBSCO mit nicht bestätigter Übergangsphase September 2021 bis März 2022; bei JAI zusätzlich keine nachgewiesene Abdeckung 2000–2004.
- **Management Science:** Der direkte Verlagseintrag ist nicht lizenziert. Der getrennte EBSCO-Eintrag nennt dagegen laufenden Volltext ab Oktober 1954 ohne ausgewiesenes Embargo. Die Verlags- und Aggregator-Einträge dürfen daher nicht verwechselt werden.
- **JOIM:** Richtiger Titel ist *Journal of Investment Management*, nicht das ähnlich benannte *Journal of Investment and Management*. Für JOIM ist keine FernUni-Lizenz ausgewiesen. Öffentliche Heftübersicht erreichbar; keine fachliche Suche begonnen.
- **FMPM:** Lizenz ab 2001; die EZB enthält für das frühere frei verfügbare Archiv 1987–2004 einen Unterbrechungshinweis vom 21.04.2020; die heutige Verfügbarkeit dieses Altbestands wurde nicht unabhängig bestätigt. Auf Anfrage verschickt der Anbieter einzelne Artikel. Diesen Altbestand deshalb nicht als sicher herunterladbar gezählt.
- **JBE/ZfB:** Gemeinsame Titelreihe, Zugang ab 2006. ZfB bis 2012; JBE ab 2013. 2000–2005 ist durch die geprüften Zugänge nicht nachgewiesen. SBR ist eine andere Reihe, endete 2020 und ging ab 2021 im Schmalenbach Journal of Business Research auf.
- **Verlags-/Volltextproben:** Der bestehende JF-Pilot enthält zehn erfolgreich geprüfte Verlags-PDFs. Elsevier, Springer und Taylor & Francis zeigen die FernUni-Zuordnung. Oxford lieferte HTML-Volltexte der drei geprüften Journals; die PDF-Fetch-Probe scheiterte technisch und ist kein Beleg einer Paywall. Die einzelnen Springer-/Wiley-Stichproben stehen in `probe_*.json`; OA-Proben bestätigen nur die Auslieferung dieses Artikels.
- **Manuelle Hürden:** EBSCO leitet auf eine zusätzliche FernUni-SSO-Anmeldung weiter. MIT Press zeigt eine Cloudflare-Sicherheitsprüfung. Ein alter ProQuest-Gateway-Link lieferte einen Browserfehler; der Cambridge-EZB-Weiterleitungsweg war in der ersten technischen Probe nicht abgeschlossen. Diese Punkte sind als technische Nachprüfung offen und werden bei der späteren Paperbeschaffung als „manuell nachzuladen“ behandelt, ohne die übrigen Journals zu stoppen.

## Dateien und Nachweise

- [JournalInventur.csv](JournalInventur.csv): vollständige Inventur einschließlich Hinweise, Verlagslinks und EZB-Quellen.
- [Zugangswege_Jahrgaenge.csv](Zugangswege_Jahrgaenge.csv): separate Lizenz-/Jahrgangsangaben je Plattform, einschließlich Embargo.
- `katalogsuche.json` und `lizenzdetails.json`: gespeicherte Live-Antworten der angemeldeten FUH-EZB; maßgeblich sind die konkret als „Zu den Volltexten“ ausgewiesenen lokalen Lizenzzeiträume, nicht die allgemeine Ampellegende am Seitenende.
- `zugangstests.json`, `probe_oup.json` und weitere `probe_*.json`: technische Prüfungen der Zugangswege und Stichproben. Keine Zugangsdaten oder Cookie-Dateien wurden exportiert.
- [Bibliografische Primärquellenliste](../../journal_quellen.json): Publisher-Zuordnung, Journal-URLs und Titelhistorien; darin noch enthaltene ursprüngliche „Live-Prüfung ausstehend“-Felder wurden durch die hier vorliegenden Live-Nachweise ergänzt, nicht als Lizenznachweis verwendet.

Die Inventur ist eine geprüfte Auswahl der genannten Kernjournals und weiterer fachlich relevanter Titel; sie ist keine vollständige Auflistung aller Tausende von über die Bibliothek verfügbaren Zeitschriften. Künftige Neuzugänge werden vor Aufnahme separat geprüft. Für die spätere Auswahl gilt weiterhin die harte Obergrenze von 200 eindeutigen Papers einschließlich des wiederzuverwendenden JF-Testbestands.

Bitte diese Inventur gemäß dem vom Nutzer gewünschten Vorgehen freigeben, bevor Schritt 2 beginnt.
'''
(OUT/'JournalInventur_Freigabe.md').write_text(report)
print(json.dumps(summary,ensure_ascii=False,indent=2))
