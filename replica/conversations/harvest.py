"""Static visual-resource study. Read verified installers' extracted UI files. Nothing is executed.
Usage: python replica/conversations/harvest.py ARCHIVE_DIRECTORY
Optional inputs: luna.msstyles (Microsoft XP Blue reference), pefile and capstone.
The normal site build uses only the prepared assets and layout.json.
"""
from pathlib import Path as P
from PIL import Image as I
import struct as S,io,sys,re,json,hashlib,pefile,capstone as CS,numpy as np
from lxml import etree as E
from dialog_reader import parse
HERE=P(__file__).resolve().parent;R=P(sys.argv[1]);OUT=HERE.parent/'assets/im';OUT.mkdir(exist_ok=True,parents=True);REF=HERE.parent/'references/conversations';g={};record={};skins=R/'eleven-named/%MAINDIR%/skins';common=skins/'Default'
def image(f,grey=False):
 b=I.open(f).convert('RGBA');v=np.array(b)
 if P(f).suffix.lower()=='.bmp' or grey:
  for key in ([[255,0,255],[192,192,192]] if grey else [[255,0,255]]):v[(v[:,:,:3]==key).all(axis=2),3]=0
 return I.fromarray(v)
def put(k,a):
 if isinstance(a,P):a=image(a)
 a.save(OUT/(k+'.png'),optimize=True);return a.size
def res(f,ty,id):
 t=next(a for a in f.DIRECTORY_ENTRY_RESOURCE.entries if a.id==ty);r=next(a for a in t.directory.entries if (a.id if isinstance(id,int) else str(a.name))==id);v=r.directory.entries[0].data.struct;return f.get_data(v.OffsetToData,v.Size)
def dib(b):
 hdr,w,h=S.unpack_from('<Iii',b);dep=S.unpack_from('<H',b,14)[0];n=S.unpack_from('<I',b,32)[0] or (2**dep if dep<=8 else 0);return I.open(io.BytesIO(b'BM'+S.pack('<IHHI',14+len(b),0,0,14+hdr+n*4)+b)).convert('RGBA')
# Control identities and boxes (dialog units, NOT the final dynamic pixel bounds).
for k,ver,id,sha in [('five','5',111,'e72da6a257afbba51225b20110b61b38635f6579c7a1698410387dc9b401b6a9'),('eight','8',666,'ac958a936977d227dba20944baa9998badd8e32d1a8d87a6470572acdde3a360')]:
 dll=next((R/(k+'-named')).rglob('res_msgr.dll'));assert hashlib.sha256(dll.read_bytes()).hexdigest()==sha;d=parse(res(pefile.PE(str(dll)),5,id));record[ver]={'dialog':id,'menu':d['menu'],'sizeDLU':d['box'][2:],'font':d['font'][:2],'controls':d['controls']};
# Read ONLY the instructions at references to these toolbar bitmap names. Keep the UI mapping,
# not disassembly or program code. Matching command constants independently appear in menu 473.
f=R/'five-named/%MAINDIR%/YPager.exe';b=f.read_bytes();assert hashlib.sha256(b).hexdigest()=='3310ec40b125eef71165d6c4ca41683d66bc1544a71570f80ccaa099cd41143b';pe=pefile.PE(str(f));base=pe.OPTIONAL_HEADER.ImageBase;dec=CS.Cs(CS.CS_ARCH_X86,CS.CS_MODE_32);dec.detail=True;mapping=[]
for name,expected in [('file',32900),('webcam',32767),('voice',32901),('invite',32902)]:
 p=b.index(name.encode()+b'.bmp\0');v=pe.get_rva_from_offset(p)+base;hits=[m.start() for m in re.finditer(re.escape(b'\x68'+S.pack('<I',v)),b)];assert any(any(i.mnemonic=='push' and i.operands[0].type==CS.x86.X86_OP_IMM and i.operands[0].imm==expected for i in dec.disasm(b[h:h+96],pe.get_rva_from_offset(h)+base)) for h in hits);mapping.append([name+'.bmp',expected]);
