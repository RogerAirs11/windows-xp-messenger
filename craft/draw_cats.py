"""The little garden loop: original vector drawing and keyframed performances."""
from pathlib import Path
import random, math
R=random.Random(19)
flowers='';leaves=''
for i in range(102):
 x=R.uniform(-3,563);y=R.uniform(155,293);s=(y-115)/200*R.uniform(.32,.85)
 if 145<x<421 and y>182:continue
 flowers+=f'<use href="#grass" transform="translate({x:.1f} {y:.1f}) scale({s:.2f}) rotate({R.randrange(-27,28)})"/>'
 if i%4==0:flowers+=f'<use href="#tinyflower" transform="translate({x+2:.1f} {y-6*s:.1f}) scale({s*.68:.2f})"/>'
for x,y,s in [(13,192,.95),(28,180,.7),(534,189,1.1),(551,182,.9),(11,268,1.38),(541,286,1.35),(559,281,1.72)]:
 leaves+=f'<use href="#sprig" transform="translate({x} {y}) scale({s}) rotate({R.randrange(-24,24)})"/>'
svg='''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 560 292" role="img" aria-labelledby="tt dd"><title id="tt">A flower for Peach</title><desc id="dd">Goma, a small gray tabby, offers a daisy to Peach, a cream-colored cat. Peach leans closer, tails sway, and little pink hearts rise over their picnic.</desc>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#fcebd3"/><stop offset=".58" stop-color="#fff3df"/><stop offset="1" stop-color="#f6edd9"/></linearGradient>
<linearGradient id="field" x2="0" y2="1"><stop stop-color="#e7ebc9"/><stop offset="1" stop-color="#b9d2a6"/></linearGradient>
<linearGradient id="peach" x1=".3" y1="0" x2=".75" y2="1"><stop stop-color="#fffdf5"/><stop offset=".68" stop-color="#fff9ec"/><stop offset="1" stop-color="#efdfcd"/></linearGradient>
<linearGradient id="goma" x1=".25" y1="0" x2=".8" y2="1"><stop stop-color="#c1bfbe"/><stop offset=".59" stop-color="#b3b1b1"/><stop offset="1" stop-color="#989597"/></linearGradient>
<linearGradient id="ear" x2=".6" y2="1"><stop stop-color="#e9b3a1"/><stop offset="1" stop-color="#f7d3c0"/></linearGradient>
<radialGradient id="blush"><stop stop-color="#ef9e9b" stop-opacity=".9"/><stop offset=".7" stop-color="#f3b2ab" stop-opacity=".8"/><stop offset="1" stop-color="#f3b4aa" stop-opacity="0"/></radialGradient>
<radialGradient id="sun"><stop stop-color="#fff8c4"/><stop offset=".7" stop-color="#fff5c2"/><stop offset="1" stop-color="#fff5ce" stop-opacity="0"/></radialGradient>
<pattern id="gingham" patternUnits="userSpaceOnUse" width="14" height="14" patternTransform="matrix(1 .035 -.33 .55 0 0)"><rect width="14" height="14" fill="#fff2da"/><path d="M3.5 0v14M0 3.5h14" stroke="#dca3a2" stroke-width="7" opacity=".55"/></pattern>
<path id="petal" d="M0 0C-7-4-8-14-3-16C2-19 5-8 0 0Z" fill="#fffdf1" stroke="#b69a79" stroke-width="1.3"/>
<g id="daisy">'''+''.join(f'<use href="#petal" transform="rotate({i*45})"/>' for i in range(8))+'''<circle r="5.4" fill="#e8b85a" stroke="#a78b4f" stroke-width="1.5"/><g fill="#c59542"><circle cx="-2" cy="-1" r=".8"/><circle cx="1" cy="2" r=".8"/><circle cx="2" cy="-2" r=".8"/></g></g>
<g id="tinyflower" fill="#fff6d8"><circle cy="-4" r="3.3"/><circle cx="4" cy="-.7" r="3.3"/><circle cx="2.3" cy="3.4" r="3.3"/><circle cx="-2.4" cy="3.4" r="3.3"/><circle cx="-4" cy="-.6" r="3.3"/><circle r="2.5" fill="#d7aa5c"/></g>
<g id="grass" stroke="#90ac83" fill="none" stroke-width="1.7" stroke-linecap="round"><path d="M-5-5l5 5q.1-7-1-10M2-1l4-4"/></g>
<g id="sprig" stroke="#739677" stroke-width="1.1"><path d="M0 1q-8-26 7-53" fill="none" stroke-width="2.3"/><path d="M-2-12q-17-1-18-17 14 0 18 17ZM-3-22q13 0 19-18-15 2-19 18ZM-1-36q-16-4-14-17 12 2 14 17ZM5-47q-3-11 9-21 2 14-9 21Z" fill="#a0b995"/></g>
<g id="heart"><path d="M0 4C-13-4-8-12-3-9Q0-9 1-5Q5-12 10-8C16-3 7 2 0 7Z" fill="#e9a09d" stroke="#b77476" stroke-width="1.2"/><path d="M-6-6q-2 1-1 3" stroke="#ffe9dc" stroke-width="1.6" fill="none" stroke-linecap="round"/></g>
<style>
.pBody{animation:pbody 4.8s ease-in-out infinite;transform-origin:0px 66px}.gBody{animation:gbody 4.8s ease-in-out infinite;transform-origin:0px 68px}.ptail{animation:ptail 3s ease-in-out infinite;transform-origin:-45px 46px}.gtail{animation:gtail 3.4s ease-in-out infinite;transform-origin:47px 45px}.offer{animation:offer 4.8s ease-in-out infinite;transform-origin:-45px 31px}.peyes,.geyes{transform-box:fill-box;transform-origin:center;animation:blink 5.1s linear infinite}.geyes{animation-delay:1.4s}.paw{animation:paw 4.8s ease-in-out infinite;transform-origin:37px 29px}.heartFloat{animation:heart 4.8s ease-out infinite;transform-origin:center;transform-box:fill-box}.h2{animation-delay:-2.4s}.h3{animation-delay:-1.3s}.flutter{animation:fly 5.8s ease-in-out infinite}.wing{animation:wing .38s ease-in-out infinite alternate;transform-origin:center;transform-box:fill-box}.cloud{animation:drift 18s ease-in-out infinite alternate}.shimmer{animation:shine 3s ease-in-out infinite alternate}.sprigs{animation:sway 5s ease-in-out infinite alternate;transform-origin:center bottom}
@keyframes pbody{0%,100%{transform:rotate(-1deg) scale(1,1)}35%,62%{transform:translate(2px,-1px) rotate(3deg) scale(1.01,.99)}80%{transform:rotate(0deg) scale(.99,1.015)}}@keyframes gbody{0%,100%{transform:rotate(1deg)}32%,62%{transform:rotate(-2.2deg) scale(1.015,.995)}77%{transform:rotate(0deg)}}@keyframes ptail{50%{transform:rotate(-12deg)}}@keyframes gtail{50%{transform:rotate(13deg)}}@keyframes offer{0%,100%{transform:rotate(7deg)}34%,65%{transform:translate(-3px,-3px) rotate(-8deg)}}@keyframes paw{0%,100%{transform:rotate(0deg)}35%,65%{transform:translate(2px,-2px) rotate(8deg)}}@keyframes blink{0%,45%,49%,91%,95%,100%{transform:scaleY(1)}47%,93%{transform:scaleY(.09)}}@keyframes heart{0%{opacity:0;transform:translate(0,7px) scale(.55)}20%{opacity:1}78%{opacity:1}100%{opacity:0;transform:translate(7px,-25px) scale(1.1) rotate(9deg)}}@keyframes fly{0%,100%{transform:translate(0,0) rotate(-6deg)}45%{transform:translate(12px,-8px) rotate(6deg)}75%{transform:translate(4px,-4px) rotate(-2deg)}}@keyframes wing{to{transform:scaleX(.48)}}@keyframes drift{to{transform:translate(13px,0)}}@keyframes shine{to{opacity:.18}}@keyframes sway{to{transform:skewX(1.6deg)}}@media(prefers-reduced-motion:reduce){*{animation-duration:20s!important}}
</style></defs>
<rect width="560" height="292" fill="url(#sky)"/><circle cx="451" cy="49" r="55" fill="url(#sun)"/>
<g fill="#fff9e9" class="cloud"><path d="M-15 61q4-13 24-10 4-16 20-15 13 0 17 11 17-4 24 9 12-1 14 6Z"/><path d="M105 37q3-8 12-7 4-13 18-11 10 1 13 10 13-4 19 8Z"/><path d="M385 81q4-9 19-9 3-15 20-15 13 0 18 12 17-3 19 9 15 0 19 5Z"/></g>
<g fill="none" stroke="#d7be9e" stroke-width="1.8" stroke-linecap="round"><path d="M362 47q6-4 9 1 4-6 10-4M91 78q4-3 7 1 2-4 7-3"/></g>
<path d="M0 141Q94 97 187 143T383 133T560 115V202H0Z" fill="#ece2c5"/><path d="M0 155Q97 117 200 153T394 150T560 135V205H0Z" fill="#d5dcba"/>
<path d="M0 163Q65 139 136 156Q196 167 253 158Q307 149 367 162Q463 179 560 145V292H0Z" fill="url(#field)"/>
<g opacity=".9" fill="#c0cfae"><path d="M-10 173q-4-20 8-31 15-14 36-1-2-15 16-17 17-1 23 12 13-2 17 12 14-3 19 9Z"/><path d="M481 156q6-20 21-14-1-16 14-18 15-4 27 11 8-11 22-10v34Z"/></g>
<g>'''+flowers+'''</g>
<path d="M88 224l276-22 105 47-297 29Z" fill="#91a484" opacity=".33"/><path d="M86 221l276-22 105 47-297 29Z" fill="url(#gingham)" stroke="#ba9690" stroke-width="1.3"/><path d="M91 222l80 49 287-25" fill="none" stroke="#fff4dd" stroke-width="2.5" stroke-dasharray="4 3"/>
<ellipse cx="219" cy="235" rx="69" ry="11" fill="#ad9892" opacity=".24"/><ellipse cx="354" cy="239" rx="76" ry="12" fill="#938b8c" opacity=".26"/>
<!-- Peach, the little cream cat -->
<g transform="translate(211 168) scale(.95)" stroke="#665148" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"><g class="pBody">
<g class="ptail"><path d="M-42 56C-73 67-95 47-87 25C-83 16-72 20-73 30C-75 45-64 48-49 41Z" fill="url(#peach)"/><path d="M-83 27q-2 7 1 12" stroke="#fffdf4" stroke-width="3.2" fill="none"/></g>
<path d="M-43 65C-64 65-69 45-61 25C-77 10-78-11-72-31Q-70-41-62-48C-66-65-64-82-58-85Q-52-89-32-69C-17-75 3-76 20-71Q38-92 47-87Q53-84 57-59C73-47 81-26 76-6Q74 8 64 18C69 38 69 58 54 66Q57 76 43 78Q31 80 25 71Q1 77-22 71Q-36 82-46 75Q-51 70-43 65Z" fill="url(#peach)"/>
<path d="M-57-55Q-61-68-57-76Q-53-79-40-64Z" fill="url(#ear)" stroke="none"/><path d="M29-67Q40-80 45-80Q48-77 50-61Z" fill="url(#ear)" stroke="none"/>
<path d="M-56-40q18-22 39-23" fill="none" stroke="#fffefa" stroke-width="4.5"/>
<path d="M-40 51Q-39 24-12 25Q21 20 37 50Q41 66 18 69Q-15 73-40 62Z" fill="#fffdf6" stroke="none"/>
<ellipse cx="-35" cy="2" rx="16" ry="10" fill="url(#blush)" stroke="none"/><ellipse cx="51" cy="0" rx="14" ry="9" fill="url(#blush)" stroke="none"/>
<g stroke="#d98f89" stroke-width="1.4"><path d="M-43 4l3-5m2 6 3-5m2 6 3-5M45 2l3-5m1 6 3-6m1 5 3-4"/></g><g class="peyes" fill="#4e3c35" stroke="none"><ellipse cx="-17" cy="-14" rx="4.6" ry="5.6"/><ellipse cx="34" cy="-16" rx="4.4" ry="5.6"/><g fill="#fff9ed"><circle cx="-18.5" cy="-16" r="1.25"/><circle cx="32.5" cy="-18" r="1.2"/></g></g>
<path d="M7-11q4-2 7 0l-3 3Z" fill="#a97d6f" stroke="#866053" stroke-width="1.2"/><path d="M10.5-7q-3 9-9 4m9-4q4 8 10 1" fill="none" stroke-width="2.7"/>
<g fill="none" stroke-width="1.9"><path d="M-54-8l-15-4m14 10-15 2M59-10l13-4m-11 9 12 1"/></g>
<path d="M-47 25q3 13 15 16q8 1 9-6" fill="none" stroke-width="3.2"/><g class="paw"><path d="M41 34c1-12 13-26 20-18q7 9-6 23" fill="url(#peach)" stroke-width="3.3"/><path d="M54 22l3 2m-5 0 2 2" stroke="#cdb8aa" stroke-width="1.4"/></g>
<path d="M-34 70l-2 3m5-3v3m70-4 1 4m5-5 1 3" fill="none" stroke="#bda297" stroke-width="1.6"/>
</g></g>
<!-- Goma's ringed tail, asymmetrical stripes, and daisy-offering paw -->
<g transform="translate(354 177) scale(.90)" stroke="#554d4b" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><g class="gBody">
<g class="gtail"><path d="M44 53C69 72 91 58 96 38C101 16 87 1 79 12Q75 17 81 27C90 45 71 52 55 38Z" fill="url(#goma)"/><path d="M80 18q7-7 12-3m-8 17q6-6 12-5m-13 17q6-2 9 2m-21 8 4 7" fill="none" stroke="#858181" stroke-width="5"/></g>
<path d="M-49 64C-67 58-66 39-60 23C-77 5-76-21-63-43C-61-63-61-80-54-83Q-47-88-25-70Q-7-76 12-69Q32-88 41-85Q50-82 54-56C68-43 75-24 70-4Q68 8 60 18C72 39 68 60 52 67Q54 78 40 79Q25 80 19 72Q-1 76-21 71Q-34 80-47 74Q-54 71-49 64Z" fill="url(#goma)"/>
<path d="M-55-52Q-57-70-52-74Q-47-76-35-64Z" fill="#d0a6a0" stroke="none"/><path d="M23-66q10-12 17-12 5 6 6 18Z" fill="#d0a6a0" stroke="none"/>
<g fill="#888586" stroke="none"><path d="M-25-68q8 3 12-1-5 22-10 19-5-2-2-18ZM-9-71q8-2 14 2-5 26-10 25-5-1-4-27ZM9-68l9 3q-2 18-8 18-4-1-1-21ZM63-28q8-4 6-1l1 9q-15 4-18 1-3-4 11-9ZM60-10l9-2-2 9q-12 3-16 0-1-4 9-7Z"/></g>
<path d="M-38 41Q-30 22-8 23Q17 19 30 44Q40 64 16 68Q-10 73-35 63Q-43 57-38 41Z" fill="#c3c0bd" stroke="none" opacity=".8"/>
<ellipse cx="-48" cy="0" rx="13" ry="9" fill="url(#blush)" stroke="none"/><ellipse cx="31" cy="1" rx="15" ry="9.5" fill="url(#blush)" stroke="none"/>
<path d="M-55 1l3-4m1 6 4-5m1 5 3-4M23 2l4-5m1 6 4-5m1 5 3-4" fill="none" stroke="#ca8e88" stroke-width="1.4"/>
<g class="geyes" fill="#463a36" stroke="none"><ellipse cx="-37" cy="-16" rx="4.4" ry="5.4"/><ellipse cx="11" cy="-14" rx="4.6" ry="5.5"/><circle cx="-38.4" cy="-18" r="1.25" fill="#fff8e9"/><circle cx="9.7" cy="-16" r="1.25" fill="#fff8e9"/></g>
<path d="M-18-11q4-2 8 0l-4 4Z" fill="#8e6f65" stroke="none"/><path d="M-14-8q-3 8-9 4m9-4q2 9 9 4" fill="none" stroke-width="2.7"/>
<path d="M-57-9l-13-4m13 10-14 2M48-8l16-3M49-2l15 3" fill="none" stroke-width="2"/>
<path d="M36 27q-1 14-12 15-7 0-9-6" fill="none" stroke-width="3.2"/>
<g class="offer"><path d="M-49 39Q-64 13-77-15" fill="none" stroke="#68865c" stroke-width="3.8"/><path d="M-61 14q-16 0-18-15 13 1 18 15ZM-66 6q0-14 10-20 5 14-10 20Z" fill="#a5b782" stroke="#79966d" stroke-width="1.6"/><use href="#daisy" transform="translate(-78 -18) rotate(-15) scale(1.03)"/><path d="M-40 35c-8-14-15-21-22-15q-9 11 12 23" fill="url(#goma)" stroke-width="3.3"/><path d="M-58 23l4 3m-7 0 4 3" fill="none" stroke="#8e8784" stroke-width="1.6"/></g>
<path d="M-39 69l-1 4m6-3v4m67-5 1 4m5-5 1 3" fill="none" stroke="#817c7a" stroke-width="1.6"/>
</g></g>
<!-- A strawberry shortcake in its paper wrapper -->
<g transform="translate(118 224) rotate(-9)" stroke-linejoin="round" stroke-linecap="round"><ellipse cx="0" cy="7" rx="28" ry="6" fill="#ddd2bc"/><ellipse cx="-1" cy="5" rx="27" ry="6" fill="#fff9e7" stroke="#bba78f" stroke-width="1.4"/><path d="M-16-9l29 4-2 10-26-3Z" fill="#dca77d" stroke="#aa8872" stroke-width="1.4"/><path d="M-15-5l27 4-.6 3-27-3Z" fill="#fff7e5"/><path d="M-14-10q-.4-7 6-6l19 6q6 4 2 7-4 2-7-2-4 3-8-1-4 2-7-1-5 1-5-3Z" fill="#fff9ed" stroke="#ae9484" stroke-width="1.4"/><path d="M-8-18q-2-8 5-9 10-2 11 6 0 6-7 9-6 0-9-6Z" fill="#d6776f" stroke="#a9685f" stroke-width="1.3"/><path d="M-5-25l3-5 2 4 5-3-2 5 5 1-7 2Z" fill="#90a579" stroke="#74906a" stroke-width="1"/><path d="M-5-20v1m5-2v1m3 2v1m-5 1v1" stroke="#ffe2b9" stroke-width="1.5"/></g>
<g transform="translate(280 85)"><g class="heartFloat"><use href="#heart" transform="rotate(-13) scale(.9)"/></g></g><g transform="translate(301 65)"><g class="heartFloat h2"><use href="#heart" transform="rotate(14) scale(.59)"/></g></g><g transform="translate(261 65)"><g class="heartFloat h3"><use href="#heart" transform="rotate(-14) scale(.43)"/></g></g>
<g transform="translate(104 111)"><g class="flutter"><g class="wing" fill="#e6bb87" stroke="#a18667" stroke-width="1.4"><path d="M0 1Q-15-18-16-4q0 11 16 8-13 8-8 12 8 2 10-12Z"/><path d="M2 0q6-23 13-13 5 9-11 16 15-4 13 3-2 8-14-1Z"/></g><path d="M0 7l4-12m-1 0 1-4" stroke="#886a52" stroke-width="2.3" stroke-linecap="round"/></g></g>
<g class="sprigs">'''+leaves+'''</g><g class="shimmer" fill="#fffcee"><path d="M142 115l1.7 5.2 5.1 1.5-5.1 1.8-1.7 5.3-1.7-5.3-5-1.8 5-1.5ZM414 115l1 4 4 1-4 1.3-1 4-1.3-4-4-1.3 4-1Z"/></g>
</svg>'''
# Both modern href and SVG 1.1 xlink references for offline image viewers.
svg=svg.replace('<use href=', '<use xlink:href=')
Path('Peach-and-Goma.svg').write_text(svg)
