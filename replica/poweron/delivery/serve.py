"""Serve only the verified Power On release. No uploads, membership service or directory listing.
Usage: python replica/poweron/delivery/serve.py RELEASE [PORT]. Run assemble.py first.
"""
from pathlib import Path as P
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import json,hashlib,shutil,mimetypes,sys
root=P(__file__).resolve().parents[3];rel=P(sys.argv[1]).resolve();port=int(sys.argv[2]) if len(sys.argv)>2 else 8082
files={'01':rel/'combined.html','02':rel/'researched.html','03':rel/'Friends Messenger - Cloudflare.zip','04':rel/'Source and media.zip','05':rel/'Peach-and-Goma-Dance-Cards.zip','06':root/'IM Window Study.pdf','07':root/'Dance Cards/green-hill-after-school.gif','08':root/'Dance Cards/one-more-crate.gif'}
# Freeze independently downloadable leaves alongside this manifest when a later master is made.
for number in ('06','07','08'):
 leaf=rel/'frozen'/files[number].name
 if leaf.is_file():files[number]=leaf
manifest=json.loads((rel/'release-index.json').read_text());routes={}
for k,p in files.items():
 assert p.stat().st_size==manifest[k]['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==manifest[k]['sha256'],k
 routes['/file/'+k]=(p,manifest[k]['file'])
routes.update({'/':(rel/'shelf.html',None),'/index.html':(rel/'shelf.html',None),'/desktop':(files['01'],None),'/replica':(files['02'],None),'/study':(files['06'],None),'/portable.zip':(root/'Power On offline downloads.zip','Power On offline downloads.zip'),'/guide.txt':(root/'Power On - Start here.txt','Power On - Start here.txt')});assert all(p.is_file() for p,n in routes.values())
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):self.serve(True)
 def do_HEAD(self):self.serve(False)
 def serve(self,body):
  item=routes.get(urlsplit(self.path).path)
  if not item:return self.send_error(404)
  p,n=item;self.send_response(200);self.send_header('Content-Type',mimetypes.guess_type(p.name)[0] or 'application/octet-stream');self.send_header('Content-Length',str(p.stat().st_size));self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-cache');
  if n:self.send_header('Content-Disposition',f'attachment; filename="{n}"')
  self.end_headers()
  if body:
   try:
    with p.open('rb') as f:shutil.copyfileobj(f,self.wfile,256*1024)
   except (BrokenPipeError,ConnectionResetError):pass
print('Power On desktop and eight verified downloads are ready.',flush=True);ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
