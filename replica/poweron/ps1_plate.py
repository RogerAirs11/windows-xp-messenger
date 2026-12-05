"""Register the three visible faces of Evan-Amos's front-right SCPH-5501 photograph
in the attic camera. Coordinates are in the 600x306 plate, not stretched source pixels.
Input: Sony-PlayStation-5501-Console-FR.jpg (the archived original; see README).
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2

def compose(back, filename):
    o=back.width/600
    im=Image.open(filename).convert('RGB').resize((1800,1192),Image.Resampling.LANCZOS)
    pix=np.asarray(im).astype('float32'); alpha=np.clip((249-pix.min(2))/16,0,1)
    # A,B are the front-left/right corners of the lid, C,D its back-right/left.
    # L,R,Q are the lower corners. The verticals remain vertical on the timber floor.
    A,B,C,D,L,R,Q=np.float32([(171,301),(565,186),(414,45),(38,146),(170,362),(565,249),(35,206)])
    a,b,c,d,l,r,q=np.float32([(259,238),(371,232.5),(354,203),(245,207.5),(259,253),(371,247),(245,222)])
    shadow=Image.new('RGBA',back.size);draw=ImageDraw.Draw(shadow)
    def points(seq):return [tuple(np.asarray(p)*o) for p in seq]
    draw.polygon(points([d+[-2,2],c+[0,2],r+[6,5],l+[-1,4]]),fill=(16,16,30,134));back.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(2.2*o)))
    # Sample colour and coverage as premultiplied linear interpolants. An antialiased
    # edge should reveal the floor, not the white photography sweep.
    yy,xx=np.indices((back.height,back.width),dtype='float32')/o
    def side(a,b):return (b[0]-a[0])*(yy-a[1])-(b[1]-a[1])*(xx-a[0])
    def smooth(v):return np.clip(.5+v/.85,0,1)
    def dist(a,b):return side(a,b)/np.linalg.norm(b-a)
    F=smooth(dist(a,b));G=smooth(dist(d,a));seam=smooth(-dist(a,l));front=F*seam;left=G*(1-seam);top=1-front-left
    # Broad room illumination, not a colour cast on the labels only.
    pts=([A,B,C,D],[A,B,R,L],[D,A,L,Q]);dst=([a,b,c,d],[a,b,r,l],[d,a,l,q]);parts=[];matrices=[]
    for k,(src,tgt,tint) in enumerate(zip(pts,dst,[(.91,.918,.992),(.79,.79,.86),(.755,.748,.80)])):
        h=cv2.getPerspectiveTransform(np.float32(src)*3,np.float32(tgt)*o);matrices.append(h)
        rgb=np.clip(pix*np.array(tint)+[4,3,5],0,255);raw=np.dstack((rgb*alpha[:,:,None],255*alpha)).astype('float32')
        parts.append(cv2.warpPerspective(cv2.GaussianBlur(raw,(0,0),2.2),h,back.size,flags=cv2.INTER_AREA))
    mix=sum(v*w[:,:,None] for v,w in zip(parts,(top,front,left)));al=mix[:,:,3:4]/255;com=np.asarray(back.convert('RGB'))*(1-al)+mix[:,:,:3];back=Image.fromarray(np.uint8(np.clip(com,0,255))).convert('RGBA')
    def at(x,y):
        v=matrices[1]@np.array([3*x,3*y,1]);return v[:2]/(v[2]*o)
    draw=ImageDraw.Draw(back);exits=[]
    for x,y in [(322,299),(420,268.5)]:
        mid=at(x,y);ax=at(x+30,y-8.5)-mid;ax[1]=-.055*ax[0];h=1.9
        def off(k,v):return mid+k*ax+np.array([-v*.23,v])
        draw.polygon(points([off(-1,-h),off(1,-h),off(1,h),off(.85,h+1.2),off(-.85,h+1.2),off(-1,h)]),fill='#908896',outline='#625c66',width=max(1,round(.55*o)))
        draw.line(points([off(-.80,-h+.25),off(.79,-h+.25)]),fill='#c5bec1',width=1);end=off(0,h+.9);exits.append(np.round(end,1).tolist())
    return back,exits
