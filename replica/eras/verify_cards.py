"""Check all decoded GIF frames and native SVG/rig layers against the live master. No network."""
from pathlib import Path as P
from PIL import Image as I,ImageChops as H,ImageDraw as D
from lxml import etree as E
import json,zipfile,hashlib,subprocess,tempfile,os,numpy as np
os.chdir(P(__file__).resolve().parents[2])
src=P('replica/polish/choreography.js').read_text().replace('/*ROOM_SET*/null',P('replica/polish/set.json').read_text())+'\nconsole.log(JSON.stringify(Array.from({length:4},(_,m)=>Array.from({length:49},(_,i)=>DanceStudio.frame(m,4*i/48)))));';ds=json.loads(subprocess.check_output(['node'],input=src.encode()));z=zipfile.ZipFile(os.environ.get('YM_CARD_ZIP','Peach-and-Goma-Dance-Cards.zip'));ls=sorted(P('Dance Cards').glob('*.gif'));proof=I.new('RGB',(600*2,350*2),'#f2ede5');d=D.Draw(proof);ns={'s':'http://www.w3.org/2000/svg'};root=E.parse('Peach-and-Goma-Music-Room.svg');print('SMIL spindle',root.xpath('//*[@data-rig="disc-turn"]/s:animateTransform/@to',namespaces=ns));
for k,ss in enumerate(ds):
 assert ss[0]==ss[-1],(k,[n for n in ss[0] if ss[0][n]!=ss[-1][n]]);assert len({s['disc-turn']['transform'] for s in ss[:-1]})==48
 for a in ss:assert a['g-front']==a['g-root'] and a['p-front']==a['p-root']
names=['checkerboard-two-step','moonbeam-hops','one-pair-of-earphones','pat-a-cake'];assert len(ls)==9
for j,f in enumerate([p for p in ls if p.stem in names]):
 a=I.open(f);assert z.read(f.name)==f.read_bytes();loop=a.info['loop'];delays=[];spins=[];outside=[]
 for i in range(a.n_frames):
  a.seek(i);delays.append(a.info['duration']);v=a.convert('RGB');spins.append(hashlib.md5(v.crop((295,252,321,266)).tobytes()).hexdigest());outside.append(np.array(v.crop((299,285,328,291))))
 a.seek([18,7,5,0][j]);x=(j%2)*600;y=(j//2)*350;proof.paste(a.convert('RGB'),(x,y));d.text((x+12,y+314),f.stem,fill='#443947');print(f.name,a.n_frames,sum(delays),loop,'rotor unique',len(set(spins)),'panel mean drift',round(np.abs(np.stack(outside).astype(float)-outside[0]).mean(),2));assert all(np.array_equal(patch,outside[0]) for patch in outside),f.name;assert len(set(spins))==48 and a.n_frames==48 and sum(delays)==1730 and loop==0
proof.thumbnail((1000,583));proof.save(P(tempfile.gettempdir())/'era-cardproof.jpg',quality=94)

new={};slugs=['strawberry-short-stack','paper-plane-post','the-firefly-jar'];parts=['parcel','parcel','bug0'];script=P('replica/polish/choreography.js').read_text().replace('/*ROOM_SET*/null',P('replica/polish/set.json').read_text())+'\nconsole.log(JSON.stringify([4,5,6].map(m=>Array.from({length:80},(_,i)=>DanceStudio.frame(m,8*i/80)))));';q=json.loads(subprocess.check_output(['node'],input=script.encode()));
for j,id in enumerate(slugs):
 f=P('Dance Cards')/(id+'.gif');a=I.open(f);assert a.size==(600,306) and a.n_frames==80 and a.info['loop']==0;assert z.read(f.name)==f.read_bytes();delay=0;frames=set();ph=q[j];transforms=set()
 for i in range(80):
  a.seek(i);delay+=a.info['duration'];frames.add(hashlib.sha256(a.convert('RGB').tobytes()).hexdigest());assert ph[i]['g-front']==ph[i]['g-root'] and ph[i]['p-front']==ph[i]['p-root'];transforms.add(ph[i][parts[j]]['transform'])
 assert len(frames)==80 and len(transforms)>70 and delay==3460;(new)[id]={'frames':80,'uniqueDecodedImages':len(frames),'movingProp':parts[j],'distinctPropTransforms':len(transforms),'loopMs':delay,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()};print('PASS eight-beat prop choreography:',id,len(transforms),'poses')
src=P('replica/polish/game-night.js').read_text()+'\n'+P('replica/polish/choreography.js').read_text().replace('/*ROOM_SET*/null',P('replica/polish/set.json').read_text())+'\nconsole.log(JSON.stringify([7,8].map(m=>Array.from({length:225},(_,i)=>DanceStudio.frame(m,32*i/224)))));';games=json.loads(subprocess.check_output(['node'],input=src.encode()))
for j,(slug,hero,prop) in enumerate([('green-hill-after-school','runner','ring0'),('one-more-crate','bandicoot','box')]):
 f=P('Dance Cards')/(slug+'.gif');a=I.open(f);assert a.n_frames==224 and a.size==(600,306) and a.info['loop']==0 and z.read(f.name)==f.read_bytes();images=set();delay=0
 for i in range(a.n_frames):a.seek(i);images.add(hashlib.sha256(a.convert('RGB').tobytes()).hexdigest());delay+=a.info['duration']
 q=games[j];different=lambda k,attr='transform':len({v[k][attr] for v in q[:-1]});assert delay==13820 and len(images)==224 and q[0]==q[-1]
 assert all(x['g-front']==x['g-root'] and x['p-front']==x['p-root'] for x in q)
 for k in ('p','g'):
  assert different('cord-'+k,'d')>85 and different('pad-'+k)>85 and different('thumb-'+k)>=4 and different(k+'-head')>75
 if j:
  assert different('bandicoot')>195 and different('facet40','d')>70 and len([k for k in q[0] if k.startswith('facet')])>180 and different('boulder')>150 and different('splint3')>10
 else:
  assert different('runner')>95 and different('land')>180 and different('ring0')>180 and all(any(v['sr'+str(i)]['opacity'] for v in q) for i in range(4)) and all(any(v['sw'+str(i)]['opacity'] for v in q) for i in range(6))
 new[slug]={'frames':224,'uniqueDecodedImages':len(images),'movingProp':prop,'loopMs':delay,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()};print('PASS 32-beat game night:',slug,len(images),'different frames; controllers, cables and hero move')
P('replica/references/studio/dance-cards.json').write_text(json.dumps(new,indent=2)+'\n')
