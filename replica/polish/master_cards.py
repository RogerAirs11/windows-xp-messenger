"""Master looping GIFs from the identical poses that drive the live audio-clock SVG.
Needs Node, Pillow, lxml, system Cairo/librsvg. Master tempo is Emerald Hill Zone.
The web player itself never uses the GIF timebase. Run from any working directory."""
from pathlib import Path as P
from lxml import etree as E
from PIL import Image as I
import shutil,os,json,subprocess,ctypes as ct,ctypes.util as cu,io,base64,math,re,sys,zipfile
D=P(__file__).resolve().parent;ROOT=D.parent.parent;OUT=P(os.environ.get('YM_CARD_OUTPUT_DIR',ROOT/'Dance Cards'));OUT.mkdir(parents=True,exist_ok=True);STILLS=P(os.environ.get('YM_CARD_STILLS_DIR',D.parent/'assets/shell'));STILLS.mkdir(parents=True,exist_ok=True);N=48
src='const RFILES='+json.dumps({**{'shell-'+f.stem:'data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() for f in (D.parent/'assets/shell').glob('pad-*.png')},'shell-room-horizon':'data:image/png;base64,'+base64.b64encode((D.parent/'assets/shell/room-horizon.png').read_bytes()).decode(),**{p.stem:'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (D.parent/'assets/shell').glob('room-*.jpg')}})+';\n'+(D/'game-night.js').read_text().replace('/*SEGA_CELS*/{}',(D/'arcade-cels.json').read_text())+'\n'+(D/'choreography.js').read_text().replace('/*ROOM_SET*/null',(D/'set.json').read_text());src+='\nconsole.log(JSON.stringify(Array.from({length:DanceStudio.names.length},(_,k)=>({svg:DanceStudio.markup(k),slug:DanceStudio.slugs[k],bpm:DanceStudio.bpm[1],beats:DanceStudio.beats(k),phases:Array.from({length:k<4?48:k<7?80:224},(_,f)=>DanceStudio.frame(k,DanceStudio.beats(k)*f/(k<4?48:k<7?80:224)))}))));'
data=json.loads(subprocess.check_output(['node'],input=src.encode()));ns='{http://www.w3.org/2000/svg}'
ry=ct.CDLL(cu.find_library('rsvg-2'));ca=ct.CDLL(cu.find_library('cairo'));go=ct.CDLL(cu.find_library('gobject-2.0'));ptr=ct.c_void_p;si=ct.c_int
class Rect(ct.Structure):_fields_=[(v,ct.c_double) for v in ['x','y','width','height']]
def fn(lib,n,result,*arg):
 f=getattr(lib,n);f.restype=result;f.argtypes=arg;return f
handle=fn(ry,'rsvg_handle_new_from_data',ptr,ct.c_char_p,ct.c_size_t,ptr);render=fn(ry,'rsvg_handle_render_document',si,ptr,ptr,ct.POINTER(Rect),ptr);release=fn(go,'g_object_unref',None,ptr);cs=fn(ca,'cairo_image_surface_create',ptr,si,si,si);cc=fn(ca,'cairo_create',ptr,ptr);cp=fn(ca,'cairo_image_surface_get_data',ptr,ptr);cd=fn(ca,'cairo_destroy',None,ptr);sd=fn(ca,'cairo_surface_destroy',None,ptr)
def paint(svg,W=900,H=459):
 h=handle(svg,len(svg),None);assert h;sur=cs(1,W,H);ctx=cc(sur);assert render(h,ctx,ct.byref(Rect(0,0,W,H)),None);raw=ct.string_at(cp(sur),W*H*4);im=I.frombytes('RGB',(W,H),raw,'raw','BGRX').resize((600,306),I.Resampling.LANCZOS);cd(ctx);sd(sur);release(h);return im
