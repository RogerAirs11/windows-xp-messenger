"""Create a compact, entirely local recovery booklet for Power On exports. Do not put the
large release directory inside the project. Browser reads the selected file; never executes it.
python replica/poweron/delivery/assemble.py /path/to/release /where/to/write/booklet.zip
Needs Python/Pillow and Node for byte-comparing pako vs the original ZIP deflate streams.
"""
from pathlib import Path as P
import sys,os,re,base64,json,struct,hashlib,subprocess,zipfile,tempfile,mimetypes,html
from io import BytesIO
from PIL import Image
D=P(__file__).resolve().parent;root=D.parents[2];rel=P(sys.argv[1]).resolve();out=P(sys.argv[2]).resolve();h=lambda b:hashlib.sha256(b).hexdigest();raw=(rel/'combined.html').read_bytes();rx=rb'(?:data:[A-Za-z0-9/+.-]+;base64,|<script type="application/octet-stream" id="media-[0-9a-f]+">)([A-Za-z0-9+/=]+)';base={h(base64.b64decode(m[1])):[m.start(1),len(m[1])] for m in re.finditer(rx,raw) if len(m[1])%4==0}
paths={'01':rel/'combined.html','02':rel/'researched.html','03':rel/'Friends Messenger - Cloudflare.zip','04':rel/'Source and media.zip','05':rel/'Peach-and-Goma-Dance-Cards.zip','06':root/'IM Window Study.pdf','07':root/'Dance Cards/green-hill-after-school.gif','08':root/'Dance Cards/one-more-crate.gif'}
labels=[('Both offline desktops','Start here. The Power On replica plus the unchanged Memory desktop.'),('Researched desktop','Independent offline HTML without the edition switch.'),('Friends Messenger','Turnkey Cloudflare kit for a private, invite-only list. Not pre-deployed.'),('Source & finished media','Editable source, photo-compositing inputs, evidence, masters and restore instructions.'),('All nine dance cards','Every silent GIF. Seven are byte-for-byte unchanged.'),('IM Window Study','Ten illustrated plates: original resources, reconstructed controls and the boot dossier.'),('Green Hill after school','Genesis Model 1 in afternoon light. 600 × 306, 224 frames.'),('One more crate','Digital pads in a rainy PlayStation room. 600 × 306, 224 frames.')];names={k:v.name for k,v in paths.items()};names['01']='Power On - Both XP desktops.html';direct={'01':'https://drive.google.com/file/d/1vaji-y-vMdjStMAGC3XKz2rTaEjku-3-/view','05':'https://drive.google.com/file/d/1vwQsmj9nITWZUM4LAgL6FSygXt9upM5r/view'};cfg={'input':[len(raw),h(raw)],'kits':{k:{'name':names[k],'bytes':f.stat().st_size,'sha':h(f.read_bytes()),'type':mimetypes.guess_type(f.name)[0] or 'application/octet-stream'} for k,f in paths.items() if k!='01'}};rx2=rb'<script type="application/json" id="stored-desktops">(.*?)</script>';m=re.search(rx2,raw,re.S);cfg['pages']=[m.start(1),len(m[1])];a=raw.index(b'<script type="application/json" id="xp-assets">');z=raw.index(b'</head>',a);cfg['assets']=[a,z-a];page=json.loads(m[1])['2'];cut=page.rindex('<style>.editionbar');rest=page.index('</body>',cut);plain=(page[:cut]+page[rest:]).encode();assert plain.replace(b'</head>',raw[a:z]+b'</head>',1)==paths['02'].read_bytes();del raw,plain,page,m
with tempfile.TemporaryDirectory() as td:
 d=P(td);(d/'ranges').write_text(json.dumps(base));js="const fs=require('fs'),pk=require(process.argv[2]),hc=require('crypto'),a=JSON.parse(fs.readFileSync('ranges')),d=fs.readFileSync(process.argv[1]),out={};for(const [k,[off,n]] of Object.entries(a)){const p=pk.deflateRaw(Buffer.from(d.toString('ascii',off,off+n),'base64'),{level:6});out[k]=hc.createHash('sha256').update(p).digest('hex')}fs.writeFileSync('compressed',JSON.stringify(out));";subprocess.run(['node','-e',js,str(paths['01']),str(D/'lib/pako.min.js')],cwd=d,check=True);compressed=json.loads((d/'compressed').read_text())
