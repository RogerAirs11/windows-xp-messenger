// The signal (indexed BIOS/XP graphics or 9-dot VGA text) is not the glass. First recover
// its pixel lattice at an integer multiple, then integrate onto physical display pixels.
// A single cached mask models the beam between lines; there is no drifting CSS stripe
// or per-frame random noise. No WebGL, network, video capture or downloaded shader.
const CRTDisplay=(()=>{
 const fresh=()=>document.createElement('canvas'),clamp=x=>Math.max(0,Math.min(1,x)),bayer=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
 function attach(glass,reduced){const source=fresh(),lattice=fresh(),bloom=fresh(),mask=fresh(),raw=source.getContext('2d',{alpha:false}),out=glass.getContext('2d',{alpha:false});let identity='',mode='',lastFrame='',locked=0;
  function tune(name,w,h){source.width=w;source.height=h;raw.imageSmoothingEnabled=false;mode=name;identity=lastFrame='';glass.dataset.signal=`${w}x${h}`;glass.dataset.mode=name;locked=performance.now()}
  function calibrate(){const box=glass.getBoundingClientRect(),dpr=Math.min(3,devicePixelRatio||1),W=Math.max(4,Math.min(2048,Math.round(box.width*dpr/4)*4)),H=W*3/4,w=source.width,h=source.height,k=[W,H,w,h,reduced.matches].join('/');if(identity===k)return false;identity=k;glass.width=W;glass.height=H;mask.width=W;mask.height=H;
   const factor=Math.max(1,Math.min(3,Math.ceil(Math.max(W/w,H/h))));lattice.width=w*factor;lattice.height=h*factor;bloom.width=Math.ceil(w/3);bloom.height=Math.ceil(h/2);
   const m=mask.getContext('2d',{alpha:false}),pixels=m.createImageData(W,H),buf=pixels.data,rowH=H/h,colW=W/w,visibility=reduced.matches?0:clamp((rowH-1.12)/.8),triad=colW>=2.45&&!reduced.matches?1.3:0;
   // Integrate each beam over one real display pixel (sinc attenuation). Below usable
   // sampling density it disappears: a phone must not turn VGA text into a moire field.
   const t=Math.PI/rowH,amp=13.5*visibility*Math.max(0,Math.sin(t)/t),fall=new Float32Array(W),di=new Uint8Array(W);for(let x=0;x<W;x++){const nx=(2*x+1)/W-1;fall[x]=8.4*nx**4;di[x]=Math.floor((x+.5)*w/W)&3}
   for(let y=0;y<H;y++){const ny=(2*y+1)/H-1,sy=(y+.5)/rowH,beam=amp*(1+Math.cos(2*Math.PI*sy)),base=254.4-8.4*ny**4-beam,iy=(Math.floor(sy)&3)*4;for(let x=0,i=y*W*4;x<W;x++,i+=4){const grain=reduced.matches?0:(bayer[iy+di[x]]-7.5)*.13,v=base-fall[x]*(1+.65*ny*ny)+grain;buf[i]=v-(x%3===0?0:triad);buf[i+1]=v-(x%3===1?0:triad);buf[i+2]=v-(x%3===2?0:triad);buf[i+3]=255}}
   m.putImageData(pixels,0,0);return true}
  function show(key,paint,cold=false){const resized=calibrate(),elapsed=performance.now()-locked,settling=!reduced.matches&&elapsed<235,sig=mode==='signal';if(!resized&&lastFrame===key&&!settling)return;lastFrame=settling?'':key;const W=glass.width,H=glass.height;out.globalAlpha=1;out.globalCompositeOperation='source-over';out.fillStyle='#020307';out.fillRect(0,0,W,H);
   if(sig){if(reduced.matches)return;const a=clamp(elapsed/570),strength=Math.sin(Math.PI*a)*.15;if(strength>.001){out.save();out.translate(W/2,H/2);out.scale(W*.52,H*(.018+.45*a*a));const g=out.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,`rgba(112,132,151,${strength})`);g.addColorStop(1,'rgba(45,62,83,0)');out.fillStyle=g;out.fillRect(-1,-1,2,2);out.restore()}return}
   raw.fillStyle='#000';raw.fillRect(0,0,source.width,source.height);paint(raw);const lc=lattice.getContext('2d',{alpha:false});lc.imageSmoothingEnabled=false;lc.drawImage(source,0,0,lattice.width,lattice.height);
   const bc=bloom.getContext('2d',{alpha:false});bc.imageSmoothingEnabled=true;bc.imageSmoothingQuality='medium';bc.drawImage(source,0,0,bloom.width,bloom.height);
   const gain=reduced.matches?1:cold?clamp((elapsed-48)/166):.83+.17*clamp(elapsed/135),drift=cold&&!reduced.matches?1.9*(1-clamp(elapsed/158)):0;out.imageSmoothingEnabled=true;out.imageSmoothingQuality='medium';out.globalAlpha=gain;out.drawImage(lattice,drift,0,W,H);
   out.globalCompositeOperation='screen';out.globalAlpha=(mode==='welcome'?.037:.095)*gain;out.drawImage(bloom,0,0,W,H);out.globalAlpha=1;out.globalCompositeOperation='multiply';out.drawImage(mask,0,0);out.globalCompositeOperation='screen';out.fillStyle='#020307';out.fillRect(0,0,W,H);out.globalCompositeOperation='source-over'
  }
  return {tune,show,dispose(){[source,lattice,bloom,mask].forEach(c=>{c.width=c.height=1});identity=lastFrame=''}}}
 return {attach};})();
