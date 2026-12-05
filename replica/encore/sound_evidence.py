"""Read shipped string neighborhoods (inert bytes) for audio attribution; never load native clients."""
from pathlib import Path as P
import re,json,hashlib,sys
W=P(sys.argv[1]);O=P(__file__).resolve().parents[1]/'references/encore';O.mkdir(parents=True,exist_ok=True);xs={}
for n,p in [('5.6','five-named/%MAINDIR%/YPager.exe'),('8.0','eight-named/%MAINDIR%/YahooMessenger.exe'),('11.5','eleven-named/%MAINDIR%/YahooMessenger.exe')]:
 b=(W/p).read_bytes();enc='utf-16le' if n=='11.5' else 'latin1';unit=2 if enc=='utf-16le' else 1;out=[]
 for k in ['media\\doorbell.wav','media\\pow.wav','media\\buzz.wav','Friend Offline Alert Sound Name','Friend Online Alert Sound Name','media\\chimeup.wav','media\\message.wav']:
  pat=k.encode(enc)
  for h in re.finditer(re.escape(pat),b,flags=re.I):
   start=max(0,h.start()-114*unit);buf=b[start:h.end()+108*unit].decode(enc,'ignore');out.append({'term':k,'byteOffset':h.start(),'context':re.findall('[ -~]{4,}',buf)})
 xs[n]={'file':P(p).name,'sha256':hashlib.sha256(b).hexdigest(),'shippedStrings':out}
(O/'sound-strings.json').write_text(json.dumps(xs,indent=2)+'\n');
