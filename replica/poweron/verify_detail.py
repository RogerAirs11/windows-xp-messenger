"""Use real rendered pixels/ink, intrinsic image sizes, row landmarks and the browser font backend.
YM_STANDALONE=/path/researched.html python replica/poweron/verify_detail.py
"""
from pathlib import Path as P
from playwright.sync_api import sync_playwright,expect
from PIL import Image as I
import os,json,io,numpy as np,hashlib
D=P(__file__).resolve().parent;root=D.parents[1];R=D.parent/'references/poweron';R.mkdir(exist_ok=True);src=P(os.environ['YM_STANDALONE']);F=json.loads((D.parent/'conversations/layout.json').read_text())['faces']['11'];defs={x[2]:x[3:5] for x in F};themes=list(json.loads((D.parent/'eras/data.json').read_text())['themes']);facts={};errors=[];net=[]
def snap(loc):return I.open(io.BytesIO(loc.screenshot())).convert('RGB')
def lum(rgb):
 a=np.asarray(rgb)/255;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722])
def colors(loc):
 raw=loc.screenshot();pix=np.asarray(I.open(io.BytesIO(raw)).convert('RGB'));vals=loc.evaluate("e=>{let g=document.createElement('canvas').getContext('2d');g.fillStyle=getComputedStyle(e).color;g.fillRect(0,0,1,1);return Array.from(g.getImageData(0,0,1,1).data).slice(0,3)}");hist=pix[2:-2,2:-2].reshape((-1,3));bg=np.median(hist,axis=0);a,b=sorted([lum(vals),lum(bg)]);ratio=float((b+.05)/(a+.05));ink=((hist.astype(float)-vals)**2).mean(axis=1)<1600;assert ratio>=4.5 and np.count_nonzero(ink)>=6,(loc.inner_text(),vals,bg,ratio,int(ink.sum()));return round(ratio,2)
