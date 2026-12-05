"""Create a source-to-live comparison. Period thumbnails are enlarged, not claimed pixel-exact.
The native source row uses the actual RGB of opaque resource pixels; coordinates are from Chromium.
"""
from pathlib import Path as P
from PIL import Image as I,ImageDraw as DD,ImageFont as F
from playwright.sync_api import sync_playwright
import numpy as np,io,json
D=P(__file__).resolve().parent;R=D.parent/'references'/'eras';AS=D.parent/'assets'/'eras';R.mkdir(exist_ok=True);mn=F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',11);fs=F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13);fb=F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18);proof={}
with sync_playwright() as a:
 b=a.chromium.launch(args=['--no-sandbox']);pg=b.new_page(offline=True,viewport={'width':1280,'height':800});pg.goto((D.parents[1]/'versions/researched.html').as_uri());pg.evaluate('document.fonts.ready');pg.mouse.move(720,21);p=I.open(io.BytesIO(pg.screenshot())).convert('RGB');p.save(R/'three-clients.webp',quality=94,method=6);
 for n in [5,11]:
  el=pg.locator('#win-ym'+str(n));pg.evaluate('(n)=>activate("ym"+n)',n);
  if n==11:el.locator('.e-marble').click();pg.locator('[data-skin=clouds]').click();
  pg.mouse.move(1250,8);pg.evaluate('document.fonts.ready');cap=I.open(io.BytesIO(el.screenshot())).convert('RGB');meas={};
  def pos(sel):
   return el.locator(sel).first.evaluate('e=>{let r=e.getBoundingClientRect(),w=e.closest(".window").getBoundingClientRect();return [Math.round(r.left-w.left),Math.round(r.top-w.top),r.width,r.height]}')
  def compare(src,sel,h=None):
   im=I.open(AS/(src+'.png')).convert('RGBA');x,y,w,hi=pos(sel);h=h or im.height;v=np.array(im.crop((0,0,im.width,h)));dst=np.array(cap.crop((x,y,x+im.width,y+h)));mask=v[:,:,3]==255;score=float((dst[mask]==v[:,:,:3][mask]).all(axis=1).mean()) if mask.any() else None;meas[src]={'x':x,'y':y,'resourceSize':[im.width,h],'opaquePixels':int(mask.sum()),'exactOpaqueFraction':round(score,5) if score is not None else None};
   if score is not None:assert score>.994,(src,score,x,y)
   else:
    target=el.locator(sel).first;target.evaluate('e=>e.style.visibility="hidden"');base=I.open(io.BytesIO(el.screenshot())).convert('RGBA').crop((x,y,x+im.width,y+h));target.evaluate('e=>e.style.visibility=""');expected=np.array(I.alpha_composite(base,I.fromarray(v)).convert('RGB'));fg=v[:,:,3]>0;delta=np.abs(dst[fg].astype(float)-expected[fg]);meas[src]['meanChannelErrorAfterAlphaCompositing']=round(float(delta.mean()),3);assert delta.mean()<1.1,(src,delta.mean())
  if n==5:
   for key in ['message','chat','mobile','add']:compare('5-button-'+key,'[data-act='+key+'] img');
   ref=I.open(R/'5.6-add.png').convert('RGB');ref=ref.crop((0,0,177,70)).resize((354,140),I.Resampling.NEAREST);running=cap.crop((0,0,300,140));summary=['Four toolbar faces, including their lettering: 48 × 34 source pixels each.','The native tree uses a root, groups and 16 px presence symbols.','Period thumbnail: Add a Friend is open, so the underlying toolbar is inactive.'];pair=[('5.6 INTERFACE / CAPTURE DETAIL',ref),('RUNNING 5.6.0.1358 / ACTIVE',running)];
  else:
   compare('11-yahoo-messenger','.e-logo',17);compare('11-addbuddy','[data-act=add] .e-sprite',17);compare('11-dialpadicon-1','[data-act=dial] .e-sprite',17);meas['MePanel']=pos('.e11-me');meas['two tabs']=pos('.e11-tabs');meas['search strip']=pos('.e11-search');assert meas['MePanel'][3]==59 and meas['two tabs'][3]==28 and meas['search strip'][3]==26;ref=I.open(R/'11.5-buddylist.jpg').convert('RGB').crop((0,0,170,114)).resize((300,201),I.Resampling.NEAREST);running=cap.crop((0,0,300,201));summary=['Blue Clouds shown in both panels. Purple is the default in the reconstruction.','FriendList.xml: 59 px Me panel, 48 px portrait, 28 px tabs, 26 px search row.','The historical account and server material are not reproduced.'];pair=[('MARCH 2012 COVERAGE / CAPTURE DETAIL',ref),('RUNNING 11.5.0.228 / BLUE CLOUDS',running)];
  wide=806;H=70+max(v.height for _,v in pair)+90;img=I.new('RGB',(wide,H),'#f7f4ee');dr=DD.Draw(img);dr.text((16,10),('Yahoo! Messenger 5.6' if n==5 else 'Yahoo! Messenger 11.5')+'   /   evidence sheet',font=fb,fill='#302d39');
  for i,(title,im) in enumerate(pair):
   x=17+i*391;dr.text((x,45),title,font=mn,fill='#675a70');img.paste(im,(x,64));
  for i,text in enumerate(summary):dr.text((17,H-76+22*i),text,font=fs,fill='#413b46');
  img.save(R/('classic-comparison.png' if n==5 else 'eleven-comparison.png'));proof[str(n)]=meas
 (R/'native-measurements.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=1));b.close()