record['5']['toolbarCodeLinks']=mapping
s5=R/'five-named/%MAINDIR%/skins/default';a=image(R/'five-res/b459.png',True)
for j,n in enumerate(['bold','italic','under','color','face','buzz']):put('5-'+n,a.crop((16*j,0,16*j+16,16)))
put('5-imv',R/'five-res/b609.png');
for a in ['file','webcam','voice','invite']:put('5-'+a+'-d',s5/(a+'_disabled.bmp'))
from media.faces import extract
g['faces']=extract(R,OUT);g['faces']['web']=json.loads((HERE/'media/web-faces.json').read_text())
# 8.0: use XML offsets (not 24px square guesses); preserve the three interaction states.
B=R/'eight-named/%YCOMMON_DIR%/Graphics'
for k,name in [('i','Indigo'),('m','Maverick')]:
 p=B/name;doc=E.parse(str(next(p.glob('*.xml'))));
 for mode,file in [('n','icons_tbar_normal'),('h','icons_tbar_hot'),('d','icons_tbar_disabled')]:
  a=image(p/(file+'.bmp'));maps=doc.xpath(f'//imgfile[@src="{file}"]/img');
  for act,i in [('plugin',16),('webcam',9),('games',8),('file',7),('photos',14),('conference',12)]:
   r=maps[i];x=int(r.get('xoff'));put('8-'+k+'-'+act+mode,a.crop((x,0,x+32,24)))
 for mode,j in [('n',0),('h',1),('p',2),('d',4)]:put('8-'+k+'-call'+mode,image(p/'voice_callbtn.bmp').crop((j*32,0,j*32+32,32)))
 for k0,j in [('n',0),('h',45),('p',135)]:put('8-'+k+'-tool'+k0,image(p/'toolbarbuttons.bmp').crop((j,0,j+44,45)))
 put('8-'+k+'-callbase',p/'voice_tbar.bmp')
for j,n in enumerate(['face','audible','fmt','buzz','imv','contact']):put('8-'+n,image(R/'eight-res/b737.png').crop((j*18,0,j*18+18,16)))
for j,n in enumerate(['bold','italic','under','color']):put('8-'+n,image(R/'eight-res/b738.png').crop((j*18,0,j*18+18,16)))
put('8-grip',B/'Indigo/statusgrabber.bmp');
for j,name in [(1,'mobile'),(2,'email')]:put('8-buddy-'+name,image(R/'eight-res/b883.png').crop((20*j,0,20*j+20,20)))
for name,bid in [('picture-on',953),('picture-off',900)]:put('8-'+name,R/f'eight-res/b{bid}.png')
put('8-notice-mobile',R/'eight-named/%MAINDIR%/skins/default/mobile.gif');put('8-notice-offline',R/'eight-named/%MAINDIR%/skins/default/offline.gif')
record['8']['buddyActionBitmaps']={'mobile':[883,1,20,20],'email':[883,2,20,20],'displayImageEnabled':953,'displayImageDisabled':900};record['8']['noticeStrings']=[11028,1210,114,44006,60001]

for j,n in enumerate(['bold','italic','under','color']):put('11-'+n,image(R/'eleven-res/b738.png').crop((j*18,0,j*18+18,16)))
# Save only UI facts + display art. No embedded Yahoo script and no live controls/ActiveX.
for src,id in [('IMWindow/IMWindow.xml','IMWindow'),('TabbedIMHost/TabbedIMHost.xml','TabbedIMHost')]:
 p=common/src;q=E.parse(str(p));sc=q.xpath(f'//section[@id="{id}"]')[0];record[id]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[int(sc.get('width')),int(sc.get('height'))],'rootMinHeight':int(sc.xpath('./dockpanel[@id="root"]')[0].get('minheight')),'docks':{a.get('id'):{k:a.get(k) for k in ['dock','width','height','minwidth','minheight','margin','show','align_y'] if a.get(k)} for a in sc.iter() if a.get('id') in ['IMWnd.MainToolbarArea','IMWnd.IMToolbar','IMWnd.DisplayImgArea','IMWnd.BuddyDisplay','IMWnd.MyDisplay','IMWnd.InputArea','IMWnd.Send','IMWnd.AudibleBar','IMWnd.FormatToolbar','TabbedIMWnd.TabControl']}}
r=record['IMWindow'];z=r['docks'];g['eleven']={k:int(z[id][a]) for k,id,a in [('tools','IMWnd.MainToolbarArea','height'),('rail','IMWnd.DisplayImgArea','minwidth'),('buddy','IMWnd.BuddyDisplay','minwidth'),('self','IMWnd.MyDisplay','width'),('strip','IMWnd.IMToolbar','height'),('sendW','IMWnd.Send','width'),('sendH','IMWnd.Send','height'),('editing','IMWnd.FormatToolbar','minheight'),('audibles','IMWnd.AudibleBar','minheight')]};g['eleven'].update(size=record['TabbedIMHost']['size'],minH=record['TabbedIMHost']['rootMinHeight'],tabs=int(record['TabbedIMHost']['docks']['TabbedIMWnd.TabControl']['height']))
# Export per-variant strips *only when different*. Reuse common images and lower the payload.
assets={'tabmenu':'IMWindow/TabMenu','toggle':'IMWindow/im_tb_disp_img_toggle','rail':'IMWindow/im_tb_disp_img_toggle_bg','bevel':'IMWindow/im_bg_bevel','toolface':'images/btn-single-toolbar','smallface':'IMWindow/btn_bkgnd_invis_on_normal','arrow':'images/single_arrow_down_small','grip':'images/resize_ctrl','rule':'images/grabbie','typing':'images/typing','x':'close_icon','xh':'close_hover','format':'IMWindow/im_tb_format'}
for st in ['active','normal','hover','new_message']:
 for side in ['left','middle','right']:assets[st+'-'+side]=st+'_tab_'+side
