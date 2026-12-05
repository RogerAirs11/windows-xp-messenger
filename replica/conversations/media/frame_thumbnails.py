"""Measure visible art, not the 96×96 recording stage. Does not resample or rewrite a recording.
Run after master_audibles.py encode. Output is small layout metadata for the offline player.
Requires Python, Pillow, NumPy and ffmpeg (or imageio-ffmpeg)."""
from pathlib import Path
import base64,json,subprocess,shutil
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
assets=here.parents[1]/'assets/audibles'
ff=shutil.which('ffmpeg')
if not ff:
 import imageio_ffmpeg
 ff=imageio_ffmpeg.get_ffmpeg_exe()

def bbox(mask):
 y,x=np.nonzero(mask)
 return (int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)) if len(y) else None

def anchor(ink):
 # Locate an inked patch for the little badge, favouring the lower right. Keep the centre
 # available as a separate Send/Select hit even with the larger touch target.
 h,w=ink.shape;best=(-1,None)
 for ax in (.19,.24,.34,.44,.54,.66,.75,.80):
  for ay in (.26,.38,.52,.63,.75,.81):
   if abs(ax-.5)<.249 and abs(ay-.5)<.249:continue
   patch=ink[max(0,round((ay-.14)*h)):min(h,round((ay+.14)*h)),max(0,round((ax-.13)*w)):min(w,round((ax+.13)*w))]
   centre=ink[max(0,round(ay*h)-2):min(h,round(ay*h)+3),max(0,round(ax*w)-2):min(w,round(ax*w)+3)]
   score=float(patch.mean())+.30*float(centre.mean())-.35*((ax-.76)**2+(ay-.73)**2)**.5
   if score>best[0]:best=(score,[round(ax*100),round(ay*100)])
 return best[1]

records=json.loads((here/'audible-verification.json').read_text());out={};count=0
for a in records:
 k=a['key'];pic=np.array(Image.open(assets/(k+'.webp')).convert('RGB'));assert pic.shape==(96,96,3)
 # Lossless poster. Disregard only almost-white antialias fringe; retain detached type,
 # motion lines and isolated marks as well as the largest character.
 l,t,r,b=bbox(pic.min(2)<249);xy=anchor(pic[t:b,l:r].min(2)<225)
 raw=subprocess.check_output([ff,'-v','error','-threads','1','-i',str(assets/(k+'.webm')),'-map','0:v:0','-an','-threads','1','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']);frames=np.frombuffer(raw,np.uint8).reshape(-1,96,96,3);assert len(frames)==a['frames'];boxes=[]
 for f in frames:
  q=f.min(2);strong=q<237;light=q<247
  # VP9 flat white occasionally rings one isolated near-white sample beyond the ink.
  X=np.where((strong.any(0))|(light.sum(0)>=2))[0];Y=np.where((strong.any(1))|(light.sum(1)>=2))[0]
  boxes.append((int(X.min()),int(Y.min()),int(X.max()+1),int(Y.max()+1)) if len(X) and len(Y) else None)
 visible=[v for v in boxes if v];assert visible;left=min(v[0] for v in visible);right=max(v[2] for v in visible);height=max(v[3]-v[1] for v in visible)
 bottoms=bytes(v[3] if v else 96 for v in boxes);bottom=bottoms[0] if len(set(bottoms))==1 else base64.b64encode(bottoms).decode('ascii')
 # L,T,W,H of poster; badge centre in percent; film union left/right, max ink height,
 # constant frame rate and lower ink edge(s). Stable movie magnification across the clip.
 out[k]=[l,t,r-l,b-t,*xy,left,right,height,a['fps'],bottom];count+=len(frames)
(here/'audible-framing.json').write_text(json.dumps(out,separators=(',',':'),sort_keys=True)+'\n');print(f'{len(out)} lossless poster bounds; {count} decoded movie frames measured. Original media unchanged.')
