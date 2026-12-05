"""Test the actual main URL (including its served bytes). With no URL, mount the Pages artifact under a repo prefix. No accounts or credentials needed.
python tools/check_desktop.py [--url http://127.0.0.1:8080/] [--all-posters] [--proof /external/folder]
"""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from urllib.request import urlopen,Request
import argparse,contextlib,hashlib,io,json,math,shutil,threading
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]; ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--url');ap.add_argument('--proof',type=Path);ap.add_argument('--all-posters',action='store_true');args=ap.parse_args();proof=args.proof
if proof:proof.mkdir(exist_ok=True,parents=True)
sha=lambda b:hashlib.sha256(b).hexdigest();desk=ROOT/'index.html';truth=sha(desk.read_bytes())
@contextlib.contextmanager
def host():
 if args.url:yield args.url;return
 # Like a static Pages project, not a server-side rewrite to the site root.
 class Site(BaseHTTPRequestHandler):
  def do_GET(self):
   if urlsplit(self.path).path not in ('/test-project/','/test-project/index.html'):return self.send_error(404)
   self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(desk.stat().st_size));self.end_headers()
   with desk.open('rb') as f:shutil.copyfileobj(f,self.wfile)
  def log_message(self,*args):pass
 s=ThreadingHTTPServer(('127.0.0.1',0),Site);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
 try:yield 'http://127.0.0.1:'+str(s.server_port)+'/test-project/'
 finally:s.shutdown();s.server_close();t.join(5)
def screen(loc,name):
 if proof:Image.open(io.BytesIO(loc.screenshot())).convert('RGB').save(proof/(name+'.webp'),quality=90,method=4)
def inner(p):
 slot=p.locator('#stage iframe:not([hidden])');expect(slot).to_have_count(1,timeout=40000);return slot.element_handle().content_frame()
def start(f,key):
 f.locator('#start').click();expect(f.locator('#startmenu')).to_be_visible();f.locator('[data-start="'+key+'"]').click()
def metrics(cell):
 return cell.evaluate('''c=>{const s=c.closest('.im-audibles'),a=c.getBoundingClientRect(),t=c.querySelector('.au-tile').getBoundingClientRect(),d=s.querySelector('.au-row').getBoundingClientRect(),l=s.querySelector('.au-lane').getBoundingClientRect(),e=s.getBoundingClientRect(),b=c.querySelector('.au-cue').getBoundingClientRect();return {art:a.height,tile:t.height,lane:l.height,shelf:e.height,railLeft:b.left-a.left,railRight:a.right-b.right,railBottom:a.bottom-b.bottom,railHeight:b.height,belowInLane:l.bottom-a.bottom,belowInShelf:e.bottom-a.bottom,belowInRow:d.bottom-a.bottom,badgeInside:b.left>=a.left-.01&&b.right<=a.right+.01&&b.top>=a.top-.01&&b.bottom<=a.bottom+.01}}''')
def photo(cell):
 cell.locator('img').evaluate('i=>i.decode()');arr=np.asarray(Image.open(io.BytesIO(cell.screenshot())).convert('RGB')).astype(int)[:,2:-2];ink=arr.min(2)<240
 # A ring around a selected item is a UI frame, not proof of cartoon ink.
 for c in ([118,149,173],[236,234,228],[239,238,232],[186,185,174]):ink&=(np.abs(arr-c).max(2)>5)
 rows=np.where(ink.any(1))[0];assert len(rows);return int(len(arr)-rows[-1]-1)
def flag_geometry(m):
 assert 27<=m['art']<=38 and m['shelf']<=m['art']+2.05 and max(abs(m[k]) for k in ['railLeft','railRight','railBottom'])<.025 and 8<=m['railHeight']<=10.05 and abs(m['art']-m['tile'])<.05 and abs(m['belowInLane'])<.05 and -.01<=m['belowInShelf']<=1.05 and -.01<=m['belowInRow']<=1.05 and m['badgeInside'],m
