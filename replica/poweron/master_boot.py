"""Static art preparation only. No EXE or firmware execution. See README.md for exact sources.
Input: previously extracted RT_BITMAP DIBs, the VGA glyph ROM and the XP Startup WAV.
Output: only the required picture resources and sound. The decoded BIOS AWBM pair is already in assets.
"""
from pathlib import Path as P
from PIL import Image as I
import sys,shutil
p=P(sys.argv[1]);out=P(__file__).resolve().parents[1]/'assets/poweron';out.mkdir(exist_ok=True)
# Pro SP2 build 2600.2180 NTOSKRNL.EXE leaves the boot DIB color tables black. Fit its indexed
# DIB 1 to the 2× SP2 reference (bilinear at pixel centers); RMS residual < 0.25 per RGB channel.
# Entry 15 unused by 1 and 8. Do not substitute an RTM Professional edition badge.
rgb=['000000','000000','404040','2838c4','4c5c00','a83004','747474','808800','5878ec','e8641c','849cf0','84d000','e4b018','b0b0b0','ececec','ffffff'];pal=bytes.fromhex(''.join(rgb))
for n,dest in [(1,'loader'),(8,'blocks')]:
 a=I.open(p/f'ntoskrnl-{n}.dib');a.putpalette(pal);a.save(out/(dest+'.png'),bits=4,optimize=True)
for n,dest in [(100,'halo'),(125,'welcome-top'),(126,'welcome-base')]:I.open(p/f'logonui-{n}.dib').save(out/(dest+'.png'),optimize=True)
raw=(p/'vga.f16').read_bytes();assert len(raw)==4096;im=I.new('RGBA',(128,512));px=im.load()
for i in range(256):
 for y,row in enumerate(raw[16*i:16*i+16]):
  for x in range(8):
   if row&(128>>x):
    for bank,v in enumerate([0xaa,0xff]):px[(i%16)*8+x,(i//16)*16+y+bank*256]=(v,v,v,255)
im.save(out/'vga.png',optimize=True);shutil.copyfile(p/'startup.wav',out/'startup.wav')
