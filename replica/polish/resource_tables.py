"""Turn static menu templates and Indigo rows from a legally obtained local installation
into web data. No legacy code runs. Usage: see README.md for the two source roots."""
from pathlib import Path as P
import struct,sys,json,shutil
from PIL import Image as I
import numpy as np
D=P(__file__).resolve().parent;A=D.parent/'assets';named=P(sys.argv[1] if len(sys.argv)>1 else '/tmp/ymnamed');tabs=P(sys.argv[2] if len(sys.argv)>2 else '/tmp/ym-ui-tables');S=named/'%YCOMMON_DIR%/Graphics/Indigo';M=named/'%MAINDIR%/Media'
def parse(id):
 b=(tabs/('4_'+str(id)+'.res')).read_bytes();pos=4
 def read():
  nonlocal pos
  out=[]
  while pos<len(b):
   flags=struct.unpack_from('<H',b,pos)[0];pos+=2;c=None
   if not flags&16:c,=struct.unpack_from('<H',b,pos);pos+=2
   start=pos
   while b[pos:pos+2]!=b'\0\0':pos+=2
   txt=b[start:pos].decode('utf-16le');pos+=2;out.append([txt,read() if flags&16 else c]);
   if flags&128:break
  return out
 return read()
(D/'menus.json').write_text(json.dumps({'main':parse(431),'contact':parse(204),'chat':parse(625)},ensure_ascii=False,separators=(',',':')))
def save(name,im):
 a=np.array(im.convert('RGBA'));a[np.all(a[:,:,:3]==[255,0,255],axis=2),3]=0;I.fromarray(a).save(A/'indigo'/(name+'.png'),optimize=True)
for dest,src,box in [('left-i','border_left',(6,0,12,76)),('right-i','border_right',(6,0,12,76)),('bottom-i','border_bot',(0,6,79,12)),('menu-h','menubar_states',(0,0,20,20)),('menu-p','menubar_states',(20,0,40,20)),('menu-line','menuitem',(0,21,90,23)),('menu-selected','menuitem',(0,0,90,20)),('menu-edge','menu_bg',(0,0,125,86)),('scroll-bed','scroll_vbg',(0,0,16,17)),('scroll-handle-h','scroll_vhandle',(32,0,48,25)),('scroll-handle-p','scroll_vhandle',(64,0,80,25)),('thumbgrip','scroll_gripv',(0,0,16,15))]:save(dest,I.open(S/(src+'.bmp')).crop(box))
for i,v in enumerate(['n','d','h','p','ph','def']):save('push-'+v,I.open(S/'pushbuttons.bmp').crop((20*i,0,20*i+20,22)))
for p in (M/'Images').glob('*.gif'):save('wizard-'+p.stem,I.open(p))
# A clean-cut 215px campaign face with actual side rails, fitted without blurring the type.
im=I.open(D.parent/'references/june2006.jpg').convert('RGB').crop((6,484,221,549));im.save(A/'indigo/worldcup-face.png')
# Shell user picture frame, scrollbar and search hardware.
if P('/tmp/luna-sprites/usertilebackground.png').exists():shutil.copy('/tmp/luna-sprites/usertilebackground.png',A/'luna/user-tile.png')
