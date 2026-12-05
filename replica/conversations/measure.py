"""Locate installer artwork independently in period captures and compare it with live DOM bounds.
Period thumbnail scale is estimated from glyphs. Do not call interpolated pixels a native capture."""
from pathlib import Path as P
from PIL import Image as I
import numpy as np,cv2,json
D=P(__file__).resolve().parent;R=D.parent/'references/conversations';A=D.parent/'assets';qa=json.loads((R/'browser-checks.json').read_text());live=qa['measurements'];out={}
for n,nm,ratio,bg in [(5,'5.6-new-message.png',169/424,'#ece9d8'),(8,'8.0-chat.png',222/464,'#f4f5eb'),(11,'../eras/11.5-tabbed-im.jpg',250/500,'#0068ab')]:
 thumb=I.open(R/nm).convert('RGB');bounds=(0,70,169,118) if n==5 else (0,0,thumb.width,64);crop=np.array(thumb.crop(bounds));t=[]
 for sel,m in live[str(n)].items():
  if not isinstance(m,dict):continue
  k=sel.split('data-act=')[1].split(']')[0]
  if n==5:art=I.open(A/f'eras/5-button-{k}.png')
  elif n==8:art=I.open(A/f'im/8-i-{k}n.png')
  else:
   art=I.open(A/('eras/11-'+{'imv':'imtheme','photos':'photoshare'}.get(k,k)+'.png'));art=art.crop((0,0,art.width,art.height//8))
  t.append((k,art.convert('RGBA'),m['bounds']))
 # Average score across all independent toolbar glyphs; search is restricted to the toolbar area.
 def matches(scale):
  matches=[]
  for key,art,lr in t:
   q=I.new('RGB',art.size,bg);q.paste(art,(0,0),art);tile=np.array(q.resize(tuple(max(1,round(x*scale)) for x in q.size),I.Resampling.LANCZOS));r=cv2.matchTemplate(crop,tile,cv2.TM_CCOEFF_NORMED);_,score,_,(x,y)=cv2.minMaxLoc(r);livept=[round(lr[0]*ratio,2),round(lr[1]*ratio,2)];matches.append({'tool':key,'periodThumbXY':[x,y],'normalizedLiveXY':livept,'deltaThumbnailPx':[round(livept[0]-x,2),round(livept[1]-y,2)],'correlation':round(score,3)})
  return matches
 trials=[(s,matches(s)) for s in np.arange(ratio-.045,ratio+.045,.0025)];mx=max(trials,key=lambda row:np.mean([x['correlation'] for x in row[1]]));out[str(n)]={'referenceCrop':bounds,'displayWidthRatio':ratio,'estimatedGlyphScale':round(mx[0],4),'landmarks':mx[1]};print(n,[(r['tool'],r['deltaThumbnailPx'],r['correlation']) for r in mx[1]])
# Reference y landmarks are approximate edges, manually read off the horizontal paint transitions
# (at x=100 in the classic crop, x=140 in 8.0, x=160 in the JPEG). No score over message content.
for n,h,top,bottom,ct,cb in [(5,124,47,83.5,94,112),(8,168,57,111.5,137,154.5),(11,251,65,184.5,200.5,224)]:
 p=qa['panes'][str(n)];v=p['history'];e=p['entry'];scale=h/p['window'][1];ref=[top,bottom,ct,cb];scaled=[round(y*scale,2) for y in [v[1],v[1]+v[3],e[1],e[1]+e[3]]];out[str(n)]['paneEdges']={'order':['historyTop','historyBottom','entryTop','entryBottom'],'approximatePeriodY':ref,'normalizedLiveY':scaled,'deltaThumbnailPx':[round(x-y,2) for x,y in zip(scaled,ref)]};print(n,'pane edges',out[str(n)]['paneEdges']['deltaThumbnailPx'])
(R/'landmarks.json').write_text(json.dumps(out,indent=2));

# Optional renderer check on the active scrollbar in the period 11.5 clipping. Not proof of OS.
if __name__=='__main__':
 import sys
 if len(sys.argv)==2:
  skin=P(sys.argv[1])/'eleven-named/%MAINDIR%/skins/Default/theme';face=I.open(skin/'scroll_buttons.png').convert('RGBA');glyph=I.open(skin/'scroll_varrows.png').convert('RGBA');ref=I.open(R/'../eras/11.5-tabbed-im.jpg').convert('RGB');ratings={}
  for j,(direction,search) in enumerate([('up',(185,64,198,78)),('down',(185,172,198,186))]):
   src=face.crop((17*j,0,17*j+17,17));src.alpha_composite(glyph.crop((9*j,0,9*j+9,6)),(4,5));roi=np.asarray(ref.crop(search));ratings[direction]={}
   for label,art in [('Luna',I.open(A/f'im/xp-{direction}n.png').convert('RGBA')),('Yahoo theme',src)]:
    q=I.new('RGB',art.size,'white');q.paste(art,(0,0),art);ratings[direction][label]=round(max(float(cv2.matchTemplate(roi,np.asarray(q.resize((h,h),I.Resampling.LANCZOS)),cv2.TM_CCOEFF_NORMED).max()) for h in [8,9]),3)
  (R/'history-scroll-probe.json').write_text(json.dumps(ratings,indent=2));print('11.5 history-area arrow comparison:',ratings)
