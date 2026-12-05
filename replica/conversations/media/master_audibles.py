"""Offline static media conversion. FFDec renders display lists, not a Flash player. No SWF is executed.
Usage: master_audibles.py WORK prepare|render|encode. WORK contains the two ZIPs and ffdec/ffdec.jar.
Requires FFmpeg (or imageio-ffmpeg), numpy, Pillow, Playwright only for the separate browser verification.
"""
from pathlib import Path as P
from collections import defaultdict,Counter
import zipfile,zlib,struct as S,math,hashlib,sys,json,re,subprocess as SP,shutil,io,wave,os
import numpy as np
from PIL import Image as I
D=P(sys.argv[1]);HERE=P(__file__).resolve().parent;A=HERE.parents[1]/'assets/audibles';A.mkdir(parents=True,exist_ok=True);SOURCES=D/'movies';SOURCES.mkdir(exist_ok=True);FP=[('Audibles.zip','da6157ea939fb3c214d604a5cef7fcc496510290139a9d6c3ca6cbcef3baca5c'),('audibles.zip','11b161d619b139b7d5db2895b7507c2f57efe33c81a55b87cdc0c759690203a7')];sha=lambda b:hashlib.sha256(b).hexdigest()
def swf(b):
 data=zlib.decompressobj().decompress(b[8:]) if b[:3]==b'CWS' else b[8:];assert b[:3] in [b'CWS',b'FWS'];o=math.ceil((5+4*(data[0]>>3))/8);fps,n=S.unpack_from('<HH',data,o);return data,o,fps/256,n
def tags(b,n=0):
 while n+2<=len(b):
  h,=S.unpack_from('<H',b,n);n+=2;k=h>>6;sz=h&63
  if sz==63:
   if n+4>len(b):break
   sz,=S.unpack_from('<I',b,n);n+=4
  if n+sz>len(b):break
  yield k,b[n:n+sz],n+sz;n+=sz
  if k==0:break

def prepare():
 items={};ids={};hashes={}
 for fname,expected in FP:
  b=(D/fname).read_bytes();hashes[fname]=sha(b);assert not expected or expected==sha(b);z=zipfile.ZipFile(io.BytesIO(b))
  for path in z.namelist():
   if not path.endswith('.swf'):continue
   raw=z.read(path);id=P(path).stem;assert re.fullmatch(r'base\.[A-Za-z0-9_.-]+',id);digest=sha(raw);key=digest[:16];data,o,fps,n=swf(raw);ls=list(tags(data,o+4));frames=[end for t,v,end in ls if t==1];actual=len(frames);assert actual and actual<=n
   if key not in items:
    clean=data[:o+2]+S.pack('<H',actual)+data[o+4:frames[-1]]+b'\x00\x00';(SOURCES/(key+'.swf')).write_bytes(b'FWS'+raw[3:4]+S.pack('<I',len(clean)+8)+clean);items[key]={'sha256':digest,'frames':actual,'declared':n,'fps':fps,'ids':[],'sources':[]}
   if id not in items[key]['ids']:items[key]['ids'].append(id)
   items[key]['sources'].append([fname,path]);ids[id]=key
 (D/'source.json').write_text(json.dumps(items));print('Media:',len(ids),'original IDs;',len(items),'distinct files;',sum(x['frames']<x['declared'] for x in items.values()),'truncated inputs. ZIP SHA256',hashes,flush=True)
def render():
 cmd=['java','-XX:ActiveProcessorCount=2','-Xmx442m','-Djava.awt.headless=true','-jar',str(D/'ffdec/ffdec.jar'),'-zoom','2','-format','frame:png,script:as','-export','frame,script',str(D/'render'),str(SOURCES)];log=D/'render.log'
 with log.open('w') as f:SP.run(cmd,stdout=f,stderr=SP.STDOUT,check=True)
 print('Vector frames and captions exported',len(list((D/'render').glob('*/frames/*.png'))),flush=True)
if __name__=='__main__' and sys.argv[2]=='prepare':prepare()
if __name__=='__main__' and sys.argv[2]=='render':render()
# Render sound at 44.1 kHz stereo. Place event sounds at their actual frame, including sounds
# launched by nested sprites. Read only visual placements/audio metadata, never ActionScript.
HZ=44100
u16=lambda b,i=0:S.unpack_from('<H',b,i)[0];u32=lambda b,i=0:S.unpack_from('<I',b,i)[0]
def encbin():
 if shutil.which('ffmpeg'):return shutil.which('ffmpeg')
 import imageio_ffmpeg;return imageio_ffmpeg.get_ffmpeg_exe()
