"""Original periodic pixel-art horizon for the small Green Hill performance. No level maps."""
from PIL import Image as I,ImageDraw as D
from pathlib import Path as P
from math import sin,pi
import random
rng=random.Random(1991);im=I.new('RGB',(512,192),'#296ee8');d=D.Draw(im)
for y in range(85):
 n=y//8;d.line((0,y,512,y),fill=(29+n*4,82+n*7,213+n*3))
for x,y,w in [(17,22,37),(120,9,44),(215,33,23),(340,17,66),(439,33,41)]:
 for j in range(w):
  h=int((sin(pi*j/w)*.63+abs(sin(pi*j/w*3))*.27)*w/3)//2*2;d.line((x+j,y-h,x+j,y+3),fill='#faf4d5');d.point((x+j,y+3+(j//9)%2),fill='#8fcff2')
for x,h,w in [(18,44,21),(43,29,12),(90,38,16),(110,51,29),(144,28,20),(194,43,22),(246,57,20),(264,47,15),(315,38,21),(369,59,25),(391,39,17),(450,37,18),(479,47,22)]:
 y=106-h;d.polygon([(x-w,107),(x-w*.75,95),(x-w*.43,y+7),(x-w*.25,y),(x+w*.2,y+1),(x+w*.43,y+6),(x+w*.59,89),(x+w,108)],fill='#b16b44');d.polygon([(x+w*.13,y+2),(x+w*.43,y+6),(x+w*.56,90),(x+w,107),(x,107)],fill='#795154');d.line((x-w*.31,y+6,x-w*.6,93),fill='#e39b55',width=3)
 for j in range(h//4):
  q=rng.choice([-1,1]);sx=x+q*rng.randrange(max(1,int(w*.22)));sy=rng.randrange(y+6,103);d.line((sx,sy,sx+2,sy+2),fill=rng.choice(['#c5844b','#a15a3b','#e6a554']))
for line in range(3):
 for x in range(-8,524,3):
  y=93+line*6+int(4*sin(x*pi/64)+2*sin(x*pi/13));t=rng.randrange(4,9);d.ellipse((x-t,y-t,x+t,y+t),fill=['#379654','#1b733e','#286c39'][line]);d.line((x-1,y-t+1,x+2,y-t+1),fill=['#69b75a','#4c9846','#498945'][line]);
d.rectangle((0,106,512,192),fill='#2875bb');d.rectangle((0,106,512,109),fill='#66b9b2');
for i in range(540):
 x=rng.randrange(512);y=rng.randrange(110,177);d.line((x,y,min(511,x+rng.randrange(2,12)),y),fill=rng.choice(['#4e9dbf','#78bbcb','#629fc9','#3b89c3']))
for x in [110,116,248,369]:
 for y in range(69+(x%7),109):
  d.line((x-(109-y)//22,y,x+3+(109-y)//26,y),fill=['#b5d8d0','#d0ead8','#87c3c5'][y//4%3]);
f=P(__file__).resolve().parents[2]/'replica/assets/shell/room-horizon.png';im.save(f,optimize=True)
