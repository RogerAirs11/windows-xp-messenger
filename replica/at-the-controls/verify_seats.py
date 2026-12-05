"""Check short paws against photographed grips, the grounded rump and independent input motion.\nOptionally supply the trusted previous game-night.js to compare CRT animation poses."""
from pathlib import Path as P
import os,math,json,re,hashlib,subprocess,zipfile,sys
from PIL import Image
import numpy as np
root=P(__file__).resolve().parents[2];proof=P(os.getenv('YM_GRIP_PROOF',root/'replica/references/at-the-controls'));proof.mkdir(exist_ok=True,parents=True);master=root/'replica/polish/game-night.js';slugs=['green-hill-after-school','one-more-crate'];end="\nconsole.log(JSON.stringify([7,8].map(m=>Array.from({length:225},(_,i)=>ArcadeRoom.frame(m,32*i/224)))));";phase=lambda p:json.loads(subprocess.check_output(['node'],input=(p.read_text()+end).encode()));old=phase(P(sys.argv[1])) if len(sys.argv)>1 else None;new=phase(master);nums=lambda s:[float(x) for x in re.findall(r'-?[\d]*\.?\d+',s)];res={}
def parts(s):return [(k,np.array(nums(v)).reshape(-1,2)) for k,v in re.findall(r'([MLQCZ])([^MLQCZ]*)',s)]
for j,slug in enumerate(slugs):
 n=new[j];p=old[j] if old else None;game=[k for k in n[0] if not any(k.startswith(pre) for pre in ['arm','fararm','g-','p-','pad-','cord-','wire-shadow-','thumb-','steer-'])];assert len(game)>50 and (p is None or all(v[k]==b[k] for v,b in zip(n,p) for k in game));assert n[-1]==n[0];q={}
 for i,k in enumerate(['g','p']):
  d=1-2*i;errors=[];paw_spans=[];hand_transform_counts=[]
  for f in n[:-1]:
   x,y,_,z0=nums(f[k+'-root']['transform']);px,py,ang,sz=nums(f['pad-'+k]['transform']);ang=math.radians(ang);ca,sa=math.cos(ang),math.sin(ang);world=lambda v:np.array([x+z0*d*v[0],y+z0*v[1]])
   for side in [-1,1]:
    # Each open cuff finishes precisely behind the corresponding pad-edge mitten.
    # Unlike the older elbow linkage, the arms originate on opposite sides of the body.
    stroke=parts(f[k+'-sleeve'+str(side)]['d']);A=stroke[0][1][0];top=stroke[1][1][-1];bottom=stroke[2][1][0];W=(top+[0,3.6]+bottom- [side*.3,3.85])/2;u,v=d*side*21.2,1.7;target=np.array([px+sz*(u*ca-v*sa),py+sz*(u*sa+v*ca)]);errors.append(np.linalg.norm(world(W)-target));paw_spans.append(np.linalg.norm(W-A));assert A[0]*side>17 and W[1]>A[1]+3,(slug,k,side,A,W)
  for fkey in ['thumb-','steer-']:hand_transform_counts.append(len({f[fkey+k]['transform'] for f in n[:-1]}))
  # Transforms serialize scales to 0.01; two independently rounded scales can differ by <¼ stage pixel at the grip.
  assert max(errors)<.25 and min(paw_spans)>5 and max(paw_spans)<36 and min(hand_transform_counts)>8,(slug,k,max(errors),min(paw_spans),max(paw_spans),hand_transform_counts);q[k]={'pawReachRangePx':[round(float(min(paw_spans)),2),round(float(max(paw_spans)),2)],'maxWristErrorStagePx':round(float(max(errors)),4),'independentPawPoses':hand_transform_counts,'stillHipAndSeatAcrossAllFrames':len({f[k+'-root']['transform'] for f in n})==1,'differentHeadPoses':len({f[k+'-head']['transform'] for f in n})};assert q[k]['stillHipAndSeatAcrossAllFrames']
 res[slug]={'frames':224,'matchesPriorGameLayerAtEveryBeat':len(game) if old else None,'players':q};print(slug,q,flush=True)
(proof/'poses.json').write_text(json.dumps(res,indent=2)+'\n')
