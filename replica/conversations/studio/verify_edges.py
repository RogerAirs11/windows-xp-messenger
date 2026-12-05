"""Small integration checks for the space-saving launcher and media-policy branches. No network.
Audio transport between real users is tested separately by cloud/verify.py; the isolated arrivals
and the one-use NotAllowedError injected here exercise the client without another service.
"""
from pathlib import Path as P
import os,json,hashlib
from playwright.sync_api import sync_playwright,expect
R=P(__file__).resolve().parents[3];src=P(os.environ['YM_STANDALONE']);notes=[];net=[];bad=[]
def ok(t):print('PASS',t,flush=True);notes.append(t)
def until(page, js):
 for _ in range(100):
  if page.evaluate(js):return
  page.wait_for_timeout(45)
 raise AssertionError(js)
with sync_playwright() as a:
 b=a.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':1200,'height':800})
 c.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
 p=c.new_page()
 p.on('pageerror',lambda e:bad.append(str(e)))
 p.set_default_timeout(6000)
 p.goto((R/'versions/researched.html').as_uri()+'#ims')
 p.wait_for_url('**/index.html?solo=1#ims')
 f=p.frame_locator('#stage iframe')
 expect(f.locator('#win-ym11-im')).to_be_visible()
 expect(f.locator('.imwin')).to_have_count(3)
 expect(f.locator('.editionbar')).to_be_hidden()
 ok('The local 387-byte launcher opens the adjacent offline desktop, preserves #ims and hides the edition switch.')
 p.close()
 p=c.new_page()
 p.on('pageerror',lambda e:bad.append(str(e)))
 p.goto(src.resolve().as_uri()+'#desktop')
 expect(p.locator('.imwin')).to_have_count(0)
 p.locator('#win-ym11 .titlebar').click(position={'x':20,'y':8})
 p.evaluate('''window.played=0;document.addEventListener('playing',e=>{if(e.target.tagName==='VIDEO')played++},true);Audibles.arrival('goma_chan', 'base.us.hello.ok_08', 1000)''')
 v=p.locator('.au-live-notice video')
 expect(v).to_be_visible()
 until(p,'played===1&&document.querySelector(".au-live-notice video")?.currentTime>.1')
 p.locator('.au-dismiss').click()
 expect(p.locator('video,.au-live-notice,.imwin')).to_have_count(0)
 ok('With no open conversation, a live arrival plays in a dismissible notice without opening a chat.')
 p.evaluate('''document.documentElement.dataset.dormant='true';Audibles.arrival('goma_chan','base.us.hello.ok_08',1001);document.documentElement.dataset.dormant='false' ''')
 p.wait_for_timeout(110)
 expect(p.locator('video,.au-live-notice')).to_have_count(0)
 assert p.evaluate('played')==1
 ok('An arrival during a dormant desktop is neither played nor queued for later.')
 p.evaluate('''Eras.compareIM();activate('ym11-im');const original=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){if(this.tagName==='VIDEO'){HTMLMediaElement.prototype.play=original;return Promise.reject(new DOMException('Autoplay denied','NotAllowedError'))}return original.call(this)};void 0''')
 w=p.locator('#win-ym11-im')
 w.locator('[data-act=audible]').click()
 w.locator('.au-tile').first.click()
 expect(p.locator('#announce')).to_contain_text('Click the Audible')
 expect(w.locator('[data-au-event]')).to_have_count(1)
 expect(p.locator('video')).to_have_count(0)
 w.locator('[data-au-event]').click()
 until(p,'played===2&&document.querySelector(".im-log video")?.currentTime>.1')
 expect(w.locator('[data-au-event]')).to_have_count(1)
 ok('After an injected browser autoplay refusal, the original card stays in history; a click plays it without resending.')
 assert not bad and not net,(bad,net)
 b.close()
(R/'replica/references/studio/media-policies.json').write_text(json.dumps({'standalone':hashlib.sha256(src.read_bytes()).hexdigest(),'combined':hashlib.sha256((R/'index.html').read_bytes()).hexdigest(),'checks':notes,'externalRequests':net,'jsErrors':bad},indent=2)+'\n')
