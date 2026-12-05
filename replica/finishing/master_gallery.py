"""Preserve the archived crystal-ball gallery crop and the two host speaker glyphs. Run after master_media.py. Inputs: extracted research /src, Mcb.gif gallery file."""
from pathlib import Path as P
import json,sys,hashlib,io
from PIL import Image as I
D=P(__file__).resolve().parent.parent;A=D/'assets/encore';r=D/'encore/recovery.json';data=json.loads(r.read_text());S=P(sys.argv[1]);f=P(sys.argv[2]);sha=lambda b:hashlib.sha256(b).hexdigest();ref='https://www.geocities.ws/nick007_k/Mcb.gif';a=I.open(f);v=a.crop((2,3,157,96)).convert('RGB');v.save(A/'crystal-gallery.png',optimize=True)
for k,p,why in [('crystal-gallery.png',ref,'crop of contemporary 160 × 100 gallery reference, not a mockup')]+[(f'scene-audio{i}.gif','magiccrystalball.yim / sound'+str(i)+'.gif','unmodified in-theme sound control') for i in range(2)]:
 if k.startswith('scene-audio'):(A/k).write_bytes((S/'magiccrystalball'/('sound'+k[-5]+'.gif')).read_bytes());
 b=(A/k).read_bytes();data['files'][k]={'source':p,'method':why,'size':len(b),'sha256':sha(b)}
data['sources']['crystal-gallery']={'url':ref,'sha256':sha(f.read_bytes()),'dimensions':list(a.size)};r.write_text(json.dumps(data,indent=2)+'\n')
