"""Stamp an independent release OUTSIDE the workspace. No live download points at mutable project files.
python replica/at-the-controls/prepare_shelf.py /external/release [--use-built]
"""
from pathlib import Path as P
import sys,base64,hashlib,json,re,shutil,subprocess,zipfile
D=P(__file__).resolve().parent;root=D.parents[1];rel=P(sys.argv[1]).resolve();assert not rel.is_relative_to(root),'Use a directory outside the project';rel.mkdir(parents=True,exist_ok=True);run=lambda *s:subprocess.run([sys.executable,*map(str,s)],cwd=root,check=True);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if '--use-built' not in sys.argv:run(root/'replica/build.py','--standalone',rel/'researched.html','--combined',rel/'combined.html')
slugs=['green-hill-after-school','one-more-crate'];names={'01':'At the Controls - Both desktops.html','02':'At the Controls - Researched desktop.html','04':'At the Controls - Source and media.zip','05':'Peach-and-Goma-Dance-Cards.zip','07':slugs[0]+'.gif','08':slugs[1]+'.gif'};files={'01':rel/'combined.html','02':rel/'researched.html','04':rel/'Source and media.zip','05':rel/names['05'],'07':rel/names['07'],'08':rel/names['08']}
for num,slug in zip(['07','08'],slugs):
 shutil.copyfile(root/'Dance Cards'/names[num],files[num]);shutil.copyfile(root/'replica/assets/shell'/('still-'+slug+'.webp'),rel/('still-'+num+'.webp'))
for key in ('01','02'):
 contents=files[key].read_bytes();a=json.loads(re.search(rb'<script type="application/json" id="xp-assets">(.+?)</script>',contents,re.S)[1]);assert b'audible-art.css' not in contents and b'--art-ratio' in contents
 for slug in slugs:assert base64.b64decode(a['gif-'+slug].split(',',1)[1])==(rel/(slug+'.gif')).read_bytes()
 del a,contents
with zipfile.ZipFile(files['05'],'w') as z:
 for f in sorted((root/'Dance Cards').glob('*.gif')):
  v=zipfile.ZipInfo(f.name,(2026,11,29,0,0,0));v.compress_type=zipfile.ZIP_DEFLATED;v.external_attr=(0o100644<<16);z.writestr(v,f.read_bytes(),compresslevel=6)
run(root/'replica/conversations/studio/archive_project.py',files['04']);shutil.copyfile(D/'showcase.html',rel/'showcase.html');meta={k:{'path':p.name,'download':names[k],'bytes':p.stat().st_size,'sha256':h(p)} for k,p in files.items()};(rel/'shelf-index.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta,indent=2))
