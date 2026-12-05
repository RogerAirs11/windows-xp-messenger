"""Pack every fully-qualified Unicode Emoji 17.0 sequence, using Twemoji 17.0.3 CC-BY 4.0 PNGs."""
from pathlib import Path as P
from PIL import Image as I
import re,math,json,sys,hashlib
D=P(sys.argv[1]);here=P(__file__).resolve().parent;A=here.parents[1]/'assets';lines=(D/'u17.txt').read_text().splitlines();g=None;groups=[];entries=[];seen={};sources=[]
for line in lines:
 if line.startswith('# group: '):g=line.split(': ',1)[1];continue
 if '; fully-qualified' not in line:continue
 if g not in groups:groups.append(g)
 a,lab=line.split('# ',1);seq=''.join(chr(int(x,16)) for x in a.split(';')[0].split());name=re.split(r' E[\d.]+ ',lab,1)[1].strip();cp='-'.join(format(ord(c),'x') for c in seq);f=next((f for k in [cp,cp.replace('-fe0f','')] if (f:=D/'twemoji'/(k+'.png')).exists()),None);assert f,(seq,name);i=seen.setdefault(f,len(seen));entries.append([seq,name,groups.index(g),i]);
assert len(entries)==3944;cols=64;cell=24;rows=math.ceil(len(seen)/cols);atlas=I.new('RGBA',(cell*cols,cell*rows));
for p,i in seen.items():atlas.paste(I.open(p).convert('RGBA').resize((cell,cell),I.Resampling.LANCZOS),((i%cols)*cell,(i//cols)*cell))
(A/'emoji-atlas.webp').parent.mkdir(parents=True,exist_ok=True);atlas.save(A/'emoji-atlas.webp',quality=86,method=6,exact=True);(here/'emoji.json').write_text(json.dumps({'version':'17.0','groups':groups,'cols':cols,'rows':rows,'items':entries},ensure_ascii=False,separators=(',',':')));print('Emoji entries',len(entries),'mapped pictures',len(seen),'sprite bytes',(A/'emoji-atlas.webp').stat().st_size)
