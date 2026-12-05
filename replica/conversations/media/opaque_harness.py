"""File-backed opaque srcdoc: avoids passing a 35 MB file through CDP as a JavaScript argument."""
from pathlib import Path as P
import html,tempfile

def viewer(p,path,w,h,srcdoc=False):
 with tempfile.TemporaryDirectory() as scratch:
  dest=P(scratch)/'viewer.html'
  if not srcdoc:
   dest.write_text(f'<!doctype html><meta charset=utf-8><iframe sandbox="allow-scripts" width="{w}" height="{h}" src="{html.escape(P(path).resolve().as_uri())}"></iframe>');p.goto(dest.as_uri());assert p.evaluate('document.querySelector("iframe").clientWidth>0');return
  with dest.open('w') as f:
   f.write(f'<!doctype html><meta charset=utf-8><iframe sandbox="allow-scripts" width="{w}" height="{h}" srcdoc="');
   with P(path).open() as content:
    while chunk:=content.read(65536):f.write(html.escape(chunk,quote=True))
   f.write('"></iframe>')
  p.goto(dest.as_uri());assert p.evaluate('document.querySelector("iframe").clientWidth>0')
