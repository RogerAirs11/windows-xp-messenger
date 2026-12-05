"""An original procedural hillside. No photographs, textures, or external assets."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter, shift
from pathlib import Path
P=Path(__file__).parent
rng=np.random.default_rng(24081995)
W,H=1920,1152
y,x=np.mgrid[0:H,0:W].astype(np.float32); x/=W;y/=H
bank=rng.random((96,96,96),dtype=np.float32)
tex=rng.random((512,512),dtype=np.float32)
def n2(x,y):return map_coordinates(tex,[y,x],order=1,mode='grid-wrap',prefilter=False)-.5
def smooth(t):return np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# Sky: rich cobalt at the zenith, Rayleigh haze at the horizon.
t=np.clip(y/.72,0,1)**.87
sky=np.stack([21+112*t**1.1,83+127*t**.91,184+63*t**.90],-1)
sky+=((x-.5)*4+1.8*n2(x*6,y*6))[...,None]
# High, wind-streaked cirrus, painted with multi-frequency directional noise.
f=n2(x*5-y*10,y*23)*.55+n2(x*15-y*23,y*70)*.26+n2(x*42,y*170)*.13+n2(x*110,y*400)*.06
mist=np.clip((f+.04)*1.45,0,.5)*(1-smooth((y-.25)/.23))*(.35+.65*np.exp(-((x-.22)/.3)**2))
sky=sky*(1-mist[...,None])+np.array([211,230,244])*mist[...,None]
# Small volumetric cumulus banks. Each has its own shape and its own self-shadow.
def cloud(cx,cy,width,height,seed,opacity=1):
 global sky
 rr=np.random.default_rng(seed)
 px0=max(0,int((cx-width*.67)*W));px1=min(W,int((cx+width*.67)*W));py0=max(0,int((cy-height*.8)*H));py1=min(H,int((cy+height*.62)*H))
 if px1<px0+1 or py1<py0+1:return
 # Work at the optical resolution of the sky, then resample, like a camera lens.
 nx=max(16,round((px1-px0)*.67));ny=max(12,round((py1-py0)*.67));nz=38
 yy,xx=np.mgrid[0:ny,0:nx].astype('f');xx=((px0+(px1-px0)*xx/max(1,nx-1))/W-cx)/width; yy=((py0+(py1-py0)*yy/max(1,ny-1))/H-cy)/height
 lobes=[]
 for u in np.linspace(-.4,.4,10):
  q=1-(abs(u)/.52)**1.3
  lobes.append((u+rr.uniform(-.035,.035),rr.uniform(-.14,.04)*q+.13*(1-q),rr.uniform(-.15,.16),rr.uniform(.094,.166),(.18+.31*q)*rr.uniform(.72,1.13),rr.uniform(.31,.52)))
 for k in range(12):
  u=rr.uniform(-.47,.47); q=1-abs(u)/.52
  lobes.append((u,rr.uniform(-.21,.24)*q+.09,rr.uniform(-.28,.24),rr.uniform(.055,.13),rr.uniform(.10,.23),rr.uniform(.16,.35)))
 off=rr.uniform(0,70,3); ratio=width*W/(height*H)
 D=[]
 for iz in range(nz):
  z=(iz/(nz-1)-.5)*1.6
  shape=np.full((ny,nx),-20,dtype='f')
  for a,b,c,rx,ry,rz in lobes:
   shape=np.maximum(shape,1-((xx-a)/rx)**2-((yy-b)/ry)**2-((z-c)/rz)**2)
  noise=np.zeros_like(xx)
  for scale,amp in [(3,1.3),(7,.70),(16,.40),(35,.21),(74,.10)]:
   noise+=amp*(map_coordinates(bank,[np.full_like(xx,z*scale*.65+off[2]),yy*scale+off[1],xx*scale*ratio+off[0]],order=1,mode='grid-wrap',prefilter=False)-.5)
  D.append(np.clip((shape+noise-.18)*1.65,0,1.4))
 D=np.array(D,dtype='f');depth=np.zeros((ny,nx),dtype='f');rgb=np.zeros((ny,nx,3));alpha=np.zeros((ny,nx))
 # The sun is above and to the left. Integrate light through each cloud.
 L=np.zeros_like(D)
 for z in range(nz-1,-1,-1):
  depth=shift(depth,(ny*.035,nx*.004),order=1,mode='constant',prefilter=False)+D[z]*.18
  L[z]=np.exp(-depth*.52)
 for z in range(nz):
  light=L[z]; d=1-np.exp(-D[z]*.27*opacity)
  col=np.stack([133+125*light,163+93*light,202+54*light],-1)
  rgb=rgb*(1-d[...,None])+col*d[...,None]; alpha=alpha*(1-d)+d
 a=np.asarray(Image.fromarray((alpha*255).astype('uint8')).resize((px1-px0,py1-py0),Image.Resampling.BICUBIC))/255
 c=np.asarray(Image.fromarray(np.clip(rgb,0,255).astype('uint8')).resize((px1-px0,py1-py0),Image.Resampling.BICUBIC))
 sky[py0:py1,px0:px1]=sky[py0:py1,px0:px1]*(1-a[...,None])+c
# Wide high clouds, small fragments and low rows of distant cumulus.
for c in [(0.05,.04,.31,.11,22,.36),(.91,.045,.25,.105,52,.72),(.515,.105,.155,.066,73,.5),(.765,.224,.37,.265,11,1),(.155,.335,.32,.167,31,1),(.335,.19,.07,.043,23,.60),(.412,.280,.108,.062,125,.85),(.99,.34,.24,.16,20,.95),(.286,.386,.163,.037,45,.7),(.535,.382,.067,.027,145,.77),(.63,.335,.044,.027,121,.8),(.855,.44,.2,.073,9,.85),(-.015,.414,.145,.068,88,.85)]:cloud(*c)
# Blue, folded hills on the distant horizon.
xx=x[0]
for l,base in enumerate([.603,.618,.638]):
 ridge=base-.027*np.sin(xx*17+1.2*l)-.012*np.sin(xx*33+l)-.005*np.sin(xx*74+l)+n2(xx*105,np.full_like(xx,3+l))*.007
 ridge+=.032*(1-xx)
 mask=y>ridge[None,:]
 q=np.clip((y-ridge)/.065,0,1);s=n2(x*29+y*51,y*39)+.4*n2(x*92,y*92)
 col=np.stack([71+11*q+11*s-8*l,111+9*q+13*s-3*l,141-12*q+9*s-13*l],-1)
 sky=np.where(mask[...,None],col,sky)
# An undulating ridge, asymmetrical like the California pasture remembered from XP.
horizon=.481-.066*np.exp(-((xx-.29)/.323)**2)+.205*smooth((xx-.4)/.75)+.004*np.sin(xx*15)
horizon+=.00065*n2(xx*210,np.ones_like(xx))+.0004*n2(xx*640,np.ones_like(xx))
d=y-horizon[None,:];ground=d>=0
# Perspective-mapped pasture with fine, irregular windrows and sunlit patches.
z=1/(np.maximum(d,-.003)+.068);u=(x-.5)*z;v=z
m=n2(u*2.0+6,v*1.1)*.53+n2(u*5.1,v*3.8)*.28+n2(u*12,v*9)*.19
broad=.65*n2(x*5.2+y*1.6,y*5)+.35*n2(x*11,y*11)
fine=n2(u*26,v*16)*.5+n2(u*71,v*45)*.3+n2(u*166,v*98)*.2
light=12*np.exp(-((x-.34)/.5)**2)-28*np.clip(d,0,1)+20*broad+30*m+18*fine
# Distant ridge is warm yellow-green, front slopes change to deep emerald.
# Soft, broad folds across the pasture catch the sun at different angles.
light-=10*np.exp(-((d-.145-.064*np.sin(x*5.4+.7))/.049)**2)*(1-.4*x)
light+=7*np.exp(-((d-.061-.036*np.sin(x*6))/.042)**2)
light+=7*n2(x*18+y*8,y*14)+1.8*np.sin(v*15+u*.9+4*m)
dist=smooth(d/.30)
baseR=127-49*dist+18*np.exp(-((x-.89)/.18)**2)
baseG=173-20*dist
baseB=30+6*dist
r=baseR+light*1.3;g=baseG+light*.92;b=baseB+light*.38
# Sweeping tracks in the grass; these are tonal variations rather than drawn lines.
for h,a,phase in [(.07,2.3,.3),(.155,3.5,.0),(.24,3.7,1.2)]:
 p=d-h-.034*np.sin(x*4+phase)-.016*(x-.7)**2
 track=np.exp(-(p/(.0018+.005*np.maximum(d,0)))**2)*a
 r-=track;g-=track;b-=track*.5
speck=rng.normal(0,1,(H,W))*(1.2+2.9*np.maximum(d,0))
grass=np.stack([r+speck*1.35,g+speck,b+speck*.45],-1)
sky=np.where(ground[...,None],grass,sky)
im=Image.fromarray(np.clip(sky,0,255).astype('uint8'),'RGB');draw=ImageDraw.Draw(im,'RGBA')
# Individual blades and seed heads, progressively finer into the distance.
for j in range(175000):
 X=int(rng.integers(W));Y=int(rng.integers(int(horizon[X]*H),H));dep=max(0,Y/H-horizon[X]);s=dep**1.1
 l=rng.uniform(1,2.8)+s*rng.uniform(3,17);lean=rng.uniform(-.9, .7)*l
 if rng.random()<.46:color=(165+int(rng.integers(45)),191+int(rng.integers(40)),66,int(rng.uniform(22,50)))
 else:color=(24,69+int(rng.integers(32)),24,int(rng.uniform(18,42)))
 draw.line((X,Y,X+lean,Y-l),fill=color,width=1)
 if dep>.24 and j%17==0:draw.line((X+lean,Y-l,X+lean-1,Y-l+2),fill=(211,207,104,69),width=1)
# Loose clumps of fine fescue and golden seed heads in the near field.
for j in range(9600):
 X=int(rng.integers(W));Y=int(rng.integers(int(horizon[X]*H)+3,H));dep=Y/H-horizon[X];size=(.12+dep)*rng.uniform(2,15)
 if dep<.07:continue
 for k in range(int(rng.integers(2,6))):
  ax=X+rng.uniform(-2.3,2.3)*size*.3;ay=Y+rng.uniform(-2.5,2.5);tip=ax+rng.uniform(-.85,.65)*size
  color=(183,194,80,int(rng.uniform(27,63))) if k%3 else (40,80,28,int(rng.uniform(20,52)))
  draw.line((ax,ay,tip,ay-size*rng.uniform(.68,1.4)),fill=color,width=1)
# A little dark woodland at the far right edge.
for j in range(1900):
 X=int(rng.uniform(.89,1)*W); q=(X/W-.89)/.11;Y=horizon[X]*H+2
 hh=max(0,np.sin(q*15-.7)*.45+q*.54)*rng.uniform(2.5,13)
 if hh>1:draw.ellipse((X-2,Y-hh,X+2,Y+1),fill=(43,74+int(rng.integers(28)),36,155))
im.save(P/'hillside.jpg',quality=91,optimize=True,subsampling=0)
im.resize((850,510),Image.Resampling.LANCZOS).save('/tmp/handpainted-preview.jpg')
print('Painted original hillside',im.size)