with sync_playwright() as t:
 b=t.chromium.launch(args=['--no-sandbox']);c=b.new_context(offline=True,viewport={'width':1280,'height':820},device_scale_factor=1);p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None);p.goto(src.resolve().as_uri()+'#ims',timeout=40000);p.evaluate('document.fonts.ready');p.set_default_timeout(7000);m=p.locator('#popmenu');w=p.locator('#win-ym11-im');face=w.locator('[data-act=face]');p.evaluate("activate('ym11-im')");
 def inspect(selector):
  rows=m.locator(selector).evaluate_all('''async es=>{await Promise.all(es.map(b=>b.querySelector('img').decode()));return es.map(b=>{let i=b.querySelector('img'),r=i.getBoundingClientRect(),s=b.getBoundingClientRect(),g=b.closest('#popmenu').getBoundingClientRect();return {id:+(b.dataset.fid||b.querySelector('picture').dataset.fid),size:[r.width,r.height],nat:[i.naturalWidth,i.naturalHeight],xy:[r.left,r.top],pad:[s.width-r.width,s.height-r.height],format:i.currentSrc.slice(5,14),inside:r.x>=g.x&&r.right<=g.right&&r.y>=g.y&&r.bottom<=g.bottom}})}''');
  for v in rows:
   assert v['size']==v['nat']==defs[v['id']] and all(q==int(q) for q in v['xy']) and max(v['pad'])<=4 and min(v['pad'])>=0 and v['inside'],v
  return rows
 for reduced in [False,True]:
  p.emulate_media(reduced_motion='reduce' if reduced else 'no-preference');face.click();col=[]
  for j in range(3):
   rows=inspect('.yp-grid .yp-cell');assert all(v['format']==('image/png' if reduced else 'image/gif') for v in rows);col+=rows
   if j==2:
    wide=next(v for v in col if v['size'][0]==95);tile=m.locator(f'.yp-grid [data-fid="{wide["id"]}"]');tile.hover();m.screenshot(path=R/'all-widths.png');tile.click();face.click();v=inspect('.yp-recent .yp-cell');assert v[0]['size']==[95,18];m.press('Escape')
   else:m.locator('.yp-next').click()
  assert len(col)==117==len({v['id'] for v in col});facts['still' if reduced else 'moving']={'tiles':len(col),'widest':max(v['size'][0] for v in col),'tallest':max(v['size'][1] for v in col),'maxTotalPadding':max(max(v['pad']) for v in col)}
 face.click(modifiers=['Shift']);ids=[]
 for j in range(3):
  ids.extend(v['id'] for v in inspect('.fs-grid button[data-code]'))
  if j<2:m.locator('[data-page="1"]').click()
 assert len(set(ids))==117;m.locator('input').press('Escape');print('PASS all 117 native canvases, all three pages, wide recent tile, extended palette, reduced motion and integer origin.');p.emulate_media(reduced_motion='no-preference')
 # Backend font proof (not just a CSS font-family string). Track actual painted start letters and flag.
 cdp=c.new_cdp_session(p);cdp.send('DOM.enable');cdp.send('CSS.enable');doc=cdp.send('DOM.getDocument')['root']['nodeId'];nid=cdp.send('DOM.querySelector',{'nodeId':doc,'selector':'#start>span'})['nodeId'];fonts=cdp.send('CSS.getPlatformFontsForNode',{'nodeId':nid})['fonts'];assert len(fonts)==1 and fonts[0]['isCustomFont'] and 'Franklin' in (fonts[0]['familyName']+fonts[0].get('postScriptName','')),fonts
 start=p.locator('#start');p.mouse.move(1,80);im=snap(start);im.save(R/'start.png');ar=np.asarray(im);mask=(ar[:,:,0]>218)&(ar[:,:,1]>218)&(ar[:,:,2]>218);mask[:,:31]=False;y,x=np.nonzero(mask);ink=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)];rct=start.evaluate("e=>{let r=e.getBoundingClientRect(),i=e.querySelector('img').getBoundingClientRect();return [i.x-r.x,i.y-r.y,i.width,i.height]}");f=I.open(D.parent/'assets/luna/start-flag.png').getchannel('A').getbbox();flag=[rct[0]+f[0],rct[1]+f[1],rct[0]+f[2],rct[1]+f[3]];assert abs((ink[1]+ink[3])/2-15)<=1 and abs((flag[1]+flag[3])/2-15)<=1,(ink,flag);facts['start']={'font':fonts,'letterInk':ink,'flagInk':flag,'button':list(im.size)};print('PASS actual font and paint',facts['start'])
 # Compare label baselines / left edges in every arrangement, not the centered design-time dialog statics.
 addresses=[]
 for n,win,options,q in [(5,'ym5-im-peachy_keen',['standard'],'.from-id'),(8,'chat-peachy_keen',['period','compact','names'],'.im8-from')]:
  w=p.locator('#win-'+win);p.evaluate('(id)=>activate(id)',win)
  for mode in options:
   if n==8:p.evaluate('m=>Profiles.set(8,m)',mode)
   for width in ([424,315] if n==5 else [464,315]):
    p.evaluate('([id,w])=>setRect(windows.get(id),{x:55,y:65,w,h:410})',[win,width]);v=w.locator(q).evaluate('''e=>{let W=e.closest('.window').getBoundingClientRect(),el=e.closest('.imwin'),a=e.children[0].getBoundingClientRect(),b=e.children[1].getBoundingClientRect(),f=el.querySelector('textarea').getBoundingClientRect(),t=el.querySelector('input[name=to]')?.getBoundingClientRect();return {x:a.x-W.x,y:a.y-W.y,dy:b.y-a.y,gap:b.x-a.right,toSpace:t?a.x-t.right:null,above:f.top-b.bottom,composerLeft:a.x-f.x}}''');assert abs(v['dy'])<.01 and 3<=v['gap']<=9 and (v['toSpace']>=4 and 145<v['x']<196 if n==5 else -1<=v['composerLeft']<=4 and 0<=v['above']<=5),(n,mode,width,v);addresses.append([n,mode,width,v]);
    if width>400 and mode in ('standard','period'):w.screenshot(path=R/f'sender-{n}.png')
 facts['sendAs']=addresses;print('PASS sender rail in 8 layouts')
 # Main and IM menubars share skin colors, but can have different inherited ink. Click the real owner,
 # move the mouse off it while leaving the popup open, then measure active ink vs the actual surface.
 scores={}
 def measure(id,key):
  p.evaluate('(id)=>activate(id)',id);w=p.locator('#win-'+id);button=w.locator('.menubar [data-menu]').first;button.hover();h=colors(button);button.click();expect(m).to_be_visible();p.mouse.move(2,35);expect(button).to_have_class(__import__('re').compile('menuon'));a=colors(button);scores[key]=[h,a];p.evaluate('hidePopup()');
 for id in ['ym5','ym5-im-peachy_keen','ym','chat-peachy_keen']:measure(id,id)
 p.evaluate("activate('ym')");p.locator('#win-ym [data-menu=Messenger]').click();m.locator('[data-cmd="46152"]').first.click();p.locator('[data-skin8=maverick]').click();p.locator('#win-dialog .dialogfoot button.default').click();measure('ym','Maverick/main');measure('chat-peachy_keen','Maverick/chat')
 for key in themes:
  p.evaluate("activate('ym11')");p.locator('#win-ym11 .e-marble').click();s=m.locator('[data-skin="'+key+'"]');
  while not s.count():
   if m.locator('[data-step="1"]').is_disabled():m.locator('[data-step="-1"]').click()
   else:m.locator('[data-step="1"]').click()
  s.click();measure('ym11','main/'+key);measure('ym11-im','chat/'+key)
 facts['contrastHoverAndOpen']=scores;print('PASS real hover/open ink on',len(scores),'bars; lowest measured ratio',min(min(v) for v in scores.values()));facts['standaloneSHA256']=hashlib.sha256(src.read_bytes()).hexdigest();assert not errors and not net,(errors,net);(R/'interface.json').write_text(json.dumps(facts,indent=2)+'\n');b.close()