def attrs(root):return {x.get('data-rig'):x for x in root.iter() if x.get('data-rig')}
def assign(nodes,phase):
 for n,vals in phase.items():
  for k,v in vals.items():nodes[n].set(k,str(v))
def tween(node,tag,key,values,dur,**extra):
 if all(v==values[0] for v in values):return
 el=E.SubElement(node,ns+tag,attributeName=key,dur=str(dur)+'s',repeatCount='indefinite',**extra);el.set('values',';'.join([*values,values[0]]))
preview='--proof' in sys.argv;proof=[]
for m,card in enumerate(data):
 if '--routine' in sys.argv and card['slug']!=sys.argv[sys.argv.index('--routine')+1]:continue
 if '--games-only' in sys.argv and m<7:continue
 if '--new-only' in sys.argv and m<4:continue
 dom=E.fromstring(card['svg'].encode());nodes=attrs(dom);ph=card['phases'];assign(nodes,ph[0]);first=E.tostring(dom);slug=card['slug'];dur=card['beats']*60/card['bpm'];N=len(ph);frames=[]
 if preview:
  for i in [0,7,18,30]:
   assign(nodes,ph[i]);im=paint(E.tostring(dom));proof.append(im.resize((360,184)))
  continue
 for snapshot in ph:
  assign(nodes,snapshot);frames.append(paint(E.tostring(dom)))
 # Single global palette; no flickering colours in the linework. Variable centisecond delays
 # distribute rounding so four beats total 1.73s, rather than drifting by a full frame/beat.
 mus=I.new('RGB',(300*4,153*3));
 for k in range(12):mus.paste(frames[k*N//12].resize((300,153)),(300*(k%4),153*(k//4)))
 pal=mus.quantize(256,method=I.Quantize.MEDIANCUT)
 if m in (7,8):
  # Reserve moving accent colours. A single whole-room histogram otherwise turns
  # Sonic's shoes and Crash's cuffs into the colour of the earth behind them.
  screen=(217,30,381,141) if m==7 else (265,40,419,157);sub=I.new('RGB',(360,280));detail=I.new('RGB',(192,288))
  for j in range(16):
   frame=frames[(6+j*13)%N];sub.paste(frame.crop(screen).resize((90,70)),((j%4)*90,(j//4)*70));left,top=(224,59) if m==7 else (317,69);detail.paste(frame.crop((left,top,left+48,top+72)),((j%4)*48,(j//4)*72))
  # Retain the charcoal contour, the light side of the fur and the plastic face buttons
  # in the small foreground gestures, rather than quantizing them as room colours.
  wrists=I.new('RGB',(256,160))
  for j in range(8):
   frame=frames[(11+j*27)%N];centres=[(149,253),(460,258)] if m==7 else [(145,262),(454,249)]
   for side,(wx,wy) in enumerate(centres):wrists.paste(frame.crop((wx-32,wy-20,wx+32,wy+20)),((j%4)*64,((j//4)*2+side)*40))
  palette_rgb=mus.quantize(157,method=I.Quantize.MEDIANCUT).getpalette()[:471]+sub.quantize(52,method=I.Quantize.MEDIANCUT).getpalette()[:156]+detail.quantize(22,method=I.Quantize.MEDIANCUT).getpalette()[:66]+wrists.quantize(24,method=I.Quantize.MEDIANCUT).getpalette()[:72];pal=I.new('P',(1,1));pal.putpalette(palette_rgb+palette_rgb[-3:])
 if m in (7,8):
  from indexed_ink import mapper
  quantize=mapper(pal);gs=[quantize(im) for im in frames]
 else:gs=[im.quantize(palette=pal,dither=I.Dither.NONE) for im in frames]
 if m>=7:
  # Keep one unused palette entry for disposal-1 deltas, even on very colourful scenes.
  for idx,gif in enumerate(gs):
   if gif.histogram()[255]:
    swap=gif.point(list(range(255))+[254]);swap.putpalette(pal.getpalette());gs[idx]=swap
 delay=[10*(round((i+1)*dur*100/N)-round(i*dur*100/N)) for i in range(N)];gs[0].save(OUT/(slug+'.gif'),save_all=True,append_images=gs[1:],duration=delay,loop=0,optimize=m>=7,disposal=1);
 exe=shutil.which('gifsicle')
 if exe:subprocess.run([exe,'-O3','--careful','--batch',str(OUT/(slug+'.gif'))],check=True)
 frames[N//4 if m>=7 else 0].save(STILLS/('still-'+slug+'.webp'),quality=89,method=4)
 if m==1:
  for n,box in [('goma',(148,66,289,207)),('peach',(313,67,457,211))]:
   frames[0].crop(box).resize((96,96),I.Resampling.LANCZOS).save(D.parent/'assets'/'indigo'/('pic-'+n+'.png'),optimize=True)
 print(slug,os.stat(OUT/(slug+'.gif')).st_size,sum(delay),flush=True)
 if m!=0:continue
 # Script-free version of the earphone card. Translate/rotate/scale are decomposed
 # to standard SMIL types; transforms share exactly the same coordinates as the live rig.
 assign(nodes,ph[0]);group=E.Element(ns+'g',{'class':'in-motion'});
 for el in list(dom):
  if el.tag not in [ns+'title',ns+'desc']:group.append(el)
 dom.append(group)
 for n,el in nodes.items():
  for attr in ph[0][n]:
   vals=[str(p[n][attr]) for p in ph]
   if len(set(vals))==1:continue
   if attr=='transform' and vals[0].startswith('matrix('):
    A=[list(map(float,v[7:-1].split())) for v in vals];els=[]
    for id,typ in enumerate(['translate','rotate','scale']):
     v=[]
     for a,b,c,d,e,f in A:
      v.append([f'{e} {f}',str(round(math.degrees(math.atan2(b,a)),4)),f'{round(math.hypot(a,b),5)} {round(math.hypot(c,d),5)}'][id]);
     # Constant transforms must still be in the chain when the first replaces base.
     an=E.SubElement(el,ns+'animateTransform',attributeName=attr,type=typ,dur=f'{dur:.6f}s',repeatCount='indefinite',additive='replace' if id==0 else 'sum');an.set('values',';'.join(v+[v[0]]))
   elif attr=='transform' and vals[0].startswith('rotate('):
    # A uniform physical spindle: never interpolate backwards over the wrap.
    E.SubElement(el,ns+'animateTransform',attributeName='transform',type='rotate',dur=f'{dur:.6f}s',repeatCount='indefinite',attrib={'from':'0','to':'2520'})
   elif attr=='transform':
    v=[a.split('(')[1].split(')')[0] for a in vals];tween(el,'animateTransform',attr,v,round(dur,6),type='translate')
   else:tween(el,'animate',attr,vals,round(dur,6))
 style=E.SubElement(dom,ns+'style');style.text='.reduced-print{display:none}@media(prefers-reduced-motion:reduce){.in-motion{display:none}.reduced-print{display:block}}';still=E.SubElement(dom,ns+'image',{'class':'reduced-print','width':'600','height':'306'});still.set('{http://www.w3.org/1999/xlink}href','data:image/svg+xml;base64,'+base64.b64encode(first).decode());(ROOT/'Peach-and-Goma-Music-Room.svg').write_bytes(E.tostring(dom,encoding='utf-8'))
if preview:
 sheet=I.new('RGB',(360*4,184*((len(proof)+3)//4)),'white');[sheet.paste(im,((i%4)*360,(i//4)*184)) for i,im in enumerate(proof)];sheet.save('/tmp/choreography-proof.jpg',quality=95)
elif OUT.resolve()==(ROOT/'Dance Cards').resolve():
 with zipfile.ZipFile(ROOT/'Peach-and-Goma-Dance-Cards.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(OUT.glob('*.gif')):z.write(p,p.name)