facts={'combinedSHA256':truth,'errors':[]};album={r['id'] for r in json.loads((ROOT/'replica/conversations/media/audibles.json').read_text())};
with host() as base,sync_playwright() as a:
 with urlopen(Request(base,headers={'If-Modified-Since':'Wed, 31 Dec 2036 00:00:00 GMT'} if urlsplit(base).port==8080 else {}),timeout=20) as r:
  assert r.status==200 and sha(r.read())==truth;facts['snapshotCacheControl']=r.headers.get('Cache-Control')
  if args.url and urlsplit(base).port==8080:assert 'no-store' in facts['snapshotCacheControl']
 b=a.chromium.launch(args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1280,'height':815},device_scale_factor=1,accept_downloads=True);p=ctx.new_page();p.set_default_timeout(9000);p.on('pageerror',lambda e:facts['errors'].append(str(e)));net=[];p.on('request',lambda rq:net.append(rq.url) if rq.url.startswith(('https:','http:')) else None)
 # Even a browser that last viewed the frozen Memory comparison should boot the current build at /.
 p.add_init_script("try{if(top===self)localStorage.setItem('xp.comparison.edition','1')}catch(e){}");p.goto(base,timeout=65000);f=inner(p);power=f.locator('#power-screen');phases=[]
 for phase in ('splash','post','dmi','loader','welcome','desktop'):
  expect(power).to_have_attribute('data-phase',phase,timeout=14500);phases.append(phase)
  if phase in ('post','splash','loader','welcome'):
   canvas=power.locator('canvas');mode={'post':'720x400','splash':'640x480','loader':'640x480','welcome':'800x600'}[phase];expect(canvas).to_have_attribute('data-signal',mode);assert canvas.evaluate('c=>c.width*3===c.height*4');
   if phase=='post':p.wait_for_timeout(1820);screen(canvas,'post')
  if phase=='loader':
   canvas=power.locator('canvas');samples=[]
   for _ in range(6):samples.append(canvas.evaluate("c=>c.getContext('2d').getImageData(258*c.width/640,354*c.height/480,120*c.width/640,9*c.height/480).data.toString()"));p.wait_for_timeout(118)
   assert len(set(samples))>=3,'No moving XP loader blocks';screen(canvas,'startup')
 facts['coldStartup']=phases;start(f,'replay-boot');expect(power).to_be_visible();power.locator('[data-power=skip]').click();expect(power).to_be_hidden();start(f,'audible-strip');expect(f.locator('.im-audibles')).to_be_visible();print('PASS served file, automatic BIOS → POST → XP loader → Welcome, direct Start replay and Audibles',flush=True)
 facts['sizes']={};facts['shelfBadgeAndPixels']={};allseen={}
 for client,key in [(11,'ym11-im'),(8,'chat-peachy_keen')]:
  if client==8:
   f.evaluate('Eras.compareIM()');f.evaluate('k=>activate(k)',key)
  w=f.locator('#win-'+key)
  if not w.locator('.im-audibles').count():w.locator('[data-act=audible]').click()
  sel=w.locator('.au-group');s=w.locator('.im-audibles');cell=s.locator('.au-cell').first;tile=cell.locator('.au-tile');cue=cell.locator('.au-cue');rows=[];ev=w.locator('[data-au-event]');count=ev.count()
  for W,H in [(480,550),(325,331),(303,287)]:
   f.evaluate('o=>setRect(windows.get(o[0]),{x:20,y:24,w:o[1],h:o[2]})',[key,W,H]);p.mouse.move(1250,10);m=metrics(cell);flag_geometry(m);blank=photo(cell);assert blank<=2,(client,W,blank);assert m['art']==38 if H>500 else True;rows.append([W,H,m,blank]);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';cell.hover();assert cue.evaluate('e=>getComputedStyle(e).opacity')=='1'
  f.evaluate('k=>setRect(windows.get(k),{x:10,y:20,w:480,h:550})',key);sel.select_option('CN · Emotion');cell=s.locator('.au-cell:has([data-au-id="base.cn.emotion.1ganbade"])');tile=cell.locator('.au-tile');cue=cell.locator('.au-cue');p.mouse.move(1250,10);off=photo(cell);m=metrics(cell);flag_geometry(m);assert off<=1,(client,off);cell.hover();screen(w,'chat-'+str(client));screen(s,'strip-'+str(client));cue.click();v=tile.locator('video');expect(v).to_be_visible();v.evaluate("async v=>{for(let k=0;k<100&&(v.currentTime<.05||!v.videoWidth);k++)await new Promise(r=>setTimeout(r,15));if(v.paused||v.currentTime<.05||!v.videoWidth)throw Error('no decoded preview')}");assert ev.count()==count;p.mouse.move(1250,10);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';cell.hover();cue.click();expect(v).to_have_count(0);p.mouse.move(1250,10);assert cue.evaluate('e=>getComputedStyle(e).opacity')=='0';tile.focus();tile.press('Tab');expect(cue).to_be_focused();cue.press('Space');expect(tile.locator('video')).to_be_visible();cue.press('Space');expect(tile.locator('video')).to_have_count(0);assert ev.count()==count;tile.click();expect(ev).to_have_count(count+1);sent=ev.last;sent.hover();assert sent.locator('.au-cue,.au-badge,button').count()==0 and sent.evaluate("e=>['::before','::after'].every(p=>['none','normal'].includes(getComputedStyle(e,p).content))");sent.click();expect(sent.locator('video')).to_be_visible();assert not sent.locator('video').evaluate('v=>v.controls');f.evaluate('Audibles.stop()');facts['sizes'][client]=rows;facts['shelfBadgeAndPixels'][client]={'shelfBelowPicturePx':m['belowInShelf'],'previouslyPaddedPosterBlankRows':off,'pictureHeight':m['art'],'separateKeyboardPreviewAndPictureSend':True,'bareReplayableArtInTranscript':True}
  if args.all_posters and client==11:
   # The actual horizontal sender strip, NOT the library grid. Use every category/page.
   for group in sel.locator('option').all_text_contents():
    sel.select_option(group);p.mouse.move(1250,10)
    for c in s.locator('.au-cell').all():
     c.scroll_into_view_if_needed();flag_geometry(metrics(c));name=c.locator('.au-tile').get_attribute('data-au-id');assert name not in allseen;allseen[name]=photo(c)
   assert set(allseen)==album and max(allseen.values())<=2,sorted(allseen.items(),key=lambda q:-q[1])[:8];facts['stripCatalog']={'entries':len(allseen),'maxArtBottomBlankRows':max(allseen.values()),'blankRowsDistribution':{str(n):list(allseen.values()).count(n) for n in set(allseen.values())}}
 print('PASS normal, narrow and small conversations, whole strip and real local preview vs. send',facts.get('stripCatalog',''),flush=True)
 start(f,'picslink');picker=f.locator('#gif-list');hashes={}
 for idx,slug in ((7,'green-hill-after-school'),(8,'one-more-crate')):
  picker.select_option(str(idx));link=f.locator('#gif-preview a[download]');name=slug+'.gif'
  with p.expect_download(timeout=16000) as dl:link.click()
  file=dl.value;assert file.suggested_filename==name;data=file.path().read_bytes();assert sha(data)==sha((ROOT/'Dance Cards'/name).read_bytes());im=Image.open(io.BytesIO(data));assert im.n_frames==224 and im.size==(600,306);hashes[name]=sha(data)
 facts['downloadsFromSameDesktop']=hashes;assert net==[base],net;assert not facts['errors'],facts['errors'];ctx.close()
 # Zoomed handheld display: the beam is sampled in device pixels, not repeating CSS rows.
 # Reduced motion freezes only the loader, not the functional Sound/Skip controls.
 touch=b.new_context(viewport={'width':393,'height':760},device_scale_factor=1.5,is_mobile=True,has_touch=True,reduced_motion='reduce');tp=touch.new_page();tp.on('pageerror',lambda e:facts['errors'].append(str(e)));tp.set_default_timeout(10000);tp.goto(base,timeout=65000);tf=inner(tp);power=tf.locator('#power-screen');canvas=power.locator('canvas');expect(power).to_have_attribute('data-phase','loader',timeout=22000);tp.wait_for_timeout(280);expect(canvas).to_have_attribute('data-signal','640x480');dims=canvas.evaluate('c=>[c.width,c.height,c.getBoundingClientRect().width,c.getBoundingClientRect().height]');assert dims[0]*3==dims[1]*4 and abs(dims[2]/dims[3]-4/3)<.002 and abs(dims[0]-dims[2]*1.5)<2.2,dims
 blue="c=>c.getContext('2d').getImageData(258*c.width/640,354*c.height/480,120*c.width/640,9*c.height/480).data.toString()";quiet=canvas.evaluate(blue);tp.wait_for_timeout(420);assert canvas.evaluate(blue)==quiet;power.locator('[data-power=skip]').tap();tp.goto(base+'#audibles');rail=tf.locator('.im-audibles:visible').first;c=rail.locator('.au-cell').first;tile=c.locator('.au-tile');cue=c.locator('.au-cue');sent=tf.locator('[data-au-event]');count=sent.count();assert cue.evaluate("e=>getComputedStyle(e).opacity==='0'");tile.tap();expect(c).to_have_attribute('data-touch-preview','');expect(rail.locator('[data-touch-preview]')).to_have_count(1);cue.tap();expect(tile.locator('video')).to_be_visible();cue.tap();expect(tile.locator('video')).to_have_count(0);expect(sent).to_have_count(count);tile.tap();expect(sent).to_have_count(count+1);assert not sent.last.locator('.au-badge,.au-cue,button').count();facts['handheld']={'dpr':1.5,'raster':dims,'staticReducedMotionLoader':True,'previewDistinctFromSend':True};assert not facts['errors'],facts['errors'];touch.close();b.close()
if proof:(proof/'preview.json').write_text(json.dumps(facts,indent=2)+'\n')
print('PASS both exported GIFs are the files offered by XP. No external requests; no JavaScript errors.',flush=True)
