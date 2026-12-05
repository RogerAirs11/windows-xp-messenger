"""Named live preview for the stamped At the Controls release. No uploads, accounts or directory listing."""
from pathlib import Path as P
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import json,hashlib,shutil,mimetypes,sys
rel=P(sys.argv[1]).resolve();port=int(sys.argv[2]) if len(sys.argv)>2 else 8083;meta=json.loads((rel/'shelf-index.json').read_text());route={'/':(rel/'showcase.html',None),'/index.html':(rel/'showcase.html',None)}
for k,r in meta.items():
 p=rel/r['path'];assert p.parent==rel and p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];route['/file/'+k]=(p,r['download'])
 if k in ('07','08'):route['/watch/'+k]=(p,None);route['/still/'+k]=(rel/('still-'+k+'.webp'),None)
 if k=='01':route['/desktop']=(p,None)
assert all(p.is_file() for p,n in route.values())
class Download(BaseHTTPRequestHandler):
 def handle_one(self,body):
  val=route.get(urlsplit(self.path).path)
  if val is None:return self.send_error(404)
  p,name=val;self.send_response(200);self.send_header('Content-Type',mimetypes.guess_type(p.name)[0] or 'application/octet-stream');self.send_header('Content-Length',str(p.stat().st_size));self.send_header('Cache-Control','no-cache');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');
  if name:self.send_header('Content-Disposition',f'attachment; filename="{name}"')
  self.end_headers()
  if body:
   try:
    with p.open('rb') as f:shutil.copyfileobj(f,self.wfile,256*1024)
   except (ConnectionResetError,BrokenPipeError):pass
 def do_HEAD(self):self.handle_one(False)
 def do_GET(self):self.handle_one(True)
print('At the Controls: the revised GIFs, live Messenger and matching downloads are ready.',flush=True);ThreadingHTTPServer(('0.0.0.0',port),Download).serve_forever()
