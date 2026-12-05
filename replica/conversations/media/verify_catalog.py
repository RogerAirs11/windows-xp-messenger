"""Independent file/atlas/pack audit. Optional: give the extracted installer directory and the two-ZIP cache."""
import os
from pathlib import Path as P
import sys,io,re,base64,json,zipfile,hashlib
from PIL import Image as I
H=P(__file__).resolve().parent;G=H.parent;A=G.parent/'assets';root=G.parents[1];R=G.parent/'references/conversations'; get=lambda p:json.loads(p.read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
originals=P(sys.argv[1]) if len(sys.argv)>1 else None;cache=P(sys.argv[2]).expanduser() if len(sys.argv)>2 else None
installed=get(H/'face-verification.json');faces=get(G/'layout.json')['faces'];results={'installed':{},'audibles':{},'unicode':{},'packs':{}}
for n,num,animated,folder in [(5,64,31,'five'),(8,88,81,'eight'),(11,117,110,'eleven')]:
 catalog=faces[str(n)];facts=installed[str(n)]['verifiedGIFs'];ls=list((A/'im').glob(f'{n}-emo*-orig.gif'));assert num==len(catalog)==len(ls)==len(facts);motion=0;aliases={}
 if originals:
  directory=originals/(folder+'-named/%MAINDIR%/Media')/('smileys' if n==5 else 'Smileys');assert {int(p.stem) for p in directory.glob('*.gif')}=={r[2] for r in catalog}
 for (name,code,idx,w,h,m,ss),(orig,frames,digest) in zip(catalog,facts):
  key=f'{n}-emo{idx}';data=(A/'im'/(key+'-orig.gif')).read_bytes();a=I.open(io.BytesIO(data));assert orig==idx and sha(data)==digest and a.n_frames==frames and a.size==(w,h) and m==(frames>1);motion+=m
  assert I.open(A/'im'/(key+'.png')).convert('RGBA').tobytes()==a.convert('RGBA').tobytes()
  if originals:assert (directory/f'{idx}.gif').read_bytes()==data
  for sc in ss:assert aliases.setdefault(sc.casefold(),idx)==idx
 assert motion==animated;results['installed'][str(n)]={'files':num,'animated':motion,'static':num-motion,'distinctCasefoldedShortcuts':len(aliases)}
for row,ref in zip(faces['web'],get(H/'web-sources.json')):
 f=A/'im'/f'web-emo{row[2]}-orig.gif';assert sha(f.read_bytes())==ref['sha256'] and I.open(f).n_frames==ref['frames']
results['webExtras']={'total':2,'animated':1,'countedAsInstalled':False};print('PASS byte-identical Yahoo GIFs and first frames:',results['installed'], flush=True)
u=get(H/'emoji.json');pack=I.open(A/'emoji-atlas.webp').convert('RGBA');assert (u['cols']*24,u['rows']*24)==pack.size;seen=set();cells=[]
for seq,n,g,slot in u['items']:
 assert seq not in seen;seen.add(seq);assert 0<=g<len(u['groups']);cells.append(slot);x=slot%u['cols']*24;y=slot//u['cols']*24;assert pack.crop((x,y,x+24,y+24)).getchannel('A').getbbox()
assert len(seen)==len(set(cells))==3944
if cache:
 seqs={''.join(chr(int(c,16)) for c in l.split(';')[0].split()) for l in (cache/'u17.txt').read_text().splitlines() if re.match(r'^[A-F0-9 ]+; fully-qualified',l)};assert seen==seqs
results['unicode']={'standard':u['version'],'fullyQualified':len(seen),'nonemptyTiles':len(set(cells)),'atlasDimensions':pack.size,'atlasSHA256':sha((A/'emoji-atlas.webp').read_bytes())};print('PASS decoded atlas, official fully-qualified set and every tile:',len(seen),flush=True)
lib=get(H/'audibles.json');records=get(H/'audible-verification.json');d={r['key']:r for r in records};lookup={e['id']:e['key'] for e in lib};assert len(lib)==len(lookup)==147 and len(d)==146 and set(lookup.values())==set(d);assert {p.stem for p in (A/'audibles').glob('*.webm')}==set(d)=={p.stem for p in (A/'audibles').glob('*.webp')};zinfo={};arch={}
if cache:
 for f,expected in [('Audibles.zip','da6157ea939fb3c214d604a5cef7fcc496510290139a9d6c3ca6cbcef3baca5c'),('audibles.zip','11b161d619b139b7d5db2895b7507c2f57efe33c81a55b87cdc0c759690203a7')]:
  b=(cache/f).read_bytes();assert sha(b)==expected;z=zipfile.ZipFile(io.BytesIO(b));swfs=[p for p in z.namelist() if p.lower().endswith('.swf')];zinfo[f]={'sha256':expected,'moviesInZip':len(swfs)}
  for path in swfs:
   digest=sha(z.read(path));ident=P(path).stem;k=lookup[ident];assert d[k]['sha256']==digest and [f,path] in d[k]['sources'];arch[ident]=k
 assert lookup==arch
bytesByKey={}
for k,r in d.items():
 b=(A/'audibles'/(k+'.webm')).read_bytes();assert b[:4]==bytes.fromhex('1a45dfa3') and len(b)==r['bytes'] and sha(b)==r['webmSHA256'];assert b'V_VP9' in b and b'A_OPUS' in b;assert r['decodedFrames']==r['frames'] and r['uniqueFrames']>1 and r['audioPeak']>0 and r['audioCorrelation']>.98;assert I.open(A/'audibles'/(k+'.webp')).convert('RGBA').getbbox();bytesByKey[k]=r['webmSHA256']
partial={e['id']:[d[e['key']]['frames'],d[e['key']]['declared']] for e in lib if e['partial']};assert len(partial)==2
results['audibles']={'sourceArchives':zinfo,'catalogIDs':len(lib),'uniqueMovies':len(records),'localeCodes':sorted({e['locale'] for e in lib}),'localeCollectionPairs':len({(e['locale'],e['set']) for e in lib}),'declaredPartial':partial,'movieBytes':sum(r['bytes'] for r in records),'decodedFrames':sum(r['decodedFrames'] for r in records),'minimumAudioCorrelation':min(r['audioCorrelation'] for r in records)};print('PASS complete recovered catalog, source hashes, original conversion reports and final media hashes',flush=True)
for path in ['index.html','versions/researched.html']:
 s=(P(os.environ.get('YM_STANDALONE',root/path)) if path=='versions/researched.html' else root/path).read_bytes();movies=re.findall(rb'<script type="application/octet-stream" id="media-([0-9a-f]{16})">([A-Za-z0-9+/=]+)</script>',s);assert len(movies)==146 and {k.decode():sha(base64.b64decode(v,validate=True)) for k,v in movies}==bytesByKey
 files=json.loads(re.search(rb'<script type="application/json" id="xp-assets">(.+?)</script>',s,re.S)[1]);vals=set(files.values());assert all('data:image/gif;base64,'+base64.b64encode(f.read_bytes()).decode() in vals for f in (A/'im').glob('*-emo*-orig.gif'));assert all('data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() in vals for f in list((A/'audibles').glob('*.webp'))+[A/'emoji-atlas.webp']);results['packs'][path]={'sha256':sha(s),'bytes':len(s),'inertMovieBlocks':len(movies)}
assert sha((root/'versions/from-memory.html').read_bytes())=='ea180f352de6fcb6ca0262fc70e9294778e4c3cec640997727c535762056a7c2';(R/'media-inventory.json').write_text(json.dumps(results,indent=2));print('PASS both HTML files contain every media payload; frozen first edition unchanged')
