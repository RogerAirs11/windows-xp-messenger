"""Master inert media from the preserved Yahoo cache. Arguments: cache/imv.zip, directory of FFDec exports, ffmpeg.
FFDec 26.6: -format frame:png,sprite:png -export frame,sprite DEST INPUT.swf
No ActionScript is run or shipped. Keep temporary masters outside the workspace."""
from pathlib import Path as P
from PIL import Image as I,ImageDraw,ImageOps
import sys,zipfile,tempfile,shutil,subprocess,hashlib,json,io
root=P(__file__).resolve().parents[2];out=root/'assets/imv';out.mkdir(exist_ok=True);archive,frames,ffmpeg=map(P,sys.argv[1:]);z=zipfile.ZipFile(archive);rec={};h=lambda b:hashlib.sha256(b).hexdigest();names=['fishtank','leaves','snowflake','hellokitty','peanuts']
def write(key,data,src,how):
 f=out/key;f.write_bytes(data);rec[key]={'source':src,'method':how,'sha256':h(data),'bytes':len(data)}
def member(name):return next(n for n in z.namelist() if n.rstrip('/').endswith('/'+name) or n==name)
for name in names:
 for f in [n for n in z.namelist() if '/'+name+'/' in '/'+n and n.endswith('.gif')]:
  if f.endswith('subscribe.gif'):continue
  a=z.read(f);write(name+'-'+P(f).name,a,f,'byte-for-byte cache GIF')
 for f in [n for n in z.namelist() if '/'+name+'/' in '/'+n and n.endswith('.wav')]:
  a=subprocess.check_output([str(ffmpeg),'-hide_banner','-loglevel','error','-i','pipe:0','-c:a','libvorbis','-q:a','8','-f','ogg','pipe:1'],input=z.read(f));write(name+'-'+P(f).stem+'.ogg',a,f,'original PCM to Vorbis q8')
# Chococat and Peanuts root-stage exports have a white matte. Keep enclosed whites, e.g. the eyes.
# Recover contiguous stage white with a C flood-fill; native sprite exports already have coverage alpha.
def trans(f,matte):
 im=I.open(f).convert('RGBA')
 if matte:
  import numpy as np
  from scipy.ndimage import binary_fill_holes
  rgb=np.asarray(im)[:,:,:3];alpha=binary_fill_holes(np.min(rgb,axis=2)<250);im.putalpha(I.fromarray(alpha.astype('uint8')*255))
 return im

def movie(name,ff,sub,n,stem,width,matte=False,loop=True):
 base=frames/(ff+'.swf')/sub;ims=[];dur=[];prev=None;box=None
 for i in range(1,n+1):
  f=base/(str(i)+'.png');raw=f.read_bytes();delay=round(i*1000/12)-round((i-1)*1000/12)
  if prev==raw:dur[-1]+=delay;continue
  a=trans(f,matte);prev=raw;b=a.getbbox();
  if b:box=b if not box else (min(box[0],b[0]),min(box[1],b[1]),max(box[2],b[2]),max(box[3],b[3]))
  ims.append(a);dur.append(delay)
 assert box;ims=[a.crop(box) for a in ims];ims=[a.resize((width,round(width*a.height/a.width)),I.Resampling.LANCZOS) if a.width>width else a for a in ims];buf=io.BytesIO();ims[0].save(buf,'WEBP',save_all=True,append_images=ims[1:],duration=dur,lossless=True,method=3,loop=0 if loop else 1);src=member(name+'/'+ff+'.swf');write(name+'-'+stem+'.webp',buf.getvalue(),src,f'FFDec {sub}, frames 1–{n}, original 12 fps; alpha WebP');buf=io.BytesIO();ims[0].save(buf,'PNG',optimize=True);write(name+'-'+stem+'-still.png',buf.getvalue(),src,'poster from the same timeline');print(name,stem,len(ims),box,flush=True)
movie('peanuts','peanuts','frames',37,'mail',211,True,False)
movie('hellokitty','choco','frames',251,'fishing',234,True)
movie('hellokitty','chocobuzz','frames',64,'catch',242,True,False)
movie('hellokitty','ducks','sprites/DefineSprite_10',61,'ducks',228)
movie('hellokitty','water','sprites/DefineSprite_7',121,'water',229)
snow=I.open(out/'snowflake-snowman.gif');snow.seek(9);buf=io.BytesIO();snow.convert('RGBA').save(buf,'PNG');write('snowflake-snowman-still.png',buf.getvalue(),member('snowflake/snowman.gif'),'idle pose: frame 10')
for k in ['fishtank','snowflake','leaves']:
 a=I.open(out/(k+'-preview.gif')).convert('RGB').crop((3,29,166,116));b=io.BytesIO();a.save(b,'PNG',optimize=True);write(k+'-gallery.png',b.getvalue(),member(k+'/preview.gif'),'scene-area crop of original 175 × 150 preview, (3,29)–(166,116)')
# Compose two gallery thumbnails from the recovered licensed pieces, not new drawn art.
for k in ['peanuts','hellokitty']:
 w,hh=164,94;can=I.new('RGBA',(w,hh));bg=I.open(out/(k+('-bg.gif' if k=='peanuts' else '-bg2.gif'))).convert('RGBA').resize((w,hh));can.alpha_composite(bg)
 def layer(n,size,pos):
  a=I.open(out/(k+'-'+n)).convert('RGBA');a.thumbnail(size,I.Resampling.LANCZOS);can.alpha_composite(a,pos)
 if k=='peanuts':
  grass=I.open(out/'peanuts-grass.gif').convert('RGBA').resize((70,34));[can.alpha_composite(grass,(x,61)) for x in range(0,w,70)];layer('mail-still.png',(98,65),(62,16));layer('logo.gif',(66,10),(3,81))
 else:layer('water-still.png',(164,40),(0,69));layer('fishing-still.png',(124,66),(37,26));layer('ducks-still.png',(64,26),(4,58))
 b=io.BytesIO();can.convert('RGB').save(b,'WEBP',quality=91);write(k+'-preview.webp',b.getvalue(),k,'thumbnail composed from the original stills')
(root/'conversations/studio/scenes-manifest.json').write_text(json.dumps({'archive':'https://archive.org/download/yahoomessengercache2004/cache/imv.zip','archiveSha256':h(archive.read_bytes()),'themes':names,'scope':'Original cache artwork and two sounds; host timing, positions, picker and network behavior reconstructed. Encoded control scripts not run.','files':rec},indent=2)+'\n')
