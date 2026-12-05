"""The ICO directory can list a 16-colour entry FIRST at each size. Select the
native-size 32bpp image explicitly, both in shell ICOs and Yahoo RT_GROUP_ICONs.
The optional two args are a directory of XP ICOs and the local 8.0.0.716 PE."""
from pathlib import Path as P
from PIL import Image as I
from io import BytesIO
import struct,sys
A=P(__file__).resolve().parent.parent/'assets';O=P(sys.argv[1] if len(sys.argv)>1 else '/tmp/xp-sharp');Y=P(sys.argv[2] if len(sys.argv)>2 else '/tmp/ymnamed/%MAINDIR%/res_msgr.dll')
N={'showdesk':'desktop','shortcut':'shortcut-overlay','addr':'ie-page','pictures':'folder-pictures','music':'folder-music','documents':'folder-documents','computer':'computer','control':'control-panel','help':'help-and-support','folder':'folder','net':'network-wired','run':'system-run','volume':'audio-speakers','logoff':'system-log-out','search':'edit-find','fav':'favorites','file':'document','globe':'ie-zone-internet','power':'system-shutdown','cd':'media-optical-cd-audio','email':'email','recent':'folder-recent','calendar':'date-time'}
def best(im,size):
 group=[v for v in im.ico.entry if v.dim==size];dp=max(v.color_depth for v in group);return im.ico.getimage(size,dp).convert('RGBA')
if __name__=='__main__':
 for n,v in N.items():
  im=I.open(O/(v+'.ico'))
  for size in im.ico.sizes():
   if size[0] in [16,24,32,48]:best(im,size).save(A/'shell'/(n+str(size[0])+'.png'),optimize=True)
 import pefile
 pe=pefile.PE(str(Y));icons={}
 for sect in pe.DIRECTORY_ENTRY_RESOURCE.entries:
  if sect.struct.Id not in [3,14]:continue
  for res in sect.directory.entries:
   i=res.struct.Id;d=res.directory.entries[0].data.struct;b=pe.get_data(d.OffsetToData,d.Size)
   if sect.struct.Id==3:icons[i]=b;continue
   if i not in [105,203,574]:continue
   count,=struct.unpack_from('<H',b,4);head=b[:6];payload=b'';off=6+count*16
   for k in range(count):
    r=b[6+14*k:20+14*k];sub=icons[struct.unpack_from('<H',r,12)[0]];head+=r[:8]+struct.pack('<II',len(sub),off);payload+=sub;off+=len(sub)
   im=I.open(BytesIO(head+payload));
   for sz in im.ico.sizes():
    n=('caption-face' if sz[0]==16 else 'ym'+str(sz[0])) if i==105 else ('tray-face' if i==203 else 'im'+str(sz[0]));best(im,sz).save(A/'indigo'/(n+'.png'));print('Yahoo',i,n,sz,'RGBA colours:',len(best(im,sz).getcolors(5000)))
