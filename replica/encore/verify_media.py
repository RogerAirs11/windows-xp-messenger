"""Independently audit the final packed additions. Optional: compare to locally held original binaries/cabinets."""
from pathlib import Path as P
from PIL import Image as I
import os,sys,re,base64,json,hashlib,wave
from io import BytesIO
D=P(__file__).resolve().parent;R=D.parents[1];A=D.parent/'assets/encore';src=json.loads((D/'recovery.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();desk=P(os.environ['YM_STANDALONE']);sha_files={f.name:sha(f.read_bytes()) for f in A.iterdir()};assert set(sha_files)==set(src['files']);assert all(src['files'][k]['sha256']==v for k,v in sha_files.items());assert 'fishtank.imv' in src['sources']['fishtank']['members'] and len(src['sources']['fishtank']['members'])==15 and not any(f.lower().endswith(('.wav','.mp3','.au','.ogg')) for f in src['sources']['fishtank']['members']);sounds={}
for n in (5,8,11):
 for k in ('on','off','im','buzz'):
  f=A/f'snd-{n}-{k}.wav';
  with wave.open(str(f)) as w:sounds[f.stem]=[w.getframerate(),w.getnchannels(),w.getsampwidth()*8,w.getnframes()]
for ev in ['on','off','im','buzz']:assert sha_files[f'snd-8-{ev}.wav']==sha_files[f'snd-11-{ev}.wav']
assert sha_files['snd-8-buzz.wav']=='a0abfeea17c8cacbb156b35d398ab803d2b62fa560f8af4b9e2adb6419681802' and sha_files['snd-5-buzz.wav']=='3ff7dc1e91774306357f3d4037d89e0d98fda1cc960316f58bc9a749cc71975a';
if len(sys.argv)>1:
 W=P(sys.argv[1]);
 for n,version,k,name in [(n,{5:'five',8:'eight',11:'eleven'}[n],e,old if n<11 else new) for n in (5,8,11) for e,old,new in [('on','knock','online'),('off','door','offline'),('im','chimeup','message'),('buzz','doorbell','buzz')]]:
  assert (A/f'snd-{n}-{k}.wav').read_bytes()==(W/(version+'-named')/'%MAINDIR%/Media'/(name+'.wav')).read_bytes()
 assert sha((W/'eight-named/%MAINDIR%/Media/misc/login.swf').read_bytes())==sha((W/'eleven-named/%MAINDIR%/login.swf').read_bytes())==src['sources']['base']['sha256']
phases={}
for f in A.glob('login-*.webp'):
 im=I.open(f);assert im.n_frames>1;d=0;fs=set();
 for i in range(im.n_frames):im.seek(i);fs.add(sha(im.convert('RGBA').tobytes()));d+=im.info['duration']
 expected={'5-connecting':(2,333),'asleep':(48,3958),'connecting':(59,2500),'awaking':(45,1917),'connected':(38,1750)};assert (len(fs),d)==expected['5-connecting' if f.stem=='login-5-connecting' else f.stem.split('-')[-1]],f;phases[f.stem]={'distinct':len(fs),'ms':d,'size':im.size};
for p in [desk,R/'index.html']:
 raw=p.read_bytes();art=json.loads(re.search(rb'<script type="application/json" id="xp-assets">(.+?)</script>',raw,re.S)[1]);stored=re.search(rb'<script type="application/json" id="stored-desktops">(.+?)</script>',raw,re.S);code=json.loads(stored[1])['2'].encode() if stored else raw;aliases=json.loads(re.search(rb'for\(const \[key,src\] of Object.entries\((\{.*?\})\)\)RFILES\[key\]=RFILES\[src\]',code)[1]);art.update({k:art[v] for k,v in aliases.items()});assert all(sha(base64.b64decode(art['x-'+P(k).stem].split(',',1)[1]))==v for k,v in sha_files.items());del art,raw,code,stored
j={'standalone':sha(desk.read_bytes()),'combined':sha((R/'index.html').read_bytes()),'verifiedFiles':len(sha_files),'soundsRateChannelsBitsFrames':sounds,'originalPresenceAndDing0811Match':True,'originalSourceComparisons':len(sys.argv)>1,'login':phases};(R/'replica/references/encore/packed-media.json').write_text(json.dumps(j,indent=2)+'\n');print('PASS',len(sha_files),'packed inert additions, cloned 8→11 recordings and timed login states verified')
