"""Fixed-palette, screen-anchored quantization for the two 600×306 TV rooms.
No error can diffuse from a moving hand into a static wall. No frame-local palettes.
The second colour is used only for close shades (coats, plastic and painted walls)."""
from PIL import Image
import numpy as np

def mapper(palette):
 pal=np.asarray(palette.getpalette()[:255*3],dtype=np.float32).reshape(255,3);weight=np.array([.87,1.12,.82],dtype=np.float32);col=pal*weight
 # Retain actual pixel values when choosing between the two nearest close colours;
 # Pillow's coarse RGB lookup otherwise loses the few dark dots in the paw and eye.
 ix=np.indices((64,64,64)).reshape(3,-1).T.astype(np.float32)*4+1.5;ids=np.empty((len(ix),4),dtype=np.uint8)
 for start in range(0,len(ix),1536):
  v=ix[start:start+1536]*weight;delta=v[:,None]-col;ds=np.einsum('ijk,ijk->ij',delta,delta);ids[start:start+len(v)]=np.argsort(ds,axis=1,kind='stable')[:,:4]
 # Reuse the best local segment for all samples in each cube. Penalise long/chromatic
 # pairs: do not simulate brown with bright yellow and black dots.
 A=ids[:,0];B=A.copy();va=ix*weight-col[A];best=(va*va).sum(1)
 for n in (1,2,3):
  b=ids[:,n];d=col[b]-col[A];dd=(d*d).sum(1);t=np.clip((va*d).sum(1)/np.maximum(dd,.01),0,1);res=va-d*t[:,None];loss=(res*res).sum(1)+.035*dd;sel=(loss<best)&(dd>1)&(dd<2400);B[sel]=b[sel];best[sel]=loss[sel]
 delta=col[B]-col[A];den=np.maximum((delta*delta).sum(1),.01);bayer=np.array([[0,2],[3,1]])
 for _ in range(2):bayer=np.block([[4*bayer,4*bayer+2],[4*bayer+3,4*bayer+1]])
 thr=(bayer+.5)/64
 def convert(im):
  rgb=np.asarray(im,dtype='uint8');q=rgb.astype('uint32')>>2;k=(q[:,:,0]<<12)|(q[:,:,1]<<6)|q[:,:,2];aa=A[k];bb=B[k];mix=(((rgb*weight-col[aa])*delta[k]).sum(2)/den[k]);h,w=k.shape;mask=np.tile(thr,((h+7)//8,(w+7)//8))[:h,:w];idx=np.where(mix>mask,bb,aa).astype('uint8');out=Image.frombytes('P',(w,h),idx.tobytes());out.putpalette(palette.getpalette());return out
 return convert
