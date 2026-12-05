"""Master portable, inert media. Args: original extracted clients dir, research staging dir.
The only cabinet members consumed are GIF/WAVs. No Flash, .imv or old executable is run.
Login frame dirs are FFDec -ignorebackground -format frame:png outputs; holds extend only ShowFrame tags.
"""
from pathlib import Path as P
from PIL import Image as I
import hashlib,struct,zlib,sys,json,io,math
W,U=map(P,sys.argv[1:3]);D=P(__file__).resolve().parent;A=D.parent/'assets/encore';A.mkdir(exist_ok=True);sha=lambda b:hashlib.sha256(b).hexdigest();files={};sources={};meta={}
def save(name,b,source,how='original file, unmodified'):
 (A/name).write_bytes(b);files[name]={'source':source,'method':how,'size':len(b),'sha256':sha(b)}
def cab(f):
 b=f.read_bytes();p=struct.unpack_from('<I',b,16)[0];nf=struct.unpack_from('<H',b,28)[0];q,n,method=struct.unpack_from('<IHH',b,36);assert method==1;buf=b'';ls={}
 for _ in range(n):
  _,sz,raw=struct.unpack_from('<IHH',b,q);chunk=b[q+8:q+8+sz];q+=8+sz;assert chunk[:2]==b'CK';data=zlib.decompressobj(-15,zdict=buf[-32768:]).decompress(chunk[2:]);assert len(data)==raw;buf+=data
 for _ in range(nf):
  sz,o=struct.unpack_from('<II',b,p);end=b.index(b'\0',p+16);key=b[p+16:end].decode('ascii').split('\\')[-1];ls[key]=buf[o:o+sz];p=end+1
 return ls
for k,package,ts in [('hearts','hearts-7','20030707033200'),('garfield','garfield','20020816195219'),('precious','precious-3','20030707034302'),('crystal','magiccrystalball','20020628090238'),('fishtank','fishtank','20020802224558')]:
 f=U/'src'/(package+'.yim');ls=cab(f);sources[package]={'url':f'https://web.archive.org/web/{ts}id_/http://us.dl1.yimg.com/download.yahoo.com/dl/imv/{package}.yim','sha256':sha(f.read_bytes()),'members':list(ls)}
 if k=='fishtank':continue
 for n,b in ls.items():
  if n.endswith(('.gif','.wav')) and n not in ['ftd.gif','imvironments.gif','button1.gif','button2.gif','sound0.gif','sound1.gif']:save(k+'-'+n,b,package+'.yim / '+n)
 for n,b in ls.items():
  if n.endswith('.gif') and (k+'-'+n) in files:
   im=I.open(io.BytesIO(b));
   if im.n_frames>1:
    o=io.BytesIO();im.convert('RGBA').save(o,'PNG',optimize=True);save(k+'-'+P(n).stem+'-reduced.png',o.getvalue(),package+'.yim / '+n,'first frame for reduced motion')
 if 'preview.gif' in ls:
  v=I.open(io.BytesIO(ls['preview.gif'])).convert('RGB').crop((3,29,166,116))
 else:
  v=I.new('RGB',(163,87),'#333344');ball=I.open(io.BytesIO(ls['ball.gif'])).convert('RGBA');ball.thumbnail((95,84));v.paste(ball,(37,1),ball)
 o=io.BytesIO();v.save(o,'PNG',optimize=True);save(k+'-gallery.png',o.getvalue(),package+'.yim','cropped original preview' if 'preview.gif' in ls else 'composed using original ball.gif')
save('doodle-gallery.gif',(U/'src/doodle-gallery.gif').read_bytes(),(U/'src/doodle-gallery-url.txt').read_text());
for n,d in [(5,'five'),(8,'eight'),(11,'eleven')]:
 for name,ev in [('knock' if n!=11 else 'online','on'),('door' if n!=11 else 'offline','off'),('doorbell' if n!=11 else 'buzz','buzz'),('chimeup' if n!=11 else 'message','im')]:
  f=W/(d+'-named')/'%MAINDIR%/Media'/(name+'.wav');save(f'snd-{n}-{ev}.wav',f.read_bytes(),f'{d}: Media/{name}.wav')
for k in ['base','berry']:
 src=W/('eight-named/%MAINDIR%/Media/misc/login.swf' if k=='base' else 'eleven-named/%MAINDIR%/skins/Glossy Berry/animation/login.swf');sources[k]={'file':str(src.relative_to(W)),'sha256':sha(src.read_bytes()),'rate':24,'labels':{'asleep':1,'connecting':3,'awaking':5,'connected':51}};
 for label,stem,lo,count,loop in [('asleep','h2',1,95,0),('connecting','h4',3,60,0),('awaking','all',5,46,1),('connected','all',51,42,0)]:
  fs=[I.open(U/'login'/f'a-{k}-{stem}'/(str(i)+'.png')).convert('RGBA') for i in range(lo,lo+count)];delay=[round((i+1)*1000/24)-round(i*1000/24) for i in range(count)];o=io.BytesIO();fs[0].save(o,'WEBP',save_all=True,append_images=fs[1:],duration=delay,loop=loop,lossless=True,method=4);save(f'login-{k}-{label}.webp',o.getvalue(),sources[k]['file'],f'FFDec alpha frames, {count} at original 24 fps, lossless WebP');o=io.BytesIO();fs[0].save(o,'PNG');save(f'login-{k}-{label}-still.png',o.getvalue(),sources[k]['file'],'exact first rendered frame for reduced motion')
fs=[I.open(f).convert('RGB') for f in sorted((U/'login').glob('avi461-*.png'))];o=io.BytesIO();fs[0].save(o,'WEBP',lossless=True,save_all=True,append_images=fs[1:],duration=[round(1000*(i+1)/6)-round(1000*i/6) for i in range(len(fs))],loop=0);save('login-5-connecting.webp',o.getvalue(),'5.6 res_msgr.dll / AVI 461','original AVI frames, 80 × 80, 6 fps');o=io.BytesIO();fs[0].save(o,'PNG');save('login-5-still.png',o.getvalue(),'5.6 res_msgr.dll / AVI 461','first frame');(D/'recovery.json').write_text(json.dumps({'sources':sources,'files':files},indent=2)+'\n');print(len(files),'recovered assets,',sum(v['size'] for v in files.values()),'bytes')
