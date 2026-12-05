"""Measure painted icon extents, not just the CSS boxes: take a paired raster with the icons hidden but every background in place. At 100%, in three window configurations."""
from pathlib import Path as P
from PIL import Image as I
import os,io,numpy as np,hashlib,json
from playwright.sync_api import sync_playwright
D=P(__file__).resolve().parent;R=D.parent/'references/finishing';R.mkdir(exist_ok=True);stand=P(os.environ['YM_STANDALONE']);root=D.parents[1];rep={};sha=lambda b:hashlib.sha256(b).hexdigest();
with sync_playwright() as a:
 b=a.chromium.launch(args=['--no-sandbox'])
 for key,width,height,comp in [('desk',1280,826,False),('compare',1054,718,True),('compact',390,661,True)]:
  p=b.new_page(offline=True,viewport={'width':width,'height':height});p.goto((root/'index.html' if comp else stand).resolve().as_uri()+'#ims',timeout=40000);f=p.frames[-1];f.locator('.im11').wait_for();p.mouse.move(4,50);f.evaluate('document.fonts.ready');bar=f.locator('#taskbar');start=f.locator('#start');T=bar.bounding_box()['y'];
  def raster():return I.open(io.BytesIO(bar.screenshot())).convert('RGB')
  col={}
  for mode in ['normal','hot','down','focus']:
   if mode=='hot':start.hover()
   elif mode=='down':p.mouse.down()
   elif mode=='focus':p.mouse.up();f.evaluate('hideStart()');p.mouse.move(4,50);p.keyboard.press('Tab');start.focus()
   v=raster();col[mode]=[v.getpixel((0,y)) for y in [0,1,10,15,27,29]];assert all(g>bl for r,g,bl in col[mode]),(key,mode,col[mode]);v.crop((0,0,100,30)).save(R/(key+'-start-'+mode+'.png'))
  start.evaluate('e=>e.blur()');p.mouse.move(4,50);p.wait_for_timeout(70);im=raster();im.save(R/(key+'-bar.png'));dims=f.evaluate('''()=>[...document.querySelectorAll('#tasks .task,#tray .trayicon')].filter(b=>b.clientWidth).map(b=>{const r=b.getBoundingClientRect(),q=b.querySelector('img').getBoundingClientRect(),bar=b.closest('#taskbar').getBoundingClientRect(),s=document.querySelector('#tasks').getBoundingClientRect();return {role:b.id||'task',ic:b.dataset.taskIcon||'',icon:[q.left-bar.left,q.top-bar.top,q.width,q.height],button:[r.left-bar.left,r.top-bar.top,r.width,r.height],partial:b.matches('.task')&&(q.left<s.left||q.right>s.right)}})''');style=f.add_style_tag(content='#tasks .task img,#tray .trayicon img{visibility:hidden!important}');baseline=raster();style.evaluate('e=>e.remove()');diff=(np.abs(np.array(im,dtype=int)-np.array(baseline,dtype=int)).max(axis=2)>10);measure=[];last=None
  for colid,x in enumerate(dims):
   if x['partial']:continue
   left,top,w,h=x['icon'];bx,by,bw,bh=x['button'];assert left==int(left) and top==int(top) and w==h==14 and top+h/2==(14 if x['ic']=='era5' else 15),(key,x);px=int(left);py=int(top);ys,xs=np.nonzero(diff[py:py+14,px:px+14]);assert len(xs)>16,(key,x);lx,rx,ly,ry=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1;drift=[(lx+rx)/2-7,py+(ly+ry)/2-15];assert max(map(abs,drift))<=.5,(key,x,drift);row={'item':x['role'],'imageXY':[px,py],'paintedOffset':drift,'inkBounds':[lx,ly,rx,ry]};measure.append(row)
   if x['role']!='task':
    assert abs(px+7-(bx+bw/2))<=.01,(key,x);step=(16 if width<=570 else 20);assert last is None or px-last==step,(key,last,x);last=px
  rep[key]={'viewport':[width,height],'startLeftRGB':col,'icons':measure};print(key,len(measure),'all icons centered; paint offsets',[(v['item'],v['paintedOffset']) for v in measure]);p.close()
 b.close()
(R/'shell.json').write_text(json.dumps({'standalone':sha(stand.read_bytes()),'combined':sha((root/'index.html').read_bytes()),'rasterThreshold':10,'results':rep},indent=2)+'\n')