def rawmp3(b,sr):
 d=SP.run([encbin(),'-hide_banner','-loglevel','error','-f','mp3','-i','pipe:0','-f','f32le','-ar',str(sr),'-ac','2','pipe:1'],input=b,stdout=SP.PIPE,stderr=SP.PIPE,check=True);return np.frombuffer(d.stdout,dtype='<f4').reshape(-1,2)
def resamp(x,sr):
 if sr==HZ:return x
 n=round(len(x)*HZ/sr);at=np.arange(n)*sr/HZ;return np.stack([np.interp(at,np.arange(len(x)),x[:,ch]) for ch in range(2)],axis=1)
def audio(raw):
 data,o,fps,fr=swf(raw);defs={};timelines={};blocks={};rates=[5512,11025,22050,44100];events=[]
 def read(tid,ls):
  timeline=[];ops=[];stream=[];rate=22050
  for typ,v,_ in ls:
   if typ==39:read(u16(v),tags(v,4))
   elif typ==14:
    id=u16(v);assert v[2]>>4==2;sr=rates[v[2]>>2&3];seek=S.unpack_from('<h',v,7)[0];q=rawmp3(v[9:],sr);q=q[seek:] if seek>=0 else np.pad(q,((-seek,0),(0,0)));defs[id]=resamp(q[:u32(v,3)],sr)
   elif typ in (18,45):rate=rates[(v[1]>>2)&3]
   elif typ==19:stream.append((len(timeline),v))
   elif typ==15:ops.append(('sound',u16(v),v[2:]))
   elif typ==26 and v[0]&2:ops.append(('place',u16(v,1),u16(v,3)))
   elif typ==28:ops.append(('remove',u16(v)))
   elif typ==1:timeline.append(ops);ops=[]
  timelines[tid]=timeline
  if stream:blocks[tid]=(rate,stream)
 read(0,tags(data,o+4));mix=np.zeros((round(fr/fps*HZ),2));assert set(blocks).issubset({0});evcount=0
 def add(seg,at):
  if at<0:seg=seg[-at:];at=0
  if at<len(mix):
   n=min(len(seg),len(mix)-at);mix[at:at+n]+=seg[:n]
 for sr,rows in blocks.values():
  # Empty blocks supply no MP3 data. Fit each contiguous timeline run to the block seek targets;
  # this avoids guessing the Flash encoder delay and preserves intentional leading silence.
  runs=[]
  for frame,v in rows:
   if not runs or runs[-1][-1][0]+1!=frame:runs.append([])
   runs[-1].append((frame,v))
  for run in runs:
   raw=b''.join(v[4:] for _,v in run);offsets=[];count=0;start=run[0][0]
   if not raw:continue
   for frame,v in run:
    if len(v)>4:sz,seek=S.unpack_from('<Hh',v);offsets.append(count+seek-(frame-start)*sr/fps);count+=sz
   samples=rawmp3(raw,sr);shift=round(float(np.median(offsets)));seg=resamp(samples,sr);add(seg[:max(0,round(((run[-1][0]-start+1)/fps+shift/sr)*HZ))],round((start/fps-shift/sr)*HZ))
 def tick(node,frame,level=0):
  assert level<32;id,k,layers=node;seq=timelines[id];
  if not seq:return
  for op in seq[k%len(seq)]:
   if op[0]=='place':
    layers.pop(op[1],None)
    if op[2] in timelines:layers[op[1]]=[op[2],0,{}]
   elif op[0]=='remove':layers.pop(op[1],None)
   else:events.append((frame,op[1],op[2]))
  for child in list(layers.values()):tick(child,frame,level+1)
  node[1]+=1
 node=[0,0,{}]
 for f in range(fr):tick(node,f)
 for frame,id,info in events:
  bits=info[0];idx=1;lo=0;hi=len(defs[id]);repeat=1
  if bits&1:lo=u32(info,idx);idx+=4
  if bits&2:hi=u32(info,idx);idx+=4
  if bits&4:repeat=u16(info,idx);idx+=2
  seg=defs[id].copy()
  if bits&8:
   n=info[idx];idx+=1;env=np.array([S.unpack_from('<IHH',info,idx+j*8) for j in range(n)]);
   if n:
    for ch in [0,1]:seg[:,ch]*=np.interp(np.arange(len(seg)),env[:,0],env[:,ch+1]/32768.)
  seg=seg[lo:hi];at=round(frame/fps*HZ)
  if bits&32:continue
  for _ in range(min(64,max(1,repeat))):
   if at>=len(mix):break
   add(seg,at);at+=len(seg)
  evcount+=1
 peak=float(abs(mix).max());assert peak>.001,('No source sound',evcount,len(blocks));mix*=min(1,.978/peak);return np.rint(mix*32767).astype('<i2'),peak,evcount

