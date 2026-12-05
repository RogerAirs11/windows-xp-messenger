"""Re-compose the two 600x306 camera plates at 2x, from original product photos and generated empty CRT rooms. Inputs and credits in README. Never mirror button layouts or labels. python master_hardware.py INPUTS ROOM_PLATES"""
from pathlib import Path as P
import sys,numpy as np,cv2
from PIL import Image as I,ImageDraw as D,ImageFilter,ImageOps
A=P(__file__).resolve().parents[1]/'assets/shell';src=P(sys.argv[1]);work=P(sys.argv[2]);O=2
# Calibration of each painted room from 600x306 source coordinates. Place the wire and tube at full resolution.
for day,stem,key in [(True,'day','afternoon'),(False,'night','rainroom')]:
 if day and '--night-only' in sys.argv:continue
 sx,anchor,front,feet,top=(1.17,299,204,246,23) if day else (1.18,324,222,267,24);sy0=172 if day else 174;sy1=215 if day else 212
 def coord(x,y):return ((x-anchor)*sx+anchor,float(np.interp(y,[top,front,feet,306],[0,sy0,sy1,306])))
 def xy(x,y):return tuple(round(v*O) for v in (x,y))
 plate=I.open(work/(stem+'.jpg')).convert('RGB');b=np.array(plate);gx,gy=np.meshgrid(np.arange(1200)/2,np.arange(612)/2);mx=((gx-anchor)/sx+anchor)*b.shape[1]/600;my=np.interp(gy,[0,sy0,sy1,306],[top,front,feet,306])*b.shape[0]/306;back=I.fromarray(cv2.remap(b,mx.astype('float32'),my.astype('float32'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).convert('RGBA')
 if not day:
  from ps1_plate import compose
  back,ports=compose(back,src/'Sony-PlayStation-5501-Console-FR.jpg');back.convert('RGB').save(A/'room-rainroom.jpg',quality=94,subsampling=0,optimize=True);print('night digital-pad exits:',ports);continue
 n='Sega-Genesis-Mod1-Bare.jpg' if day else 'PlayStation-SCPH-1000-with-Controller.jpg';im=I.open(src/n).convert('RGB');thumb=(577,330) if day else (600,261);im=im.resize((thumb[0]*3,thumb[1]*3),I.Resampling.LANCZOS);pix=np.array(im);low=pix.min(2).astype(float);alpha=np.uint8(np.clip((249-low)/20,0,1)*255);ys,xs=alpha.shape
 if not day:
  mask=I.new('L',im.size);D.Draw(mask).polygon([(int(x*3),int(y*3)) for x,y in [(184,111),(292,8),(584,66),(594,120),(498,257),(269,211),(264,208),(252,206),(255,190),(182,173)]],fill=255);alpha=np.minimum(alpha,np.array(mask))
 # Restrained reflected room light; retain all the moulding, socket, printing and switch detail of the photo.
 tint=np.array([1.02,.985,.925]) if day else np.array([.95,.947,1.035]);pix=np.uint8(np.clip(pix*tint+[5,4,4],0,255));rgba=np.dstack((pix,alpha));source=[(16,182),(433,282),(548,94),(178,10)] if day else [(185,118),(494,209),(585,87),(295,9)];dest=[(223,239),(365,246),(374,206),(247,199)] if day else [(245,244),(368,238),(365,203),(251,210)];H=cv2.getPerspectiveTransform(np.float32(source)*3,np.float32(dest)*O)
 def pt(x,y):
  v=H@np.array([x*3,y*3,1]);return tuple((v[:2]/v[2]).round(2))
 shadow=I.new('RGBA',back.size);ds=D.Draw(shadow);ds.ellipse([xy(225 if day else 241,228 if day else 222),xy(373,251 if day else 247)],fill=(61,43,32,112) if day else (10,11,24,131));back.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
 out=cv2.warpPerspective(rgba,np.diag([3.,3.,1.])@H,(back.width*3,back.height*3),flags=cv2.INTER_LINEAR);back.alpha_composite(I.fromarray(out).resize(back.size,I.Resampling.LANCZOS));# the cartridge's bottom edge follows the actual slot, not the circular moulding.
 if day:
  a,b=pt(280,72),pt(444,110);x0,y0=a;x1,y1=b;dx=x1-x0;dy=y1-y0
  def uv(u,v):return (x0+dx*u-2*v,y0+dy*u-v*31)
  cart=I.open(src/'Sonic-US.jpg').convert('RGBA').resize((400,400));mask=I.new('L',cart.size);D.Draw(mask).polygon([(0,182),(5,163),(10,158),(392,160),(397,164),(399,182),(391,201),(348,271),(328,280),(72,279),(56,271),(7,200)],fill=255);cart.putalpha(mask);corn=np.float32([uv(.01,1.22),uv(.99,1.22),uv(.97,0),uv(.03,0)]);M=cv2.getPerspectiveTransform(np.float32([[7,158],[395,160],[341,280],[62,279]]),corn);out=cv2.warpPerspective(np.array(cart),np.diag([3.,3.,1.])@M,(back.width*3,back.height*3));back.alpha_composite(I.fromarray(out).resize(back.size,I.Resampling.LANCZOS))
 # Inserted black plug housings on Genesis; first PS plug and memory card are in the photograph. Socket-contact coordinates are exported for the animated leads.
 draw=D.Draw(back);ports=[pt(293,271),pt(344,284)] if day else [pt(278,200),pt(373,206)];exits=[]
 for i,(x,y) in enumerate(ports):
  if day or i==1:
   col='#29282a' if day else '#8f8994';dark='#18191c' if day else '#615d6a';draw.polygon([(x-9,y-4),(x+9,y-3),(x+8,y+3),(x+5,y+7),(x-6,y+6),(x-9,y+2)],fill=col,outline=dark,width=1);draw.line([(x-6,y-3),(x+6,y-2)],fill='#6f6460' if day else '#c3b7bb',width=1)
  exits.append([round(x/2,1),round((y+(6 if day or i==1 else 0))/2,1)])
 back.convert('RGB').save(A/('room-'+key+'.jpg'),quality=94,subsampling=0,optimize=True);print(stem,'ports',exits,'screen', [tuple(round(v,2) for v in coord(x,y)) for x,y in ([(230,57),(369,58),(368,171),(230,171)] if day else [(274,68),(406,80),(405,195),(273,204)])]);
if '--night-only' in sys.argv:raise SystemExit(0)
# Isolate and straighten the authentic pads, then let the shared hand rig bank them through the action.
for day,name in [(True,'gen.png'),(False,'PSX-Original-Controller.jpg')]:
 im=I.open(src/name).convert('RGBA');w,h=im.size
 if day:
  tw,th=600,259;im=im.resize((1800,777),I.Resampling.LANCZOS);mask=I.new('L',im.size);D.Draw(mask).polygon([(3*x,3*y) for x,y in [(4,122),(79,91),(103,94),(141,91),(169,92),(185,100),(196,114),(201,128),(206,147),(207,167),(204,183),(197,199),(179,205),(152,204),(131,186),(113,183),(96,196),(84,216),(58,228),(31,233),(0,196)]],fill=255);im.putalpha(I.fromarray(np.minimum(np.array(mask),np.array(im.getchannel('A')))));ang=-14
 else:
  im=im.resize((758,660),I.Resampling.LANCZOS);a=np.array(im);low=a[:,:,:3].min(2).astype(float);alpha=np.uint8(np.clip((248-low)/16,0,1)*255);mask=I.new('L',im.size);D.Draw(mask).polygon([(2*x,2*y) for x,y in [(5,30),(168,6),(177,61),(268,90),(294,62),(363,46),(373,325),(226,328),(5,246)]],fill=255);im.putalpha(I.fromarray(np.minimum(alpha,np.array(mask))));ang=14
 im=im.crop(im.getbbox()).rotate(ang,I.Resampling.BICUBIC,expand=True);im=im.crop(im.getbbox()).resize((176,94 if day else 100),I.Resampling.LANCZOS);im.save(A/('pad-genesis.png' if day else 'pad-playstation.png'),optimize=True)
