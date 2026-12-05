"""Convert selected archive illustrations to exact horizontal runs of pixels for the SVG CRT. No ROMs, old code, game engine or screen recording. Input files are named as below. Source addressing recorded with content hashes."""
from pathlib import Path as P
from PIL import Image as I
import hashlib,json,sys
src=P(sys.argv[1]);root=P(__file__).resolve().parents[2];out={};ref={}
for key,name,y in [('run','Sonic run.gif',1),('walk','Sonic walk.gif',4),('roll','Sonic kaiten.gif',1),('ring','Sonic-1-2-CD-Ring.gif',1)]:
 f=src/name;a=I.open(f);n=name.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();ref[key]={'page':'https://sonic.fandom.com/wiki/File:'+n,'media':'https://static.wikia.nocookie.net/sonic/images/'+h[0]+'/'+h[:2]+'/'+n,'originalDownloadSha256':hashlib.sha256(f.read_bytes()).hexdigest(),'decodedFrames':a.n_frames,'originalSize':a.size,'pixelDivisor':y};fs=[]
 for i in range(a.n_frames):
  a.seek(i);im=a.convert('RGBA');im=im.resize((im.width//y,im.height//y),I.Resampling.NEAREST);cols={};pix=im.load()
  for row in range(im.height):
   x=0
   while x<im.width:
    p=pix[x,row];r=x+1
    while r<im.width and pix[r,row]==p:r+=1
    if p[3]>128:cols.setdefault('#%02x%02x%02x'%p[:3],[]).append(f'M{x} {row}h{r-x}v1H{x}Z')
    x=r
  fs.append([im.width,im.height,''.join('<path fill="'+k+'" d="'+''.join(v)+'"/>' for k,v in cols.items())]);
 out[key]=fs
(root/'replica/polish/arcade-cels.json').write_text(json.dumps(out,separators=(',',':'))+'\n');(root/'replica/finishing/sprite-sources.json').write_text(json.dumps(ref,indent=2)+'\n')
