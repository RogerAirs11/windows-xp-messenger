"""Measure Win32 RT_DIALOG controls without creating a window or executing the old program."""
import struct as S
def parse(b):
 o=0
 def rd(f):
  nonlocal o
  t=S.unpack_from('<'+f,b,o);o+=S.calcsize('<'+f);return t if len(t)>1 else t[0]
 def field():
  nonlocal o
  w=rd('H');
  if w==65535:return rd('H')
  if not w:return ''
  st=o-2
  while rd('H'):pass
  return b[st:o-2].decode('utf-16le',errors='replace')
 ext=b[:4]==b'\x01\x00\xff\xff';
 if ext:ver,sig,helpid,ex,style,n,x,y,w,h=rd('HHIIIHhhhh')
 else:style,ex,n,x,y,w,h=rd('IIHhhhh')
 m=field();cl=field();title=field();ft=None
 if style&64:
  pts=rd('H');flags=rd('HBB') if ext else None;ft=[pts,field(),flags]
 controls=[]
 for _ in range(n):
  o=(o+3)&~3
  if ext:hl,ex,sty,x1,y1,w1,h1,i=rd('IIIhhhhI')
  else:sty,ex,x1,y1,w1,h1,i=rd('IIhhhhH')
  cls=field();name=field();extra=rd('H');o+=extra
  controls.append(dict(id=i,cls={128:'button',129:'edit',130:'static',131:'list',132:'scroll',133:'combo'}.get(cls,cls),label=name,box=[x1,y1,w1,h1],style=f'{sty:08x}'))
 return dict(title=title,box=[x,y,w,h],font=ft,menu=m,cls=cl,controls=controls)
