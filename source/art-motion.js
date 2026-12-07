/* Decorative 2.5D only. The existing Three.js GLB viewer is deliberately independent. */
const ART_MOTION = (() => {
 const preferenceKey='lz-art-motion-preference';
 const media=matchMedia('(prefers-reduced-motion: reduce)');
 const fine=matchMedia('(hover: hover) and (pointer: fine)');
 let manual;try{manual=localStorage.getItem(preferenceKey)}catch{}
 let entries=[],observer=null,events=null,pendingFrame=0,pendingPointer=null;
 const reduced=()=>media.matches||manual==='reduce';
 const editing=()=>document.activeElement?.matches('textarea,input:not([type=checkbox]):not([type=radio]),[contenteditable=true]');
 function reset(entry){entry.art.classList.remove('is-engaged','is-pressed');entry.tilt.style.transform='';clearTimeout(entry.touchTimer)}
 function sync(){
  const quiet=reduced();document.documentElement.dataset.artMotion=quiet?'reduced':'full';
  for(const entry of entries){const run=entry.visible&&!document.hidden&&!quiet&&!editing();entry.art.dataset.artRunning=String(run);if(!run)reset(entry)}
  const toggle=document.querySelector('[data-art-reduced]');if(toggle){toggle.checked=quiet;toggle.disabled=media.matches;toggle.setAttribute('aria-describedby','art-motion-note')}
 }
 function cleanup(){observer?.disconnect();observer=null;events?.abort();events=null;cancelAnimationFrame(pendingFrame);pendingFrame=0;pendingPointer=null;for(const entry of entries){entry.art.dataset.artRunning='false';reset(entry)}entries=[]}
 function pointer(entry,event){
  if(event.pointerType!=='mouse'||!fine.matches||reduced()||entry.art.dataset.artRunning!=='true')return;
  const rect=entry.host.getBoundingClientRect(),x=Math.max(-1,Math.min(1,(event.clientX-rect.left)/rect.width*2-1)),y=Math.max(-1,Math.min(1,(event.clientY-rect.top)/rect.height*2-1));
  pendingPointer={entry,x,y};
  if(!pendingFrame)pendingFrame=requestAnimationFrame(()=>{pendingFrame=0;const p=pendingPointer;pendingPointer=null;if(!p||p.entry.art.dataset.artRunning!=='true'||!p.entry.art.classList.contains('is-engaged'))return;const degrees=p.entry.kind>=6?2.8:1.8;p.entry.tilt.style.transform=`perspective(650px) translateY(-3px) rotateX(${(-p.y*degrees).toFixed(2)}deg) rotateY(${(p.x*degrees).toFixed(2)}deg)`});
 }
 function span(name){const el=document.createElement('span');el.className=name;return el}
 function enhance(art,index){
  const kind=Number([...art.classList].find(n=>/^art-[0-7]$/.test(n))?.slice(4));if(!Number.isInteger(kind))return;
  const style=getComputedStyle(art);if(style.backgroundImage==='none')return;
  const image=style.backgroundImage,size=style.backgroundSize,position=style.backgroundPosition;
  const tilt=span('art-tilt'),drift=span('art-drift'),graphic=span('art-graphic'),light=span('art-highlight'),glow=span('art-glow');
  graphic.style.backgroundImage=image;graphic.style.backgroundSize=size;graphic.style.backgroundPosition=position;
  light.style.maskImage=image;light.style.webkitMaskImage=image;light.style.maskSize=size;light.style.webkitMaskSize=size;light.style.maskPosition=position;light.style.webkitMaskPosition=position;
  if(kind===1){for(let j=0;j<3;j++){const layer=span('art-layer-light');layer.style.animationDelay=`-${(index*.83+j*1.7).toFixed(2)}s`;layer.style.top=(26+j*19)+'%';light.append(layer)}}
  else{const sheen=span('art-shimmer');sheen.style.animationDelay=`-${((index*.67+kind*.79)%7).toFixed(2)}s`;light.append(sheen)}
  drift.style.animationDelay=`-${((index*.73+kind*.41)%6).toFixed(2)}s`;
  light.style.animationDelay=`-${((index*.53+kind*.97)%5).toFixed(2)}s`;
  drift.append(graphic,light);
  if(kind===4){for(let j=0;j<2;j++){const orbit=span('art-orbit art-orbit-'+j),traveller=span('art-traveller');traveller.style.animationDelay=`-${(index*.91+j*3.4).toFixed(2)}s`;orbit.append(traveller);drift.append(orbit)}}
  tilt.append(drift);art.append(glow,tilt);art.style.backgroundImage='none';art.classList.add('art-motion');art.dataset.artKind=String(kind);art.dataset.artRunning='false';
  const host=art.closest('.module-card,.personal-option,.personal-card,.mobile-current,.journey-next')||art;
  const entry={art,tilt,host,kind,visible:false,touchTimer:0};entries.push(entry);observer?.observe(art);
  const options={signal:events.signal,passive:true};
  host.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'&&fine.matches&&!reduced()&&entry.art.dataset.artRunning==='true'){art.classList.add('is-engaged');pointer(entry,e)}},options);
  host.addEventListener('pointermove',e=>pointer(entry,e),options);
  host.addEventListener('pointerleave',()=>reset(entry),options);
  host.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'||reduced()||art.dataset.artRunning!=='true')return;clearTimeout(entry.touchTimer);art.classList.add('is-pressed');tilt.style.transform='perspective(650px) translateY(-2px) rotateZ(.5deg)';entry.touchTimer=setTimeout(()=>reset(entry),280)},options);
  host.addEventListener('pointerup',()=>{if(art.classList.contains('is-pressed'))reset(entry)},options);
  host.addEventListener('pointercancel',()=>reset(entry),options);
 }
 function mount(root){
  cleanup();events=new AbortController();
  if('IntersectionObserver' in window)observer=new IntersectionObserver(records=>{for(const r of records){const entry=entries.find(e=>e.art===r.target);if(entry)entry.visible=r.isIntersecting&&r.intersectionRatio>0}sync()},{threshold:0});
  root.querySelectorAll('.module-art:not(.art-motion),.home-art:not(.art-motion)').forEach(enhance);
  const toggle=root.querySelector('[data-art-reduced]');toggle?.addEventListener('change',()=>{manual=toggle.checked?'reduce':'system';try{localStorage.setItem(preferenceKey,manual)}catch{}sync()},{signal:events.signal});sync();
 }
 media.addEventListener('change',sync);document.addEventListener('visibilitychange',sync);document.addEventListener('focusin',sync);document.addEventListener('focusout',()=>queueMicrotask(sync));window.addEventListener('pagehide',()=>{for(const e of entries)e.art.dataset.artRunning='false'});window.addEventListener('pageshow',sync);
 return {mount,cleanup};
})();
