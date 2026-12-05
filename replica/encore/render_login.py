"""Optional remaster on your own machine, from your own client files, outside the restore tree:
python render_login.py EXTRACTED_INSTALLERS SCRATCH FFDEC_JAR FFMPEG
Input layout is documented in ../eras/README.md. Also supply five-ui/AVI-461 (original resource).
FFDec exports inert shape timelines; neither the clients nor the SWF programs are executed.
"""
import struct,math,zlib,subprocess,sys
from pathlib import Path as P
W,U,J,F=map(lambda v:P(v).resolve(),sys.argv[1:5]);out=U/'login';out.mkdir(exist_ok=True,parents=True)
for skin,f in [('base',W/'eight-named/%MAINDIR%/Media/misc/login.swf'),('berry',W/'eleven-named/%MAINDIR%/skins/Glossy Berry/animation/login.swf')]:
 b=f.read_bytes();b=b[:8]+zlib.decompress(b[8:]) if b[:3]==b'CWS' else b;assert b[:3] in (b'FWS',b'CWS');off=8+math.ceil((5+4*(b[8]>>3))/8);pos=off+4;frame=1;inputs={'all':f}
 while pos<len(b):
  val=struct.unpack_from('<H',b,pos)[0];pos+=2;tag=val>>6;n=val&63
  if n==63:n=struct.unpack_from('<I',b,pos)[0];pos+=4
  pos+=n
  if tag!=1:continue
  if frame in [2,4]:
   count={2:96,4:72}[frame];data=b[8:off+2]+struct.pack('<H',frame+count)+b[off+4:pos]+b'\x40\x00'*count+b'\0\0';p=out/f'{skin}-hold-{frame}.swf';p.write_bytes(b'FWS'+b[3:4]+struct.pack('<I',len(data)+8)+data);inputs['h'+str(frame)]=p
  frame+=1
 for name,src in inputs.items():subprocess.run(['java','-Xmx330m','-Djava.awt.headless=true','-jar',str(J),'-cli','-ignorebackground','-format','frame:png','-export','frame',str(out/f'a-{skin}-{name}'),str(src)],check=True)
subprocess.run([str(F),'-v','error','-y','-i',str(W/'five-ui/AVI-461'),str(out/'avi461-%02d.png')],check=True)
