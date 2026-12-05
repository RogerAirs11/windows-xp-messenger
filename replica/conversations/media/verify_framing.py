"""Pixel + pointer acceptance for the shipped combined desktop (not a mock gallery).
YM_COMBINED overrides index.html, YM_PROOF_DIR overrides references/at-the-controls.
Use a real offline Chromium. INK is measured on the idle screenshot BEFORE revealing the button.
"""
from pathlib import Path as P
import io,os,json,hashlib,math
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright,expect
H=P(__file__).resolve().parent;root=H.parents[2];src=P(os.getenv('YM_COMBINED',root/'index.html')).resolve();out=P(os.getenv('YM_PROOF_DIR',root/'replica/references/at-the-controls'));out.mkdir(parents=True,exist_ok=True)
net=[];errors=[];facts={};ident='base.cn.emotion.1ganbade';lib={a['id']:a for a in json.loads((H/'audibles.json').read_text())};sel='[data-au-id="'+ident+'"]';asset=root/'replica/assets/audibles';facts['combinedSHA256']=hashlib.sha256(src.read_bytes()).hexdigest()
def wait_movie(slot):
 v=slot.locator('video');expect(v).to_be_visible();v.evaluate("async v=>{for(let i=0;i<80&&(!v.videoWidth||v.currentTime<.045);i++)await new Promise(r=>setTimeout(r,16));if(!v.videoWidth||v.paused)throw Error('No decoded playback')} ");return v
def capture(el):return np.asarray(Image.open(io.BytesIO(el.screenshot())).convert('RGB'))
def measure(cell):
 pic=cell.locator('[data-au-id]');id=pic.get_attribute('data-au-id');r=cell.bounding_box();button=cell.locator('.au-cue');br=button.bounding_box() if button.count() else None;img=capture(cell);ink=img.min(2)<240
 # Exclude the edge only where it is the blue selection outline or the outer tray colour.
 for rgb in [(118,149,173),(236,234,228),(170,168,164)]:ink&=(np.abs(img.astype(int)-rgb).max(2)>4)
 if pic.get_attribute('aria-pressed')=='true':ink[-1]=ink[-2];ink[0]=ink[1]
 rows=np.where(ink[:,1:-1].any(1))[0];assert len(rows)>0
 off=len(ink)-1-int(rows[-1]);rails=None
 if br:
  rails=round(max(abs(br['x']-r['x']),abs(br['width']-r['width']),abs(br['y']+br['height']-r['y']-r['height'])),4);assert rails<.025 and br['height']<=10.02
 return {'id':id,'bottomBlankRows':off,'railError':rails,'artWidth':round(r['width'],2),'artHeight':round(r['height'],2)}
def tick(ctx,p):
 ctx.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None);p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(7000)
def frame(p,anchor):
 p.goto(src.as_uri()+'#'+anchor,timeout=60000);slot=p.locator('#stage iframe').first;slot.wait_for();f=slot.element_handle().content_frame();expect(f.locator('.im-audibles' if anchor=='audibles' else '.im11')).to_be_visible(timeout=30000);return f