g['skins']={};themes=json.loads((HERE.parent/'eras/data.json').read_text())['themes'];
for key,theme in [('base',{'name':'Default'}),*themes.items()]:
 p=skins/theme['name'];opts={};
 for name,sub in assets.items():
  source=p/(sub+'.png');fb=common/(sub+'.png')
  if not source.exists() or key!='base' and source.read_bytes()==fb.read_bytes():continue
  put('11-'+key+'-'+name,source);opts[name]='11-'+key+'-'+name
 # Paint the skin under the menu from the continuation of the frame, rather than a second title strip.
 fp=p/'theme/framewindow.png'
 if key=='base' and not fp.exists():fp=skins/'Purple/theme/framewindow.png'
 if fp.exists():
  a=image(fp);stop=a.height//2-4
  if stop>28:
   nk='11-'+key+'-frame-menu';put(nk,a.crop((3,28,a.width-5,stop)));opts['frame-menu']=nk
 # Native non-Aero button and toolbar state cells. First crop the state, then nine-slice;
 # never apply border-image to the entire multi-state strip.
 for name,sub,rows,pick in [('push','theme/pushbuttons',6,{'n':0,'h':1,'p':2,'d':4,'default':5}),('tface','images/btn-single-toolbar',8,{'h':2,'p':1}),('sface','IMWindow/btn_bkgnd_invis_on_normal',8,{'h':2,'p':1})]:
  src=p/(sub+'.png');fallback=common/(sub+'.png')
  if not src.exists() or key!='base' and src.read_bytes()==fallback.read_bytes():continue
  a=image(src);dh=a.height//rows
  for st,j in pick.items():
   name2=name+'-'+st;key2='11-'+key+'-'+name2;put(key2,a.crop((0,j*dh,a.width,(j+1)*dh)));opts[name2]=key2
 if key!='base':
  xml=p/'theme/theme.xml';xml=xml if xml.exists() else common/'theme/theme.xml';t=E.parse(str(xml)).xpath('//style[@id="framewindow"]') or E.parse(str(common/'theme/theme.xml')).xpath('//style[@id="framewindow"]');t=t[0];opts['frame']=[list(map(int,t.get(k).split(','))) for k in ['resizemargin','resizemargin_top']];
 g['skins'][key]=opts
# Compose WinXP scroll arrows from the theme's native 17px faces and centered 9px glyphs.
luna=R/'luna.msstyles';assert hashlib.sha256(luna.read_bytes()).hexdigest()=='dd8e86e5a7c19ea9fe0e34992babefe592055d68eb8659763c8300558ca5dcb4';xp=pefile.PE(str(luna))
def theme(n):
 a=np.array(dib(res(xp,2,'BLUE_'+n+'_BMP')));a[(a[:,:,:3]==[255,0,255]).all(axis=2),3]=0;return I.fromarray(a)
f=theme('SCROLLARROWS');gph=theme('SCROLLARROWGLYPHS')
for dr,j in [('up',0),('down',4)]:
 for st,i in [('n',0),('h',1),('p',2),('d',3)]:
  y=i+j;a=f.crop((0,y*17,17,y*17+17));b=gph.crop((0,y*9,9,y*9+9));a.alpha_composite(b,(4,4));put('xp-'+dr+st,a)
for n,tex,h in [('track','SCROLLSHAFTVERTICAL',17),('thumb','SCROLLTHUMBVERTICAL',22),('thumbgrip','SCROLLTHUMBGRIPPERVERTICAL',8)]:
 a=theme(tex);put('xp-'+n,a.crop((0,0,a.width,h)))
(REF/'resource-evidence.json').write_text(json.dumps(record,indent=2));(HERE/'layout.json').write_text(json.dumps(g,separators=(',',':')));print('Original controls, toolbar code mappings, 11.5 dock dimensions and native images recovered:',len(list(OUT.iterdir())), 'files')
# Theme-conditioned source variables: allow hover and active rendering without resampling strips.
lines=[]
for scope,key in [('.im8','i'),(':root[data-ym8skin=maverick] .im8','m')]:
 base='--a-imx-8-'+key+'-';vv=lambda n:'var('+base+n+')';lines.append(scope+'{'+''.join('--tool-'+c+':'+vv('tool'+c)+';' for c in 'nhp')+'--callbg:'+vv('callbase')+'}')
 for name in ['plugin','webcam','games','file','photos','conference','call']:lines.append(scope+' .im8-tools [data-act='+name+']{'+''.join('--g'+st+':'+vv(name+st)+';' for st in 'nhd')+'}')
(HERE/'native.css').write_text('\n'.join(lines)+'\n')
