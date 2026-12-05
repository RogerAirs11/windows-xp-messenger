"""Recreate the loupe proofs from the running offline replica, not from mockup art.
Requires Playwright/Chromium, OpenCV, numpy and Pillow; the main build needs none of these tests."""
from pathlib import Path as P
import tempfile,cv2,numpy as np,json
from PIL import Image as I,ImageDraw as ID,ImageFont as IF
from playwright.sync_api import sync_playwright
D=P(__file__).resolve().parent.parent;OUT=D/'references'/'loupe';OUT.mkdir(exist_ok=True);td=tempfile.TemporaryDirectory();T=P(td.name);L=D/'assets'/'luna';F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B=F.replace('.ttf','-Bold.ttf');ft=IF.truetype(F,12) if P(F).exists() else IF.load_default();fb=IF.truetype(B,14) if P(B).exists() else IF.load_default()
def board(w,h,title):
 im=I.new('RGB',(w,h),'#f6f2eb');d=ID.Draw(im);d.text((14,10),title,font=fb,fill='#403944');return im,d
with sync_playwright() as pw:
 browser=pw.chromium.launch();p=browser.new_page(viewport={'width':1100,'height':770},offline=True);p.goto((D.parent/'versions/researched.html').as_uri());p.evaluate('document.fonts.ready');p.evaluate('showOriginalDimensions()');p.mouse.move(1040,7);p.locator('#win-ym').screenshot(path=T/'june.png');p.locator('#start').screenshot(path=T/'start-normal.png');p.locator('#start').hover();p.locator('#start').screenshot(path=T/'start-hot.png');p.mouse.down();p.locator('#start').screenshot(path=T/'start-down.png');p.mouse.up();p.keyboard.press('Escape');p.locator('#quickie').click();p.mouse.move(1050,650);p.locator('#win-ie .titlebar').screenshot(path=T/'luna-normal.png');p.locator('#win-ie .winc.max').hover();p.locator('#win-ie .titlebar').screenshot(path=T/'luna-hot.png');p.mouse.down();p.locator('#win-ie .titlebar').screenshot(path=T/'luna-down.png');p.mouse.up();p.mouse.move(1050,650);p.locator('#win-ie .titlebar').screenshot(path=T/'luna-restore.png');browser.close()
ref=I.open(D/'references/june2006.jpg').convert('RGB');run=I.open(T/'june.png').convert('RGB');im,d=board(946,350,'INDIGO  /  Original screenshot and interactive reconstruction at 2×');
for i,(name,src) in enumerate([('JUNE 2006  ·  period capture',ref),('REPLICA  ·  same window size, different account',run)]):
 x=13+i*468;d.text((x,39),name,font=ft,fill='#665967');im.paste(src.crop((0,0,227,143)).resize((454,286),I.Resampling.NEAREST),(x,56))
im.save(OUT/'indigo-top.png');
a,d=board(606,380,'LUNA BLUE  /  21 × 21 caption controls enlarged exactly 3×');d.text((14,40),'Theme bitmap + glyph',font=ft,fill='#665967');d.text((204,40),'Running IE6 shell',font=ft,fill='#665967');checks={}
for i,(label,src,mode,state) in enumerate([('Normal','normal','maximize','normal'),('Hover','hot','maximize','hot'),('Held','down','maximize','down'),('Restored glyph','restore','restore','normal')]):
 y=66+77*i;v=I.open(L/(mode+'-'+state+'.png')).convert('RGBA');tile=I.new('RGB',v.size,'#085ad8');tile.paste(v,(0,0),v);sh=I.open(T/('luna-'+src+'.png')).convert('RGB');result=cv2.matchTemplate(np.asarray(sh),np.asarray(tile),cv2.TM_CCOEFF_NORMED);_,s,_,(x,j)=cv2.minMaxLoc(result);checks['luna-'+src]=round(s,4);assert s>.99,(label,s);crop=sh.crop((x,j,x+21,j+21));a.paste(tile.resize((63,63),I.Resampling.NEAREST),(14,y));a.paste(crop.resize((63,63),I.Resampling.NEAREST),(204,y));d.text((84,y+24),label,font=ft,fill='#665967');d.text((280,y+22),f'{mode.capitalize()} · correlation {s:.4f}',font=ft,fill='#665967')
a.save(OUT/'luna-buttons.png');
a,d=board(717,162,'START  /  Luna NormalBlue button states, enlarged 2×');
for i,src in enumerate(['normal','hot','down']):
 x=15+i*233;sh=I.open(T/('start-'+src+'.png'));a.paste(sh.resize((198,60),I.Resampling.NEAREST),(x,47));d.text((x,117),['Normal','Hover','Pressed'][i],font=ft,fill='#665967')
a.save(OUT/'start-states.png');
for name,w in [('pab_add1',43),('pab_mlist1_on',34),('pab_abook_off',32),('min',19),('max',19),('close',19)]:
 raw=I.open(D/'assets'/'indigo'/(name+'.png')).convert('RGBA');raw=raw.crop((0,0,w,raw.height));bg=I.new('RGB',raw.size,'#f4f5eb' if w!=19 else '#9287c5');bg.paste(raw,(0,0),raw);matches=[]
 for img in [ref,run]:
  res=cv2.matchTemplate(np.asarray(img)[:106],np.asarray(bg),cv2.TM_CCOEFF_NORMED);_,score,_,pt=cv2.minMaxLoc(res);matches.append({'x':pt[0],'y':pt[1],'correlation':round(score,4)})
 checks[name]=matches
(OUT/'measurements.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks))
