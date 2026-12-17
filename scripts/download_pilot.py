#!/usr/bin/env python3
"""Download only the approved ten papers through an existing FernUni login."""
import base64,hashlib,json,pathlib,re,subprocess,time,unicodedata
from urllib.parse import urlparse
import requests
from jf_workflow import ROOT,OUT,browser_eval

RECORDS=OUT/'download_details.json'
def norm(s):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
def existing_index():
    records=json.loads(RECORDS.read_text()) if RECORDS.exists() else []
    by_doi={r['doi'].lower():r for r in records if r.get('status')=='Erfolg' and (OUT/r['filename']).is_file()}
    by_title={norm(r['title']):r for r in by_doi.values()}
    # Also check PDFs that predate the manifest, without relying on filenames.
    pdfs=[]
    for p in OUT.glob('*.pdf'):
        r=subprocess.run(['pdftotext','-f','1','-l','2',str(p),'-'],capture_output=True,text=True)
        pdfs.append((p,r.stdout,norm(r.stdout)))
    return by_doi,by_title,pdfs

def download(p):
    rec={k:v for k,v in p.items() if k not in ['download_status','access_hint']}
    rec.update(status='Fehlgeschlagen',acquisition='nicht verfügbar',checked_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),error='')
    doi=p['doi']; path=OUT/p['filename']
    assert len(path.name)<=60 and re.fullmatch(r'[A-Za-z0-9_]+\.pdf',path.name)
    by_doi,by_title,pdfs=existing_index()
    duplicate=by_doi.get(doi.lower()) or by_title.get(norm(p['title']))
    if duplicate:
        rec.update(duplicate);rec['duplicate_action']='Bereits vorhanden; nicht erneut heruntergeladen';return rec
    for old,text,normalized in pdfs:
        if doi.lower() in text.lower() or norm(p['title']) in normalized:
            rec.update(status='Erfolg',filename=old.name,acquisition='Verlag',duplicate_action='Vorhandene PDF anhand DOI/Titel erkannt; nicht erneut heruntergeladen')
            return rec
    if path.exists(): raise RuntimeError('Zieldatei vorhanden, aber DOI/Titel nicht sicher zuordenbar')
    try:
        response=requests.get(p['doi_url'],timeout=20,allow_redirects=True)
        rec['resolver_url']=p['doi_url'];rec['resolver_destination']=response.url
        rec['resolver_http_status']=response.status_code
        rec['resolver_redirects']=[{'status':h.status_code,'url':h.url,'location':h.headers.get('Location')} for h in response.history]
        if 'wiley.com' not in urlparse(response.url).hostname:
            raise RuntimeError('DOI-Linkresolver erreichte nicht die erwartete Wiley-Plattform')
        # Read the actual article metadata in the authenticated publisher session.
        js=r'''(async()=>{const r=await fetch('/doi/'+DOI,{credentials:'same-origin',signal:AbortSignal.timeout(25000)});const d=new DOMParser().parseFromString(await r.text(),'text/html');return {status:r.status,url:r.url,title:d.title,meta:[...d.querySelectorAll('meta[name^="citation_"]')].map(m=>({name:m.name,content:m.content})),pdf:[...d.querySelectorAll('a[href]')].map(a=>({text:a.textContent.trim(),href:new URL(a.getAttribute('href'),r.url).href})).filter(a=>a.text==='Download PDF')};})()'''.replace('DOI',json.dumps(doi))
        article=browser_eval(js,timeout=40);rec['publisher_metadata']=article
        metas={}
        for m in article['meta']: metas.setdefault(m['name'],[]).append(m['content'])
        if doi.lower() not in [d.lower() for d in metas.get('citation_doi',[])]:
            raise RuntimeError('Verlagsmetadaten bestätigen die erwartete DOI nicht; ggf. Login/Captcha: manuell nachzuladen')
        if not any('journal of finance' in j.lower() for j in metas.get('citation_journal_title',[])):
            raise RuntimeError('Verlagsmetadaten bestätigen Journal of Finance nicht')
        pdf_url=article['pdf'][0]['href'] if article['pdf'] else metas.get('citation_pdf_url',[''])[0]
        if not pdf_url: raise RuntimeError('Kein PDF-Link in der Verlagsseite: manuell nachzuladen')
        js=r'''(async()=>{let r=await fetch(PDF_URL,{credentials:'same-origin',signal:AbortSignal.timeout(25000)});if(!r.ok)throw new Error('PDF-Wrapper HTTP '+r.status);let b=new Uint8Array(await r.arrayBuffer());if(String.fromCharCode(...b.slice(0,5))!=='%PDF-'){const t=new TextDecoder().decode(b);const match=t.match(/var src\s*=\s*["']([^"']+pdfdirect[^"']*)["']/);if(!match)throw new Error('Kein PDF und kein PDF-Direktlink; ggf. Login/Captcha: manuell nachzuladen');r=await fetch(new URL(match[1],r.url).href,{credentials:'same-origin',signal:AbortSignal.timeout(25000)});if(!r.ok)throw new Error('PDF HTTP '+r.status);b=new Uint8Array(await r.arrayBuffer());}if(String.fromCharCode(...b.slice(0,5))!=='%PDF-')throw new Error('Download ist keine PDF: manuell nachzuladen');let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode(...b.subarray(i,i+32768));return{url:r.url,size:b.length,data:btoa(s)};})()'''.replace('PDF_URL',json.dumps(pdf_url))
        result=browser_eval(js,timeout=65)
        binary=base64.b64decode(result.pop('data'),validate=True)
        assert binary.startswith(b'%PDF-') and len(binary)==result['size']
        temp=path.with_suffix('.part')
        temp.write_bytes(binary)
        try:
            info=subprocess.run(['pdfinfo',str(temp)],capture_output=True,text=True,check=True).stdout
            pages=int(re.search(r'^Pages:\s*(\d+)',info,re.M).group(1))
            start,end=map(int,p['pages'].split('-'));expected=end-start+1
            if pages!=expected: raise RuntimeError(f'PDF-Seitenzahl {pages} statt bibliografisch erwarteter {expected}')
            text=subprocess.run(['pdftotext','-f','1','-l','2',str(temp),'-'],capture_output=True,text=True,check=True).stdout
            if norm(p['title']) not in norm(text):
                raise RuntimeError('Titel wurde im PDF-Text nicht vollständig bestätigt; manuell nachzuladen')
            temp.rename(path)
        finally:
            if temp.exists():temp.unlink()
        rec.update(status='Erfolg',acquisition='OA' if p.get('access_hint','').find('Open Access')>=0 else 'Verlag',pdf_pages=pages,size_bytes=len(binary),sha256=hashlib.sha256(binary).hexdigest(),download_url=result['url'],pdf_title_verified=True)
    except Exception as e:
        rec['error']=str(e)
        if 'manuell' not in rec['error']: rec['error']+='; manuell nachzuladen'
    return rec

if __name__=='__main__':
    papers=json.loads((ROOT/'jf_kandidaten.json').read_text())
    records=json.loads(RECORDS.read_text()) if RECORDS.exists() else []
    import sys
    selected={int(x) for x in sys.argv[1:]} if len(sys.argv)>1 else {p['nr'] for p in papers}
    for p in papers:
        if p['nr'] not in selected:continue
        rec=download(p)
        records=[r for r in records if r['doi'].lower()!=rec['doi'].lower()]+[rec]
        records.sort(key=lambda r:r['nr'])
        RECORDS.write_text(json.dumps(records,ensure_ascii=False,indent=2))
        print(json.dumps({k:rec.get(k) for k in ['nr','doi','filename','status','pdf_pages','error']},ensure_ascii=False),flush=True)
