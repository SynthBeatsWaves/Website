const catalog=document.querySelector('#catalog');
if(catalog){
 const form=document.querySelector('#filters'), count=document.querySelector('#results'), cards=[...catalog.children], norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'').replace(/ø/g,'o').replace(/[^a-z0-9]+/g,' ').trim();
 function filter(){
   const q=norm(form.q.value.trim()), genre=form.genre.value, order=form.order.value, quality=form.quality.value;
   const number=(el,key)=>el.dataset[key]?Number(el.dataset[key]):-1;
   const sorted=[...cards].sort((a,b)=>{
    if(order==='new')return number(b,'date')-number(a,'date');
    if(order==='old'){const aa=number(a,'date'),bb=number(b,'date');return (aa<0?Infinity:aa)-(bb<0?Infinity:bb)}
    if(order==='views')return number(b,'views')-number(a,'views');
    if(order==='az')return a.dataset.title.localeCompare(b.dataset.title);
    return 0;
   });
   let n=0;
   for(const el of sorted){el.hidden=Boolean(q&&!norm(el.dataset.search).includes(q)||genre&&el.dataset.genre!==genre||quality&&(quality==='4k'?el.dataset.video!=='4k':el.dataset.quality!==quality)); if(!el.hidden)n++}
   if(sorted.some((el,i)=>catalog.children[i]!==el))catalog.append(...sorted);
   count.textContent=n?n+' '+(n===1?'track':'tracks')+' shown':'No tracks match. Try a different search or filter.';
 }
 form.addEventListener('submit',e=>e.preventDefault());form.addEventListener('input',filter);form.addEventListener('change',filter); filter();
}
document.addEventListener('play',event=>{if(event.target instanceof HTMLAudioElement){for(const audio of document.querySelectorAll('audio'))if(audio!==event.target)audio.pause()}},true);
const canvas=document.querySelector('#signal-wave');
if(canvas&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
 const c=canvas.getContext('2d'); let w,h,d;
 const size=()=>{d=Math.min(1.5,devicePixelRatio||1);w=canvas.clientWidth;h=canvas.clientHeight;canvas.width=w*d;canvas.height=h*d;c.setTransform(d,0,0,d,0,0)};
 size();window.addEventListener('resize',size,{passive:true});
 let onscreen=true,last=0;new IntersectionObserver(e=>onscreen=e[0].isIntersecting).observe(canvas);
 const draw=t=>{
  requestAnimationFrame(draw);if(!onscreen||document.hidden||t-last<32)return;last=t;c.clearRect(0,0,w,h);
  const cx=w*.70,cy=h*.64,ts=t/1000;
  for(let row=0;row<19;row++){
   const z=.22+row*.076,k=1/(.5+z*.7);c.beginPath();
   for(let i=0;i<=88;i++){
    const x=(i/88-.5)*2.65;
    const y=Math.sin(x*8-z*8-ts*1.2)*(.3+.7*Math.cos(x*1.2)**2)+.48*Math.sin(x*4+z*13+ts*.65);
    const px=cx+x*w*.58*k,py=cy+(z-.7)*h*.39+(y*24+z*17)*k;
    if(i===0)c.moveTo(px,py);else c.lineTo(px,py);
   }
   c.strokeStyle='hsla('+ (223+row*3)+',91%,68%,'+(.09+row*.012)+')';c.lineWidth=1;c.stroke();
  }
 };
 requestAnimationFrame(draw);
}
const scene=document.querySelector('.hero'), interlude=document.querySelector('.interlude'), motion=matchMedia('(prefers-reduced-motion: reduce)');
if(scene&&interlude){
 let tick=0;
 const paint=()=>{
  tick=0;
  const sy=motion.matches?0:Math.max(0,Math.min(scene.offsetHeight,scrollY));
  scene.style.setProperty('--hero-y',sy*.22+'px');
  scene.style.setProperty('--hero-zoom',1.04+sy*.00016);
  const box=interlude.getBoundingClientRect();
  const drift=motion.matches?0:Math.max(-95,Math.min(95,(innerHeight/2-box.top-box.height/2)*.16));
  interlude.style.setProperty('--field-y',drift+'px');
 };
 const queue=()=>{if(!tick)tick=requestAnimationFrame(paint)};
 addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue,{passive:true});motion.addEventListener('change',queue);queue();
}
