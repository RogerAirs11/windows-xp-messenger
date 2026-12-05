"""Serve the WORKING desktop, not a stamped historical release. python tools/serve_desktop.py
The only entry point the preview needs is /. No directory listing or browser-to-localhost requests.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse, os, mimetypes, shutil
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=8080);p.add_argument('--project-zip',type=Path,help='Optional packaged source, outside the working tree');a=p.parse_args()
current=ROOT/'index.html';assert current.is_file(),'Run python replica/build.py first.'
paths={'/':(current,None),'/index.html':(current,None),'/desktop':(current,None),'/downloads/desktop.html':(current,'Windows XP Messenger.html')}
for name in ('versions/from-memory.html','versions/researched.html','Peach-and-Goma-Music-Room.svg','Peach-and-Goma.svg','README.md'):
 paths['/'+name]=(ROOT/name,None)
for gif in (ROOT/'Dance Cards').glob('*.gif'):paths['/Dance Cards/'+gif.name]=(gif,None);paths['/downloads/'+gif.name]=(gif,gif.name)
if a.project_zip:paths['/downloads/project.zip']=(a.project_zip,'Windows XP Messenger - GitHub project.zip')
class App(BaseHTTPRequestHandler):
 def serve(self,body):
  path=unquote(urlsplit(self.path).path);item=paths.get(path)
  if not item or not item[0].is_file():return self.send_error(404)
  path,name=item
  # Open on EACH request, so an atomic replacement of index.html cannot leave / pinned to an archive.
  with path.open('rb') as f:
   size=os.fstat(f.fileno()).st_size;self.send_response(200);typ=mimetypes.guess_type(path.name)[0] or 'application/octet-stream';self.send_header('Content-Type',typ+('; charset=utf-8' if typ.startswith('text/') else ''));self.send_header('Content-Length',str(size));self.send_header('Cache-Control','no-store, max-age=0');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
   if name:self.send_header('Content-Disposition',f'attachment; filename="{name}"')
   self.end_headers()
   if body:
    try:shutil.copyfileobj(f,self.wfile,256*1024)
    except (BrokenPipeError,ConnectionResetError):pass
 def do_GET(self):self.serve(True)
 def do_HEAD(self):self.serve(False)
print(f'Windows XP Messenger on :{a.port}/ — serving {current}',flush=True);ThreadingHTTPServer(('0.0.0.0',a.port),App).serve_forever()