seen={};pool=bytearray()
def put(b):
 key=h(b)
 if key not in seen:seen[key]=[0,len(pool),len(b)];pool.extend(b)
 return seen[key]
for key in ['03','04','05']:
 f=paths[key];raw=f.read_bytes();parts=[];at=0;copied=0
 with zipfile.ZipFile(f) as ar:
  for inf in ar.infolist():
   t=inf.header_offset;u,v=struct.unpack_from('<HH',raw,t+26);a=t+30+u+v;b=a+inf.compress_size;assert a>=at;parts.append(put(raw[at:a]));digest=h(ar.read(inf))
   if inf.compress_type==8 and digest in compressed and compressed[digest]==h(raw[a:b]):parts.append([1,*base[digest]]);copied+=1
   else:
    spec=put(raw[a:b]);parts.append(spec)
    if inf.filename=='IM Window Study.pdf':assert inf.compress_type==8;cfg['kits']['06']['parts']=[[2,*spec[1:]]]
   at=b
  parts.append(put(raw[at:]));cfg['kits'][key]['parts']=parts;print(key,copied,'member streams reused directly from 01')
for key in ['07','08']:cfg['kits'][key]['parts']=[[3,*base[cfg['kits'][key]['sha']]]]
rows='';
for (key,f),(title,descr) in zip(paths.items(),labels):
 suffix=f.suffix[1:].upper();off=(f'<a class="btn offline" href="{direct[key]}" target="_blank" rel="noopener">Drive ↗</a>' if key=='01' else f'<button type="button" class="offline" data-id="{key}">Prepare</button><a id="save-{key}" class="offline save" hidden>Save</a>');rows+=f'<article class="row"><div class="n">{key}</div><div><h3>{title}</h3><p>{descr}</p><span class="meta">{suffix} · {f.stat().st_size/1e6:.1f} MB</span></div><div><a class="btn online" href="/file/{key}" download>↓ Save</a>{off}</div></article>'
im=Image.open(root/'replica/references/finishing/arcade-7.jpg');bio=BytesIO();im.save(bio,format='JPEG',quality=86);s=(D/'shelf.html').read_text().replace('@@SUN@@','data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()).replace('@@ROWS@@',rows)
(rel/'shelf.html').write_text(s.replace('@@MODE@@','online').replace('@@DATA@@',''));payload='<script type="application/json" id="spec">'+json.dumps(cfg,separators=(',',':'))+'</script><script type="application/octet-stream" id="residue">'+base64.b64encode(pool).decode()+'</script><script type="text/plain">'+(D/'lib/PAKO-LICENSE.txt').read_text()+'</script><script>'+(D/'lib/pako.min.js').read_text()+'</script><script>'+(D/'portable.js').read_text().replace('</script','<\\/script')+'</script>';offline=s.replace('@@MODE@@','offline').replace('@@DATA@@',payload);out.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as ar:
 ar.writestr('Power On downloads.html',offline);ar.writestr('READ ME.txt','Extract the HTML from this ZIP. Open it in a modern desktop browser. Choose your downloaded file 01, Power On - Both XP desktops.html. The booklet regenerates the selected release files locally and checks their SHA-256 hashes before offering Save. No network is required after you have both files.\n\nFile 01: '+direct['01']+'\n')
print('literal bytes:',len(pool),'booklet ZIP bytes:',out.stat().st_size);m={k:{'file':names[k],'bytes':f.stat().st_size,'sha256':h(f.read_bytes())} for k,f in paths.items()};(rel/'release-index.json').write_text(json.dumps(m,indent=2)+'\n')
