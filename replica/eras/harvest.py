"""Prepare display assets and menu templates from CRC-verified static package members.
Inputs: --source (directories five-named, five-res, eleven-named, eleven-res).
No Yahoo executable is launched. This step is not needed to build the delivered HTML."""
from pathlib import Path as P
from PIL import Image as I
import json,sys,argparse,numpy as np
from lxml import etree as E
D=P(__file__).resolve().parent;out=D.parent/'assets'/'eras';out.mkdir(exist_ok=True);ap=argparse.ArgumentParser();ap.add_argument('--source',type=P,default=P('/tmp/eras'));args=ap.parse_args();R=args.source
five=R/'five-named'/'%MAINDIR%';fres=R/'five-res';eres=R/'eleven-res';eleven=R/'eleven-named'/'%MAINDIR%';skins=eleven/'skins';common=skins/'Default';size={}
def img(p):
 a=I.open(p).convert('RGBA')
 if p.suffix.lower()=='.bmp':
  v=np.array(a);v[(v[:,:,:3]==[255,0,255]).all(axis=2),3]=0;a=I.fromarray(v)
 return a
def put(key,a):
 if isinstance(a,P):a=img(a)
 a.save(out/(key+'.png'),optimize=True);size[key]=a.size
for d,pf in [('skins/Default',''),('skins/default','button-'),('YView','tab-')]:
 for p in (five/d).glob('*.bmp'):
  if 'disabled' not in p.name and not p.stem.endswith('W'):put('5-'+pf+p.stem,p)
for n in ['16','32']:put('5-app'+n,fres/('exe105-'+n+'.png'));put('5-im'+n,fres/('exe106-'+n+'.png'));put('11-app'+n,eres/('exe105-'+n+'.png'));put('11-im'+n,eres/('i574-'+n+'.png'))
for n,f in [('5-brand','b251'),('5-imtools','b459'),('5-tray','i203-16'),('5-login','b567')]:put(n,fres/(f+'.png'))
for p in (common/'theme').glob('*.png'):
 if p.stem in ['min','max','restore','close','Marble','Yahoo!_Messenger','messenger']:put('11-'+p.stem.lower().replace('!','').replace('_','-'),p)
for d,names in [('images','DefaultFriendIcon y_bang_smiley RecentContact_Icon online offline busy idle single_arrow_down yinsider email video voice SendFile arrow_plugins icn-sharebox-yahoo Clear'),('FriendList','DialPadIcon_1 AddBuddy SearchOptions gameButton im_forward_not_setup call_foward_inactive_icon'),('IMWindow','PhotoShare Activities IMTheme im_tb_buzz im_tb_format im_tb_emoticon im_tb_screen_capture im_tb_audibles'),('','active_tab_middle normal_tab_middle close_hover')]:
 for n in names.split():put('11-'+n.lower().replace('_','-'),common/d/(n+'.png'))
for n in ['expanded','collapsed']:put('11-'+n,common/(n+'.gif'))
for n in ['1','2','3','4','5','6','7','8','9','11','12','14']:
 f=next((p for p in (five/'Media').rglob(n+'.gif')),None);
 if f:put('5-face'+n,f)
 f=eleven/'Media'/'Smileys'/(n+'.gif');
 if f:put('11-face'+n,f)
# Resolve default/variant overrides. Frame halves contain active/inactive non-client areas,
# with different top-cap geometry to the left/right/bottom. Do not scale the whole PNG.
themes={};
for family in ['Purple','Blue Clouds','Icy blue','Rose Prints',*[x.name for x in sorted(skins.iterdir()) if x.name not in ['Default','Purple','Blue Clouds','Icy blue','Rose Prints']]]:
 key={'Purple':'purple','Blue Clouds':'clouds','Icy blue':'ice','Rose Prints':'rose'}.get(family,family.lower().replace(' ','-'))
 d=skins/family;setp='11-'+key+'-';colors=E.parse(str(d/'colors.xml'));col=lambda id:next((v.get('value','').strip().replace('#','') for v in colors.xpath('//*[@id]') if v.get('id')==id),'');css=lambda v:('rgb('+v+')' if ',' in v else '#'+v);themes[key]={'name':family,'paper':css(col('mainwndbackcolor')),'ink':css(col('defaulttextcolor')),'light':css(col('phonetextcolor')),'select':css(col('selection'))};
 tf=d/'theme'/'theme.xml';th=E.parse(str(tf if tf.exists() else common/'theme'/'theme.xml'));spec=th.find('.//style[@id="mainframewindow"]');spec=spec if spec is not None else E.parse(str(common/'theme'/'theme.xml')).find('.//style[@id="mainframewindow"]');vals=[int(a) for a in spec.get('resizemargin_top').split(',')];themes[key].update({'caps':[vals[0],vals[2],int(spec.get('resizemargin').split(',')[0])],'menu':css(col('menu')),'tablist':css(col('tablist_bkgnd'))});
 def path(sub,f):
  p=d/sub/(f+'.png');return p if p.exists() else common/sub/(f+'.png')
 put(setp+'preview',d/'preview.png')
 for typ,f,tr,sides,bt in [('main','mainframewindow',44,4 if key!='clouds' else 2,5),('im','framewindow',28,4,4)]:
  a=img(path('theme',f));
  if typ=='im':
   px=np.array(a);px[(px[:,:,:3]==[255,0,255]).all(axis=2),3]=0;a=I.fromarray(px)
  w,h=a.size;h//=2
  for i,st in enumerate(['on','off']):
   b=a.crop((0,i*h,w,(i+1)*h));put(setp+typ+'-'+st,b.crop((0,0,w,tr)));put(setp+typ+'-side-'+st,b.crop((0,tr,w,h))); 
 for n in ['me_bg','TabLeft','TabRight','TabMenuLeft','SearchBar','SearchBar_background','btn-single-status','DisplayImgOverlay','PluginPanel','BottomPluginEdge']:
  a=img(path('FriendList',n));k=setp+n.lower().replace('_','-');
  if n in ['TabLeft','TabRight']:
   for i,st in [(0,'normal'),(4,'chosen'),(1,'hot')]:put(k+'-'+st,a.crop((0,i*28,a.width,(i+1)*28)))
  elif n in ['TabMenuLeft','btn-single-status']:put(k,a.crop((0,0,a.width,28 if n=='TabMenuLeft' else 12)))
  else:put(k,a)
 put(setp+'menuitem',path('theme','menuitem'));put(setp+'recent',path('images','RecentContact_Icon'));put(setp+'listselect',path('images','bg_selected'))
for key,q in [('5-tray-off',fres/'i572-16.png'),('11-tray',eres/'i203-16.png'),('11-tray-off',eres/'i572-16.png')]:put(key,q)
logo=img(common/'theme'/'Yahoo!_Messenger.png').crop((0,0,79,17));put('11-search-white',logo);tinted=I.new('RGBA',logo.size,'#6a2385');tinted.putalpha(logo.getchannel('A'));put('11-search-purple',tinted)
menus={}
for k,n,ids in [('five','5',[431,204,473,376,546]),('eleven','11',[431,204,625,546,1293,1352])]:
 t=json.loads((R/(k+'-res')/'menus.json').read_text());menus[n]={str(i):t[str(i)] for i in ids}
(D/'data.json').write_text(json.dumps({'menus':menus,'themes':themes,'sizes':size},separators=(',',':')))