with sync_playwright() as a:
 b=a.chromium.launch(args=['--no-sandbox']);ctx=b.new_context(offline=True,viewport={'width':1200,'height':810},device_scale_factor=1);p=ctx.new_page();tick(ctx,p);f=frame(p,'ims');sizes=[]
 for n,k in [(8,'chat-peachy_keen'),(11,'ym11-im')]:
  f.evaluate('k=>activate(k)',k);w=f.locator('#win-'+k);w.locator('[data-act=audible]').click();s=w.locator('.im-audibles');s.locator('.au-group').select_option('CN · Emotion');cell=s.locator('.au-cell:has('+sel+')');cue=cell.locator('.au-cue');tile=cell.locator('.au-tile');events=w.locator('[data-au-event]');start=events.count();
  for W,Hh in [(464,500),(327,320),(303,287)]:
   f.evaluate('a=>setRect(windows.get(a[0]),{x:20,y:25,w:a[1],h:a[2]})',[k,W,Hh]);cell.scroll_into_view_if_needed();p.mouse.move(1150,18);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';m=measure(cell);assert m['bottomBlankRows']<=1 and m['railError']==0,m;cell.hover();assert cue.evaluate('e=>getComputedStyle(e).opacity')=='1';p.mouse.move(1150,18);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';sizes.append([n,W,m])
  f.evaluate('k=>setRect(windows.get(k),{x:65,y:30,w:480,h:540})',k);cell.hover();s.screenshot(path=out/f'hover-{n}.png');cue.click();v=wait_movie(tile);expect(cue).to_have_attribute('aria-pressed','true');assert events.count()==start;p.mouse.move(1150,18);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';cell.hover();cue.click();expect(cell.locator('video')).to_have_count(0);p.mouse.move(1150,18);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';
  # Real keyboard focus reveals the secondary button without a mouse or a send event.
  tile.focus();tile.press('Tab');expect(cue).to_be_focused();assert cue.evaluate('e=>getComputedStyle(e).opacity')=='1';cue.press('Space');wait_movie(tile);cue.press('Space');expect(s.locator('video')).to_have_count(0);assert events.count()==start
  s.locator('.au-more').click();d=f.locator('.aud-library');query=d.get_by_role('searchbox');query.fill(ident);res=d.locator('.au-result');expect(res).to_have_count(1);p.mouse.move(1150,18);m=measure(res);tr=d.locator('.au-tiles').bounding_box();rr=res.bounding_box();after=round(tr['y']+tr['height']-rr['y']-rr['height'],2);assert after<=1.1 and m['bottomBlankRows']<=1 and m['railError'] is None,(after,m);res.hover();d.screenshot(path=out/f'one-result-{n}.png');assert not res.locator('.au-cue').count();ctl=d.locator('.au-large');ctl.click();v=wait_movie(ctl);assert events.count()==start
  # Freeze a DECODED middle movie frame. Check pixels with the overlay factored out, not a
  # clientHeight assertion. A hidden control for this capture must not alter layout.
  v.evaluate("async v=>{v.pause();await new Promise(r=>{v.addEventListener('seeked',r,{once:true});v.currentTime=v.duration*.46});await new Promise(requestAnimationFrame)}");raw=capture(ctl);ink=raw.min(2)<235;ink[:,-1]=False;ink[:,0]=False;ink&=(np.abs(raw.astype(int)-[118,149,173]).max(2)>4);last=np.where(ink.any(1))[0][-1];assert raw.shape[0]-1-last<=2,(n,last,raw.shape);ctl.click();expect(res.locator('video')).to_have_count(0);d.locator('.au-large').click();wait_movie(d.locator('.au-large'));d.locator('.au-large').click();expect(d.locator('video')).to_have_count(0)
  query.fill('no-matches-at-all-zz11');expect(d.locator('.cm-empty')).to_be_visible();d.locator('[data-au-clear]').click();expect(d.locator('.au-result')).to_have_count(24)
  if n==11:
   actual=[];p.mouse.move(1150,18)
   while True:
    for cell2 in d.locator('.au-result').all():
     cell2.scroll_into_view_if_needed();actual.append(measure(cell2))
    nxt=d.locator('[data-p="1"]');
    if nxt.is_disabled():break
    nxt.click();p.mouse.move(1150,18)
   assert set(a['id'] for a in actual)==set(lib) and len(actual)==147;slow=max(actual,key=lambda x:x['bottomBlankRows']);assert slow['bottomBlankRows']<=2 and all(v['railError'] is None for v in actual),slow
   facts['allResults']={'entries':len(actual),'uniquePosters':len({a['key'] for a in lib.values()}),'maxBottomBlankRows':slow['bottomBlankRows'],'libraryHasNoOverlay':True,'byBlankRowCount':{str(i):sum(x['bottomBlankRows']==i for x in actual) for i in range(slow['bottomBlankRows']+1)}}
  query.fill(ident);res.locator('.au-tile').click();expect(d).to_be_visible();assert events.count()==start;f.locator('.window:has(.aud-library) .dialogfoot').get_by_role('button',name='Send Audible',exact=True).click();expect(events).to_have_count(start+1);replay=events.last;replay.hover();assert not replay.locator('.au-cue,.au-badge,button').count();replay.click();wait_movie(replay);f.evaluate('Audibles.stop()');tile=w.locator('.au-lane '+sel);tile.click();expect(events).to_have_count(start+2);f.evaluate('Audibles.stop()');facts['libraryBottomInset'+str(n)]=after
 facts['stripScreens']=sizes;ctx.close();print('PASS both editions, six real shelf sizes, all result images, decoded playback, keyboard focus, independent preview/select/send',flush=True)
 ctx=b.new_context(offline=True,viewport={'width':390,'height':736},has_touch=True,is_mobile=True,device_scale_factor=1);p=ctx.new_page();tick(ctx,p);f=frame(p,'audibles');s=f.locator('.im-audibles');cell=s.locator('.au-cell').first;cue=cell.locator('.au-cue');tile=cell.locator('.au-tile');assert cue.evaluate("e=>matchMedia('(hover:none)').matches&&getComputedStyle(e).opacity==='0'");tile.tap();expect(cell).to_have_attribute('data-touch-preview','');assert cue.evaluate("e=>getComputedStyle(e).opacity==='1'");cue.tap();wait_movie(cell);cue.tap();expect(cell.locator('video')).to_have_count(0);expect(f.locator('[data-au-event]')).to_have_count(0);tile.tap();expect(f.locator('[data-au-event]')).to_have_count(1);s.locator('.au-more').tap();d=f.locator('.aud-library');d.get_by_role('searchbox').fill(ident);res=d.locator('.au-result');res.locator('.au-tile').tap();expect(d).to_be_visible();big=d.locator('.au-large');big.tap();wait_movie(big);big.tap();expect(d.locator('video')).to_have_count(0);d.screenshot(path=out/'phone-library.png');assert not errors and not net,(errors,net);facts.update(touch={'viewport':[390,736],'firstTapRevealsOnlyThisRail':True,'previewStopsWithoutSend':True,'secondPictureTapSendsOnce':True,'libraryTapOnlySelects':True},jsErrors=errors,networkRequests=net);b.close()
(out/'framing.json').write_text(json.dumps(facts,indent=2)+'\n');print(json.dumps(facts['allResults']),flush=True)
