"""Sample every opaque source-pad pixel against the torso and animated head silhouettes in the
same 224 poses used to generate each GIF. A controller rests OVER the lap, never over
the face. Check geometry, paint order and cable sockets, not a gap between torso and pad.
"""
from pathlib import Path as P
from PIL import Image as I
from lxml import etree as E
import hashlib,io,os,subprocess,re,json,math,zipfile,numpy as np
D=P(__file__).resolve().parent;root=D.parents[1];A=D.parent/'assets/shell';g={'__file__':str(D.parent/'polish/master_cards.py')};exec(P(g['__file__']).read_text().split('preview=')[0],g);ns=g['ns'];readnums=lambda s:[float(f) for f in re.findall(r'-?\d*\.?\d+',s)];h=lambda b:hashlib.sha256(b).hexdigest();dest=P(os.environ.get('YM_GRIP_PROOF',D.parent/'references/poweron'));dest.mkdir(exist_ok=True,parents=True);facts={}
def transform(u,x,y,inv=False):
 k=readnums(u);a,b,de,sc=(*k,1) if len(k)==3 else k;sn,cs=math.sin(math.radians(de)),math.cos(math.radians(de));
 if inv:x=(x-a)/sc;y=(y-b)/sc;return cs*x+sn*y,-sn*x+cs*y
 return a+sc*(cs*x-sn*y),b+sc*(sn*x+cs*y)
def mask(d):
 # One isolated path, including half the black outline width; 5 samples per stage pixel.
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="700" height="570" viewBox="-70 -80 140 114"><path d="{d}" fill="white" stroke="white" stroke-width="2.2"/></svg>'.encode();W,H=700,570;handle=g['handle'](s,len(s),None);surface=g['cs'](1,W,H);c=g['cc'](surface);assert g['render'](handle,c,g['ct'].byref(g['Rect'](0,0,W,H)),None);raw=g['ct'].string_at(g['cp'](surface),W*H*4);arr=np.frombuffer(raw,'uint8').reshape((H,W,4))[:,:,0]>127;g['cd'](c);g['sd'](surface);g['release'](handle);return arr
def hit(m,x,y):
 X=((x+70)*5).astype('int');Y=((y+80)*5).astype('int');i=(X>=0)&(X<700)&(Y>=0)&(Y<570);return int(m[Y[i],X[i]].sum())
for num in [7,8]:
 card=g['data'][num];dom=E.fromstring(card['svg'].encode());nodes=g['attrs'](dom);im=I.open(A/('pad-genesis.png' if num==7 else 'pad-playstation.png')).convert('RGBA');Y,X=np.where(np.asarray(im)[:,:,3]>=128);u=(X+.5)/im.width*46-23;v=(Y+.5)/im.height*24.6-11.8;rd={}
 for i,k in enumerate(['g','p']):
  torso=nodes.get(k+'-back');body=mask((torso.find(ns+'path') if torso is not None else nodes[k+'-root'].find(ns+'g').find(ns+'path')).get('d'));head=mask(nodes[k+'-head'].find(ns+'path').get('d'));mx=mhead=0;minlap=1.;allnodes=list(dom.iter());assert allnodes.index(nodes[k+'-head'])<allnodes.index(nodes[k+'-front'])<allnodes.index(nodes['pad-'+k]);enderr=0;d=-1 if i else 1
  for phase in card['phases']:
   pt=phase['pad-'+k]['transform'];cx,cy=transform(pt,u,v);x,y=transform(phase[k+'-root']['transform'],cx,cy,True);x*=d
   overlap=hit(body,x,y);mx=max(mx,overlap);minlap=min(minlap,overlap/len(X));hx,hy=transform(phase[k+'-head']['transform'],x,y,True);mhead=max(mhead,hit(head,hx,hy));cord=readnums(phase['cord-'+k]['d']);a,b=transform(pt,-.6,-13.6);enderr=max(enderr,math.hypot(cord[0]-a,cord[1]-b));assert cord[-2:]==(([[321.9,251.1],[339,252]] if num==7 else [[303.3,248.7],[331.0,246.7]])[i]);
  rd[k]={'opaquePadSamplesPerPose':int(len(X)),'minimumFractionOfPadRestingOverLap':round(minlap,4),'padDrawnInFrontOfTorso':True,'maxHeadCrossings':mhead,'largestCordOriginErrorInStagePixels':round(enderr,4)};assert minlap>.70 and mhead==0 and enderr<.12,rd
 facts[card['slug']]={'poses':len(card['phases']),'cats':rd};print('PASS',card['slug'],rd)
(dest/'grips.json').write_text(json.dumps(facts,indent=2)+'\n')
if os.getenv('YM_PREVIOUS_CARDS'):
 with zipfile.ZipFile(os.environ['YM_PREVIOUS_CARDS']) as a:before={k:h(a.read(k)) for k in a.namelist()}
 with zipfile.ZipFile(os.environ['YM_CARD_ZIP']) as a:after={k:h(a.read(k)) for k in a.namelist()}
 assert len(after)==len(before)==9 and sum(v==before[k] for k,v in after.items())==7 and all(h((root/'Dance Cards'/k).read_bytes())==v for k,v in after.items());(dest/'cards.json').write_text(json.dumps({'previous':os.environ.get('YM_PRIOR_NAME','Aquarium and Arcade'),'old':before,'current':after},indent=2)+'\n');print('PASS two changed, seven bit-identical; ZIP and workspace GIFs match')
