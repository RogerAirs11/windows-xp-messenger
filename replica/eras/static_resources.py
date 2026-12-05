"""Read PE resource directories as data (Pillow, NumPy, pefile); no executable is run."""
from pathlib import Path as P
import struct,pefile,json,io,sys
from PIL import Image as I,ImageDraw as D
import numpy as np
if len(sys.argv)!=2:raise SystemExit('usage: python static_resources.py INPUT_DIRECTORY')
root=P(sys.argv[1]).resolve()
for k in ['five','eight','eleven']:
 if not (root/(k+'-named')).exists():continue
 base=root/(k+'-named')/'%MAINDIR%';dll=next(base.rglob('res_msgr.dll'));exe=next(base.glob('YPager.exe' if k=='five' else 'YahooMessenger.exe'));out=root/(k+'-res');out.mkdir(exist_ok=True)
 def savepic(kind,i,im):
  a=np.array(im.convert('RGBA'));a[(a[:,:,:3]==[255,0,255]).all(axis=2),3]=0;I.fromarray(a).save(out/(kind+str(i)+'.png'))
 def resmenu(b):
  j=4
  def read():
   nonlocal j
   out=[]
   while j<len(b):
    fl,=struct.unpack_from('<H',b,j);j+=2;v=None
    if not fl&16:v,=struct.unpack_from('<H',b,j);j+=2
    a=j
    while j+2<len(b) and b[j:j+2]!=b'\0\0':j+=2
    n=b[a:j].decode('utf-16le');j+=2;out.append([n,read() if fl&16 else v]);
    if fl&128:break
   return out
  if b[:2]==b'\0\0':return read()
 for f in [exe,dll]:
  pe=pefile.PE(str(f));bits={};menus={};strings={};T=f==exe
  for t in pe.DIRECTORY_ENTRY_RESOURCE.entries:
   key=str(t.name or t.struct.Id)
   for n in t.directory.entries:
    i=n.struct.Id; d=n.directory.entries[0].data.struct;b=pe.get_data(d.OffsetToData,d.Size)
    if key=='3':bits[i]=b
    if key=='14':
     N,=struct.unpack_from('<H',b,4);head=b[:6];blob=b'';off=6+16*N
     for j in range(N):
      r=b[6+14*j:20+14*j];sub=bits[struct.unpack_from('<H',r,12)[0]];head+=r[:8]+struct.pack('<II',len(sub),off);blob+=sub;off+=len(sub)
     ic=I.open(io.BytesIO(head+blob));
     for sz in ic.ico.sizes():
      dep=max(v.color_depth for v in ic.ico.entry if v.dim==sz);savepic(('exe' if T else 'i')+str(i)+'-',sz[0],ic.ico.getimage(sz,dep))
    if key in ['PNG','GIF'] and not T:
     try:savepic(key[0].lower(),i,I.open(io.BytesIO(b)))
     except:pass
    if key=='2' and not T:
     hdr,w,h=struct.unpack_from('<Iii',b);dep=struct.unpack_from('<H',b,14)[0];pal=struct.unpack_from('<I',b,32)[0] or (2**dep if dep<=8 else 0);off=14+hdr+pal*4
     try:savepic('b',i,I.open(io.BytesIO(b'BM'+struct.pack('<IHHI',14+len(b),0,0,off)+b)))
     except:pass
    if key=='4' and not T:
     try:menus[i]=resmenu(b)
     except:pass
    if key=='6' and not T:
     j=0
     for v in range(16):
      ln=struct.unpack_from('<H',b,j)[0];j+=2
      if ln:strings[(i-1)*16+v]=b[j:j+ln*2].decode('utf-16le');j+=2*ln
  if menus:(out/'menus.json').write_text(json.dumps(menus));(out/'strings.json').write_text(json.dumps(strings))
 print(k,len(menus),'resource menus and',len(strings),'strings')
