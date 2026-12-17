"""Read an ordinary browser PDF response; no cookie export or traffic modification."""
import base64,json,pathlib,tempfile,time,urllib.request,websocket,shutil
class CDP:
 def __init__(self,port=43237):
  self.port=port;v=json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json/version'));self.ws=websocket.create_connection(v['webSocketDebuggerUrl'],suppress_origin=True,timeout=5);self.n=0;self.events=[]
 def call(self,method,params=None,sid=None,timeout=15):
  self.n+=1;ident=self.n;msg={'id':ident,'method':method,'params':params or {}}
  if sid:msg['sessionId']=sid
  self.ws.send(json.dumps(msg));end=time.monotonic()+timeout
  while time.monotonic()<end:
   try:r=json.loads(self.ws.recv())
   except websocket.WebSocketTimeoutException:continue
   if r.get('id')==ident:
    if 'error'in r:raise RuntimeError(str(r['error']))
    return r.get('result',{})
   self.events.append(r)
  raise TimeoutError(method)
 def download(self,url,timeout=35):
  target=self.call('Target.createTarget',{'url':'about:blank'})['targetId'];sid=self.call('Target.attachToTarget',{'targetId':target,'flatten':True})['sessionId']
  tmp=pathlib.Path(tempfile.mkdtemp(prefix='fernuni_pdf_'));errors=[];pdf_requests={};download_guid=None
  try:
   self.call('Browser.setDownloadBehavior',{'behavior':'allowAndName','downloadPath':str(tmp),'eventsEnabled':True})
   self.call('Page.enable',sid=sid);self.call('Network.enable',{'maxResourceBufferSize':50000000,'maxTotalBufferSize':100000000},sid=sid)
   self.call('Page.navigate',{'url':url},sid=sid)
   end=time.monotonic()+timeout
   while time.monotonic()<end:
    if self.events:r=self.events.pop(0)
    else:
     try:r=json.loads(self.ws.recv())
     except websocket.WebSocketTimeoutException:continue
    method=r.get('method');p=r.get('params',{})
    if method=='Browser.downloadWillBegin':download_guid=p['guid']
    if method=='Browser.downloadProgress' and p.get('state')=='completed':
     f=tmp/p['guid']
     if f.exists() and f.read_bytes().startswith(b'%PDF-'):return f.read_bytes(),{'method':'native browser download','url':url}
    if r.get('sessionId')!=sid:continue
    if method=='Network.responseReceived':
     resp=p['response'];ct=resp.get('mimeType','').lower()
     if 'pdf' in ct:pdf_requests[p['requestId']]=resp['url']
    if method=='Network.loadingFinished' and p['requestId'] in pdf_requests:
     try:
      body=self.call('Network.getResponseBody',{'requestId':p['requestId']},sid=sid)
      b=base64.b64decode(body['body']) if body.get('base64Encoded') else body['body'].encode('latin1')
      if b.startswith(b'%PDF-'):return b,{'method':'browser PDF response','url':pdf_requests[p['requestId']]}
     except Exception as e:errors.append(str(e))
   for f in tmp.iterdir():
    if f.is_file() and not f.name.endswith('.crdownload') and f.read_bytes().startswith(b'%PDF-'):return f.read_bytes(),{'method':'native browser download','url':url}
   raise RuntimeError('PDF browser response not available within timeout'+('; '+errors[-1] if errors else ''))
  finally:
   try:self.call('Target.closeTarget',{'targetId':target})
   except Exception:pass
   shutil.rmtree(tmp,ignore_errors=True)
 def close(self):self.ws.close()
if __name__=='__main__':
 import sys
 c=CDP()
 try:
  b,r=c.download(sys.argv[1]);pathlib.Path(sys.argv[2]).write_bytes(b);print(json.dumps({'bytes':len(b),**r}))
 finally:c.close()
