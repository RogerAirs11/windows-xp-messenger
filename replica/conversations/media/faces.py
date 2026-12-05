"""Read the real code→image data tables (5/8) and signed smiley catalog (11). Never run client code."""
from pathlib import Path as P
from collections import defaultdict
from PIL import Image as I
from lxml import etree as E
import struct as S,hashlib,pefile,json,re,sys

def extract(root,out):
 xml=root/'eleven-named/%MAINDIR%/Media/Smileys/emoticons.xml';q=E.parse(str(xml));eleven={int(t.get('fname')):(t.get('title'),[s.text for s in t.xpath('shortcuts/shortcut[not(@network)]') if s.text]) for t in q.getroot()};lookup={code.casefold():name for name,r in eleven.values() for code in r};allrows={};report={};old=[p for p in out.glob('*-emo*-move.gif')];[p.unlink() for p in old]
 for k,n in [('five',5),('eight',8),('eleven',11)]:
  m=root/(k+'-named/%MAINDIR%');p=m/('Media/smileys' if n==5 else 'Media/Smileys');files=sorted(p.glob('*.gif'),key=lambda f:int(f.stem));codes=defaultdict(list)
  if n<11:
   ex=m/('YPager.exe' if n==5 else 'YahooMessenger.exe');b=ex.read_bytes();digest=hashlib.sha256(b).hexdigest();assert digest=={5:'3310ec40b125eef71165d6c4ca41683d66bc1544a71570f80ccaa099cd41143b',8:'d3c89262eec09c40ec03fbc2c24cd00ed0e3ad42fde89c3534f84300be2a2855'}[n];pe=pefile.PE(data=b);base=pe.OPTIONAL_HEADER.ImageBase;offset,stride={5:(1447952,16),8:(4422936,20)}[n];pos=offset
   while pos+stride<=len(b):
    v,id=S.unpack_from('<II',b,pos);pos+=stride
    if v<base or not 0<id<170:break
    try:ix=pe.get_offset_from_rva(v-base);code=b[ix:ix+24].split(b'\0')[0].decode('ascii');assert 0<len(code)<15
    except:break
    if (p/f'{id}.gif').is_file() and code not in codes[id]:codes[id].append(code)
   report[n]={'file':ex.name,'sha256':digest,'dataTableFileOffset':offset,'stride':stride}
  else:codes={id:a for id,(_,a) in eleven.items()};report[n]={'file':'Media/Smileys/emoticons.xml','sha256':hashlib.sha256(xml.read_bytes()).hexdigest()}
  rows=[];facts=[]
  for f in files:
   id=int(f.stem);a=codes[id];assert a,(k,id);title=next((lookup[v.casefold()] for v in a if v.casefold() in lookup),None) if n<11 else eleven[id][0];assert title,(id,a);key=f'{n}-emo{id}';im=I.open(f);gif=f.read_bytes();(out/(key+'-orig.gif')).write_bytes(gif);im.convert('RGBA').save(out/(key+'.png'),optimize=True);rows.append([title[:1].upper()+title[1:],a[0],id,*im.size,im.n_frames>1,a]);facts.append([id,im.n_frames,hashlib.sha256(gif).hexdigest()]);
  assert len(rows)=={5:64,8:88,11:117}[n];allrows[str(n)]=rows;report[n].update(count=len(rows),animated=sum(v[5] for v in rows),verifiedGIFs=facts)
 (P(__file__).parent/'face-verification.json').write_text(json.dumps(report,separators=(',',':')));return allrows
