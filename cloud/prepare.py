"""Produce a deployable version of the standalone researched desk; no production tokens, programs or private data."""
from pathlib import Path as P
import base64,re,hashlib,json,shutil,tempfile,subprocess,sys,argparse,os
from html import escape
D=P(__file__).resolve().parent;R=D.parent;A=R/'replica/assets';ap=argparse.ArgumentParser();ap.add_argument('--input',type=P);ap.add_argument('--output',type=P,default=D/'dist');args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);files=out/'a';files.mkdir(exist_ok=True)
for q in files.iterdir():q.unlink()
if args.input:s=args.input.read_text()
else:
 with tempfile.TemporaryDirectory() as tmp:
  standalone=P(tmp)/'desk.html';subprocess.run([sys.executable,str(R/'replica/build.py'),'--only-standalone','--standalone',str(standalone)],check=True);s=standalone.read_text()
clip=re.compile(r'<script type="application/octet-stream" id="media-([0-9a-f]+)">[^<]+</script>');assert len(clip.findall(s))==146;s=clip.sub('',s)
for p in (A/'audibles').glob('*.webm'):shutil.copyfile(p,files/p.name)
# Externalize all large base64 image, audio and font payloads, including the CSS fonts and dance cards.
count=0
def external(m):
 global count
 mime=m[1];ext={'font/woff2':'woff2','image/png':'png','image/webp':'webp','image/jpeg':'jpg','image/svg+xml':'svg','image/gif':'gif','audio/ogg':'ogg','audio/wav':'wav'}.get(mime)
 if not ext:return m[0]
 data=base64.b64decode(m[2]);name=hashlib.sha256(data).hexdigest()[:24]+'.'+ext;p=files/name
 if not p.exists():p.write_bytes(data);count+=1
 return '/a/'+name
s=re.sub(r'data:([A-Za-z0-9/+.-]+);base64,([A-Za-z0-9+/=]+)',external,s);s=s.replace("if(!u)return 'none';if(!cssBinaries.has(u))", "if(!u)return 'none';if(u.startsWith('/a/'))return 'url(\"'+u+'\")';if(!cssBinaries.has(u))").replace("if(u.startsWith('data:image/')&&!/", "if((u.startsWith('data:image/')||/\\.(png|gif|webp|jpg|svg)$/.test(u))&&!/")
s=s.replace('function clipBytes(k){',"function clipBytes(k){if(/^[0-9a-f]{16}$/.test(k))return fetch('/a/'+k+'.webm').then(r=>{if(!r.ok)throw Error();return r.arrayBuffer()});")
s=s.replace("img-src data: blob:","img-src 'self' data: blob:").replace("font-src data:","font-src 'self' data:").replace("media-src blob: data:","media-src 'self' blob: data:").replace("connect-src 'none'","connect-src 'self'").replace("script-src 'unsafe-inline'","script-src 'self' 'unsafe-inline'")
# A connected desktop never writes DM history or account names to the demo's browser archive.
s=s.replace('little-xp.researched8.', 'little-xp.friends.v1.');s=re.sub(r"const save=\(key,v\)=>\{sessionValues.set\(key,v\);try\{.*?\}\};",'const save=(key,v)=>sessionValues.set(key,v);',s,count=1);s=re.sub(r"const load=\(key,fallback\)=>\{try\{.*?\}\};",'const load=(key,fallback)=>sessionValues.get(key)??fallback;',s,count=1)
s=s.replace('initDesktop();shellFinish();Eras.boot();','initDesktop();shellFinish();Eras.boot();FriendsLink.boot();');assert s.count('FriendsLink.boot();')==1
s=s.replace('class="contactname">${esc(f.id)}','class="contactname">${esc(f.name||f.id)}');s=s.replace("<span>Used only in Messenger ${n===8?'8.0':'11.5'}.</span>","<span>Shared with your private friends list.</span>")
s=s.replace('</head>', '<link rel="stylesheet" href="/club.css"><script src="/club.js"></script></head>');s=s.replace("style-src 'unsafe-inline'","style-src 'self' 'unsafe-inline'");s=s.replace('<body>','<body class="club-loading"><div id="club-gate" role="main" aria-label="Friends messenger"><div class="club-loading-text">Opening Messenger…</div></div><button id="club-badge" hidden></button>');s=s.replace('A hand-built, entirely offline Windows XP desktop with Yahoo! Messenger 5.6, 8.0 and 11.5, Internet Explorer 6, and a little corner of the old Web.','A private, invite-only web messenger with three classic Yahoo! Messenger interfaces.');s=s.replace('<title>Yahoo! Messenger 5.6 · 8.0 · 11.5 — Windows XP</title>','<title>Messenger Friends Edition · 5.6 / 8.0 / 11.5</title>');(out/'index.html').write_text(s)
for k in ['club.js','club.css']:shutil.copyfile(D/k,out/k)
(out/'_headers').write_text('/*\n  Referrer-Policy: no-referrer\n  X-Content-Type-Options: nosniff\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/a/*\n  Cache-Control: public, max-age=31536000, immutable\n')
all=[p for p in out.rglob('*') if p.is_file()];big=max(all,key=lambda x:x.stat().st_size);assert len(all)<=20000 and big.stat().st_size<25*1024**2;print(f'{len(all)} deployable files; largest: {big.name} ({big.stat().st_size:,} bytes); {count} deduplicated pictures, fonts and sounds, 146 movies.')
