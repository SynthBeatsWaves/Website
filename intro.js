// Included at the beginning of the document so that the cover can paint during load.
// The logo is always the unmodified image. SVG provides only a fleeting highlight.
(() => {
  const stage = document.getElementById('sbw-intro');
  if (!stage.showModal || !window.requestAnimationFrame) return;
  const mark = stage.querySelector('.ignition');
  const logo = mark.querySelector('img');
  const canvas = stage.querySelector('canvas');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const seen = 'sbw.intro.1';
  let frame, deadline, startTime, exitTime, last, replaying, ready;
  const clamp = n => Math.max(0, Math.min(1,n));
  const ease = t => t*t*(3-2*t);
  const PI = Math.PI;
  const stars = Array.from({length:270}, () => ({
    theta:Math.random()*PI*2, z:Math.random(), size:Math.random()+.3
  }));

  function close(){
    clearTimeout(deadline);
    cancelAnimationFrame(frame);
    if (stage.open) stage.close();
    document.documentElement.classList.remove('intro-active','intro-docking');
    stage.classList.remove('lit','leaving');
    mark.style.transform = '';
    canvas.width=1;
  }

  function open(replay=false){
    if(stage.open)return;
    replaying=replay;
    startTime=exitTime=last=0;
    ready=false;
    stage.showModal();
    deadline=setTimeout(close,4200);
    document.documentElement.classList.add('intro-active');
    const scene = document.body.classList.contains('home');
    if(!scene || replay)ready=true;
    else {
      const city=new Image();
      city.onload=city.onerror=()=>{ready=true;};
      city.src='/assets/city.webp';
    }
    frame=requestAnimationFrame(paint);
  }

  function paint(now){
    if(!stage.open)return;
    frame=requestAnimationFrame(paint);
    if(!logo.complete)return;
    if(!logo.naturalWidth){close();return;}
    if(!startTime){
      startTime=now;
      stage.classList.add('lit');
    }
    const t=(now-startTime)/1000;
    if(reduce.matches){
      if(t>1.4)close();
      return;
    }
    if(!exitTime && t>=1.85 && (ready || t>2.7) && document.readyState!=='loading'){
      exitTime=now;
      stage.classList.add('leaving');
    }
    if(exitTime){
      const v=ease(clamp((now-exitTime)/640));
      if(v>=1){close();return;}
      const target=!replaying && document.querySelector('.signal img');
      const box=target && target.getBoundingClientRect();
      if(box && box.top>=0 && box.bottom<=innerHeight && !scrollY){
        document.documentElement.classList.add('intro-docking');
        const x=box.left+box.width/2-stage.clientWidth/2;
        const y=box.top+box.height/2-stage.clientHeight/2;
        mark.style.transform='translate('+x*v+'px,'+y*v+'px) scale('+(1+(box.width/mark.offsetWidth-1)*v)+')';
      } else {
        mark.style.transform='scale('+(1+v*.13)+')';
        mark.style.opacity=String(1-v);
      }
    }
    if(now-last<28)return;
    last=now;
    const w=stage.clientWidth,h=stage.clientHeight,r=mark.offsetWidth/2;
    const dpr=Math.min(1.5,devicePixelRatio||1,1800/Math.max(w,h));
    const g=canvas.getContext('2d');
    if(!g)return;
    if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){
      canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
    }
    g.setTransform(dpr,0,0,dpr,0,0);
    g.clearRect(0,0,w,h);
    g.translate(w/2,h/2);
    const swell=Math.exp(-Math.pow((t-1.04)*6,2));
    const power=ease(clamp(t/.75));
    g.globalCompositeOperation='lighter';
    for(const s of stars){
      const depth=1.1-(s.z+t*.1+.13*power)%1;
      const dist=r*.95/depth;
      const x=Math.cos(s.theta)*dist,y=Math.sin(s.theta)*dist;
      g.fillStyle=x<0?'#56cfff':'#ca8aff';
      g.globalAlpha=clamp(.62*depth*s.size*power);
      const px=s.size*(1.2+swell);
      g.fillRect(x,y,px,px);
    }
    // Sound-wave filaments radiate outwards from the earcups.
    const span=w/2-r*.52,alpha=clamp((t-.16)*2.3);
    for(const side of [-1,1]){
      for(let i=0;i<19;i++){
        g.beginPath();
        g.globalAlpha=alpha*(i%6===0?.5:.16);
        g.strokeStyle=side<0?'#29bfff':'#a355ff';
        g.lineWidth=i%6===0?1.25:.65;
        for(let n=0;n<=120;n++){
          const q=n/120;
          const dist=span*q;
          const x=dist+r*.52;
          const a=(t*4.4-dist/85)+side*.45;
          const envelope=Math.sin(q*PI)*(.7+.7*swell);
          const y=r*(.36*Math.sin(a+i*.068)+.13*Math.cos(a*1.75+i*.13)+(i-9)*.016)*envelope;
          g.lineTo(side*x,y-r*.05);
        }
        g.stroke();
      }
    }
    // Counter-rotating graduated arcs. The white crest coincides with the central peak.
    const radius=r*(1.07+.18*(1-power)+swell*.045);
    for(let i=0;i<216;i++){
      const a=2*PI*i/216;
      const bar=(i%9===0?.047:.013)+.06*swell*Math.pow(Math.cos(6*a),2);
      g.globalAlpha=power*(i%9===0?.74:.32);
      g.strokeStyle=Math.cos(a)<0?'#6bcaff':'#bc8bff';
      g.lineWidth=1;
      g.beginPath();
      g.moveTo(Math.cos(a)*radius,Math.sin(a)*radius);
      g.lineTo(Math.cos(a)*radius*(1+bar),Math.sin(a)*radius*(1+bar));
      g.stroke();
    }
    for(let i=0;i<4;i++){
      const a=i*PI/2+(i%2?1:-1)*(.62*t+.52*power);
      g.strokeStyle=i%2?'#ac76ff':'#46dcff';
      g.globalAlpha=power*.85;
      g.lineWidth=1.5;
      g.beginPath();g.arc(0,0,radius*(i%2?1.068:1.09),a,a+.58);g.stroke();
    }
    if(t>.95 && t<1.82){
      const spread=(t-.95)/.87;
      g.strokeStyle='#99dcff';g.globalAlpha=.42*(1-spread)**2;
      g.beginPath();g.arc(0,0,r*(1+1.8*spread),0,2*PI);g.stroke();
    }
  }

  stage.querySelector('button').addEventListener('click',close);
  stage.addEventListener('cancel',e=>{e.preventDefault();close();});
  window.addEventListener('pagehide',close);
  window.addEventListener('hashchange',close);
  document.addEventListener('click',e=>{
    if(e.target.closest('#intro-replay')){
      mark.style.opacity='';
      open(true);
    }
  });
  document.documentElement.classList.add('intro-enabled');
  let play=!reduce.matches && !location.hash &&
    performance.getEntriesByType('navigation')[0]?.type!=='back_forward';
  try{
    if(sessionStorage.getItem(seen))play=false;
    if(play)sessionStorage.setItem(seen,'1');
  }catch(_){}
  if(play)open();
})();
