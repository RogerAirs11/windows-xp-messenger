"""Cut the sibling shipping 8.0 Maverick Blue skin by the same native coordinates as Indigo."""
from pathlib import Path as P
from PIL import Image as I
import numpy as np,sys
D=P(__file__).resolve().parent;S=P(sys.argv[1] if len(sys.argv)>1 else '/tmp/ymnamed/%YCOMMON_DIR%/Graphics/Maverick');out=D.parent/'assets'/'eras';names=[]
def g(key,src,box=None):
 im=I.open(S/src).convert('RGBA');v=np.array(im.crop(box) if box else im);v[(v[:,:,:3]==[255,0,255]).all(axis=2),3]=0;I.fromarray(v).save(out/('8-mav-'+key+'.png'),optimize=True);names.append(key)
for y,tail in [(0,''),(28,'-i')]:
 for n,x,w in [('',0,97),('-capl',0,48),('-mid',48,26),('-capr',74,23)]:g('top'+tail+n,'border_top.bmp',(x,y,x+w,y+28))
for k,src in [('left','left'),('right','right')]:
 for t,x in [('',0),('-i',6)]:g(k+t,'border_'+src+'.bmp',(x,0,x+6,76))
for tail,y in [('',0),('-i',6)]:g('bottom'+tail,'border_bot.bmp',(0,y,79,y+6))
for n,y in [('close',1),('max',43),('restore',64),('min',85)]:
 for st,x in [('',1),('-h',23),('-p',45),('-i',89)]:g(n+st,'capbuttons.bmp',(x,y,x+19,y+20))
for n in ['pab_add1','pab_mlist1_on','pab_mlist1_off','pab_abook_on','pab_abook_off','typedown','pushbuttons','search_bang','scroll_buttons','scroll_vhandle','scroll_gripv','tab_border','menubar','silver_bg','menuitem']:g(n,n+'.bmp')
for n in ['title','title_hover','headerbg','slotborder','slotborder_we','grabbie','subhdrbg','subhdrbg_cls','subhdrbg_hover']:g(n,n+'.png')
for k,s,b in [('menu-h','menubar_states',(0,0,20,20)),('menu-p','menubar_states',(20,0,40,20)),('menu-line','menuitem',(0,21,90,23)),('menu-selected','menuitem',(0,0,90,20)),('menu-edge','menu_bg',(0,0,125,86)),('scroll-bed','scroll_vbg',(0,0,16,17)),('scroll-handle-h','scroll_vhandle',(32,0,48,25)),('scroll-handle-p','scroll_vhandle',(64,0,80,25)),('thumbgrip','scroll_gripv',(0,0,16,15)),('thumb-normal','scroll_vhandle',(0,0,16,25))]:g(k,s+'.bmp',b)
for st,y in [('normal',0),('hover',30),('focus',60)]:g('typed-'+st,'typedown.bmp',(0,y,60,y+30))
for i,st in enumerate(['n','d','h','p','ph','def']):g('push-'+st,'pushbuttons.bmp',(20*i,0,20*i+20,22))
g('preview','preview_mavblue.jpg');(D/'maverick.css').write_text(':root[data-ym8skin="maverick"] .indigo,:root[data-ym8skin="maverick"] .ym-native-menu:not([data-era]){'+''.join('--a-'+n+':var(--a-era-8-mav-'+n+');' for n in names if n!='preview')+'}\n:root[data-ym8skin="maverick"] .indigo,:root[data-ym8skin="maverick"] .indigo :is(.wcontent,.r-client,.menubar,.dialogfoot,.r-phones,.r-rack,.r-websearch){background-color:#e7eff5}:root[data-ym8skin="maverick"] .indigo .groupbutton{color:#4070c4}:root[data-ym8skin="maverick"] .indigo .contact.sel{background:#7aa2d9}\n.ym8-skin-options{display:flex;gap:5px;padding:0 0 8px}.ym8-skin-options button{flex:1;min-width:0;padding:4px;border:1px solid transparent}.ym8-skin-options button[aria-pressed=true]{background:#dce4ef;border-color:#7b79c7}.ym8-skin-options img{display:block;width:100%;height:auto;margin:0 0 4px}\n')
