"""Read the original installer as a data archive; never executes it. Used for source archaeology only."""
from pathlib import Path as P
import re,struct,zlib,sys,os,hashlib
# Decode static installer file data without running code. Limit output per resource.
if len(sys.argv)!=3 or sys.argv[2] not in ('five','eight','eleven'):raise SystemExit('usage: python static_members.py INPUT_DIRECTORY five|eight|eleven')
root=P(sys.argv[1]).resolve();k=sys.argv[2];b=(root/(k+'.bin')).read_bytes()
expected={'eight':'c054be73b02ace3aec034c5c2db462ef447b40c1554c2a374f02e1e1093049c9','five': 'ad1102dc345e29f4bee680b4535233fb1d7ad381274bb2b30313e73b20c3ba1d', 'eleven': '66c980fabfb35ea599ab75a989bb2f87167eb8bd7abca105a4637d267f74b534'}
if hashlib.sha256(b).hexdigest()!=expected[k]:raise SystemExit('Not the documented exact installer. No files were extracted.')
dest=root/k;dest.mkdir(exist_ok=True)
def member(pos):
 try:
  q=zlib.decompressobj(-15);at=pos;v=bytearray()
  while at<len(b) and not q.eof and len(v)<37_000_000:
   buf=b[at:at+32768];v+=q.decompress(buf,37_000_001-len(v));at+=len(buf)
  if not q.eof:return
  end=at-len(q.unused_data);crc=zlib.crc32(v);p=b.find(struct.pack('<I',crc),end,end+11)
  if p!=-1:return p+4,bytes(v),crc
 except (zlib.error,ValueError):pass
# Inspect stored member boundaries and CRC trailer. Discover legitimate streams from the package.
startset={m.start()-5 for pat in [b'GIF89a',b'\x89PNG\r\n',b'MSCF\x00\x00'] for m in re.finditer(re.escape(pat),b) if m.start()>5};
for pos in range(9000,52000):
 if b[pos]&7 in [3,5] and (row:=member(pos)) and len(row[1])>90:startset.add(pos);break
seen={};bycrc={}
for j in sorted(startset):
 while j not in seen and (row:=member(j)):
  end,v,crc=row;p=dest/(str(j)+'.raw');p.write_bytes(v);seen[j]=p;bycrc[crc]=p;j=end
print(k,'crc-verified',len(seen),'range',min(seen,default=0),max(seen,default=0));out=root/(k+'-named');out.mkdir(exist_ok=True);num=0
for f in seen.values():
 s=f.read_bytes();
 if s.count(b'%\\')<20:continue
 for m in re.finditer(rb'%[A-Z_0-9]+%\\[\x20-\x7e]{1,200}?\.(?:exe|dll|ocx|inf|ini|xml|bmp|gif|png|jpg|cur|ico|wav|swf|dat|txt|html|xsl|css)\x00',s,re.I):
  r=bycrc.get(struct.unpack_from('<I',s,m.start()-4)[0]);
  if r:
   q=out/m[0][:-1].decode().replace('\\','/')
   if out.resolve() not in q.resolve().parents:raise ValueError('Archive path outside output directory')
   q.parent.mkdir(exist_ok=True,parents=True);q.unlink(missing_ok=True);os.link(r,q);num+=1
print(k,'named',num,'PE',[(f.name,f.stat().st_size) for f in out.rglob('*.exe')][:12]);print('skin previews:',[f.name for f in out.rglob('*review*')][:40])