def encode():
 import ast
 js=json.loads((D/'source.json').read_text());entries=[];report=[];word={'hello':'Hellos','hellos':'Hellos','htf':'Happy Tree Friends','ncaa':'College Basketball','fifa':'FIFA','flirts':'Flirts','smiley':'Smileys','work':'Work','goodbyes':'Goodbyes','taunts':'Taunts','ar':'Argentina','avatar01':'Avatars','12days':'12 Days','siedler5':'The Settlers','twtornado':'Taiwan Tornado','vietnam4':'Vietnam'}
 for idx,(k,row) in enumerate(js.items()):
  out=D/'render'/(k+'.swf');f=out/'frames';frames=row['frames'];fps=row['fps'];assert len(list(f.glob('*.png')))==frames,(k,frames);png=I.open(f/'1.png').convert('RGBA');png.save(A/(k+'.webp'),lossless=True);photos=[I.open(f/(str(i)+'.png')).convert('RGB') for i in {1,frames,max(2,frames//4),max(2,frames//2),max(2,frames*3//4)}];distinct=len({x.tobytes() for x in photos});assert distinct>1,(row['ids'],'no motion');mx,peak,ne=audio((SOURCES/(k+'.swf')).read_bytes());w=D/'current.wav'
  with wave.open(str(w),'wb') as wav:wav.setparams((2,2,HZ,0,'NONE',''));wav.writeframes(mx.tobytes())
  vid=A/(k+'.webm');cmd=[encbin(),'-y','-hide_banner','-loglevel','error','-framerate',str(fps),'-start_number','1','-i',str(f/'%d.png'),'-i',str(w),'-map','0:v','-map','1:a','-c:v','libvpx-vp9','-b:v','0','-crf','22','-threads','2','-cpu-used','6','-pix_fmt','yuv420p','-c:a','libopus','-b:a','64k',str(vid)];SP.run(cmd,check=True)
  # Independently unpack BOTH streams from the finished WebM. Test moving frames, decoded
  # frame count, duration, and waveform correlation against the assembled original audio.
  pcm=SP.run([encbin(),'-loglevel','error','-i',str(vid),'-map','0:a:0','-ac','2','-ar',str(HZ),'-f','s16le','pipe:1'],check=True,stdout=SP.PIPE).stdout;outm=np.frombuffer(pcm,'<i2').reshape(-1,2);n=min(len(mx),len(outm));assert abs(len(mx)-len(outm))<400;corr,lag=max((float(np.corrcoef(mx[16:n-16:11].ravel(),outm[16+j:n-16+j:11].ravel())[0,1]),j) for j in range(-8,9));assert corr>.85,(row['ids'],corr);framemd5=SP.run([encbin(),'-loglevel','error','-i',str(vid),'-map','0:v:0','-an','-f','framemd5','pipe:1'],check=True,stdout=SP.PIPE,text=True).stdout;fl=[v for v in framemd5.splitlines() if v and not v.startswith('#')];mv=len({v.rsplit(',',1)[1].strip() for v in fl});assert len(fl)==frames and mv>=2
  caption='';
  for path in sorted(out.rglob('*.as')):
   hit=re.search(r'\bcaption\s*=\s*("(?:[^"\\]|\\.)*")',path.read_text(encoding='utf8',errors='replace'))
   if hit:
    caption=ast.literal_eval(hit[1]);break
  for id in row['ids']:
   _,loc,category,name=id.split('.',3);entries.append({'id':id,'key':k,'set':word.get(category,category.replace('_',' ').title()),'locale':loc.upper(),'caption':caption or name.replace('_',' '),'duration':round(frames/fps,3),'partial':frames!=row['declared']})
  report.append({**row,'key':k,'webmSHA256':sha(vid.read_bytes()),'bytes':vid.stat().st_size,'decodedFrames':len(fl),'uniqueFrames':mv,'audioPeak':round(peak,4),'audioCorrelation':round(corr,5),'alignmentSamples':lag,'eventSounds':ne,'embeddedCaption':bool(caption)});
  if (idx+1)%20==0:print('Converted and decoded both streams:',idx+1,flush=True)
 (HERE/'audibles.json').write_text(json.dumps(entries,separators=(',',':'),ensure_ascii=False));(HERE/'audible-verification.json').write_text(json.dumps(report,separators=(',',':'),ensure_ascii=False));print('PASS',len(entries),'Audible IDs',len(report),'WebMs;',sum(v['decodedFrames'] for v in report),'decoded frames; minimum audio correlation',min(v['audioCorrelation'] for v in report),'bytes',sum(v['bytes'] for v in report),flush=True)
if __name__=='__main__' and sys.argv[2]=='encode':encode()
