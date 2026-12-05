"""Read only the client-owned palette assets, display order and documented skin colors."""
from pathlib import Path as P
import sys,re,json,hashlib
from PIL import Image as I
from lxml import etree as E
D=P(__file__).resolve().parent;A=D.parents[1]/'assets/im';W=P(sys.argv[1]);s=W/'eleven-named/%MAINDIR%/Media/Smileys';src=(s/'table.html').read_bytes();t=src.decode();q=E.parse(str(s/'emoticons.xml')).getroot();order={};
for k,n in [('five',5),('eight',8),('eleven',11)]:
 p=W/(k+'-named/%MAINDIR%/Media/Smileys');files=sorted([f for f in p.glob('*.bmp' if n!=11 else '*.png') if f.stem.isnumeric()],key=lambda f:int(f.stem));order[n]=[int(f.stem) for f in files]
 for f in files:
  a=I.open(f).convert('RGBA');
  if f.suffix=='.bmp':a.putdata([(r,g,b,0 if (r,g,b)==(255,0,255) else z) for r,g,b,z in a.getdata()]);
  a.save(A/f'pick-{n}-{f.stem}.png',optimize=True)
 if n==8:order[n]=list(range(1,49))+list(range(100,106)) # stock menu slots 1..54; BMP 106..108 are not appended
 if n==11:assert len(files)==117;order[n]=[int(e.get('fname')) for e in q]
for name in ['BackGround.PNG','Line.png','icn_left.png','icn_right.png','icn_left_hover.png','icn_right_hover.png']:(A/('pick-'+P(name).stem.lower()+'.png')).write_bytes((s/name).read_bytes());
colors=dict(re.findall(r'\.([\w-]+)\s+\.Button_Left\s*\{\s*background-color:\s*(#[A-F0-9]+);',t,re.I));colors['clouds']=colors['blue_clouds'];colors['ice']=colors['icy_blue'];colors['rose']=colors['rose_prints'];colors.update({k.replace('_','-'):v for k,v in list(colors.items())});(D/'picker.json').write_text(json.dumps({'order':order,'colors':colors,'shippedPageSHA256':hashlib.sha256(src).hexdigest()},separators=(',',':')))

# Per-skin CTabControl pen and text colors. Fill missing keys from the Default skin.
import xml.etree.ElementTree as ET
base=W/'eleven-named/%MAINDIR%/skins';cols=lambda p:{e.get('id'):e.get('value') for e in ET.parse(p/'colors.xml').iter('color')};fallback=cols(base/'Default');path=D.parents[1]/'eras/data.json';e=json.loads(path.read_text());
for x in e['themes'].values():
 c={**fallback,**cols(base/x['name'])}
 for a,k in [('tab-ink','tabitem_text'),('tab-pic-edge','tabitem_icon_edge'),('tab-edge','tabitem_edge_line'),('tab-offline','tabbedim_menu_offline_buddy_color')]:
  v=c[k].strip().lstrip('#');x[a]='rgb('+v+')' if ',' in v else '#'+v
path.write_text(json.dumps(e,ensure_ascii=False,separators=(',',':')))
