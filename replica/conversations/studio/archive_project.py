"""Create a recoverable source-only snapshot; refuse to duplicate a large archive in the limited workspace.
python replica/conversations/studio/archive_project.py /external/release/source-and-media.zip
python replica/conversations/studio/archive_project.py --cards   (only re-pack existing GIFs)
"""
from pathlib import Path as P
import sys,json,hashlib,zipfile,os
R=P(__file__).resolve().parents[3]
def add(z,key,b):
 v=zipfile.ZipInfo(key,(2026,11,29,0,0,0));v.compress_type=zipfile.ZIP_DEFLATED;v.external_attr=(0o100644<<16);z.writestr(v,b,compresslevel=6)
if '--cards' in sys.argv:
 dest=P(sys.argv[2]) if len(sys.argv)==3 else P(os.getenv('YM_CARD_ZIP',R/'Peach-and-Goma-Dance-Cards.zip'));dest.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(dest,'w') as z:
  for p in sorted((R/'Dance Cards').glob('*.gif')):add(z,p.name,p.read_bytes())
 raise SystemExit(0)
if len(sys.argv)!=2:raise SystemExit(__doc__)
out=P(sys.argv[1]).resolve();assert not out.is_relative_to(R),'Choose a release folder outside the working tree.';out.parent.mkdir(parents=True,exist_ok=True);skip={'.git','.wrangler','node_modules','dist','__pycache__','.cache','build','out','.venv','.pytest_cache'};ls=[R/n for n in ['README.md','IM Window Study.pdf','Archived offline booklets.txt','Peach-and-Goma.svg','Peach-and-Goma-Music-Room.svg','.gitignore'] if (R/n).is_file()];
for base in ['craft','replica','versions','cloud','Dance Cards','tools','.github','.devcontainer']:
 for f in (R/base).rglob('*'):
  rel=f.relative_to(R);hidden=any(s.startswith('.') and s not in ['.gitignore','.github','.devcontainer'] for s in rel.parts);bad_ext=f.suffix.lower() in ['.exe','.dll','.sqlite','.swf','.pyc','.log','.env'];
  if f.is_file() and not f.is_symlink() and not (hidden or set(rel.parts)&skip or bad_ext):ls.append(f)
notes='''RESTORE THE MESSENGER DESKTOP\n\nExtract this archive into a new empty project folder on a computer you control. It contains the editable source code, art, encoded media, render manifests, QA receipts and frozen first edition. The historical PDF is linked in Archived offline booklets.txt. No account, credentials, message database or legacy executable is included. The two large generated HTML exports and the ready-made deployment ZIP are separate downloads.\n\nInstall Python 3.10+ and Pillow. From the restored project root:\n  python replica/build.py\nOpen index.html. The adjacent versions/researched.html is a small launcher for it. To build an independent standalone and Cloudflare public assets outside this working folder instead:\n  python replica/build.py --standalone /path/to/exports/researched.html\n  python cloud/prepare.py --input /path/to/exports/researched.html --output /path/to/exports/dist\n  python cloud/package_release.py --assets /path/to/exports/dist --output "/path/to/exports/Friends Messenger - Cloudflare.zip"\nTo recreate the GIF download ZIP without re-rendering art:\n  python replica/conversations/studio/archive_project.py --cards\n\nIf you only want to chat, use the separately supplied ready-made Cloudflare kit and its README. No Python or historical installer is needed for that kit. Real service behavior was tested under local workerd, not in your production account.\n\nSee README.md for the current main preview, GitHub Pages/Actions setup and checks. For verification, SOURCE-SHA256.json covers the uncompressed source members. The saved edition hashes are in replica/references/conversations/verified-build.json. The original Power On hardware dossier, source hashes and UI notes are in replica/poweron/README.md and replica/references/poweron/. Earlier Aquarium and Arcade materials are in replica/finishing/README.md. The focused interactive, game and shell receipts are in replica/references/finishing/. Earlier Game Night restoration notes are in replica/encore/README.md. They distinguish original signed-out movies and sound defaults from reconstructed reactions, Doodle and self-sign-in cues. The original five cache scenes are documented separately in replica/conversations/studio/README.md. See replica/references/encore/acceptance.json, packed-media.json and replica/references/friends/doodle-checks.json for this update.\n'''
checks={};
with zipfile.ZipFile(out,'w') as z:
 for p in sorted(ls):
  rel=p.relative_to(R).as_posix();b=p.read_bytes();assert rel not in checks;checks[rel]=hashlib.sha256(b).hexdigest();add(z,rel,b)
 add(z,'RESTORE.txt',notes.encode());add(z,'SOURCE-SHA256.json',(json.dumps(checks,indent=1)+'\n').encode())
with zipfile.ZipFile(out) as z:assert z.testzip() is None;assert len(z.namelist())==len(checks)+2
print(len(checks),'source members,',out.stat().st_size,'bytes. MD5',hashlib.md5(out.read_bytes()).hexdigest())
