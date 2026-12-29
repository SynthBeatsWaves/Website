// A moving perspective grid. Every vertex has a world position and a projected depth.
window.sbwDrive = function(canvas, analyser, isPlaying) {
  const ctx=canvas.getContext('2d');
  const bins=new Uint8Array(256);
  const stars=Array.from({length:400},()=>[Math.random(),Math.random(),.3+Math.random()]);
  const sky=document.createElement('canvas');
  const bg=sky.getContext('2d');
  let w=0,h=0,dpr=1,shift=0,frame=0,last=0,still=true,bass=0,clock=0;
  let x0,y0,focal,unit;
  function dimensions() {
    w=canvas.clientWidth;h=canvas.clientHeight;
    if(!w||!h)return;
    dpr=Math.min(1.6,Math.max(1,1700/w),devicePixelRatio||1);
    sky.width=canvas.width=Math.round(w*dpr);
    sky.height=canvas.height=Math.round(h*dpr);
    unit=Math.min(w*.85,h);
    x0=w/2;y0=h*.485;focal=Math.min(w*1.05,h*.87);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    bg.setTransform(dpr,0,0,dpr,0,0);
    const g=bg.createLinearGradient(0,0,0,h);
    for(const [p,c] of [[0,'#030317'],[.22,'#120538'],[.39,'#51127e'],[.48,'#cc41cf'],[.5,'#310969'],[.65,'#0b0732'],[1,'#020513']])g.addColorStop(p,c);
    bg.fillStyle=g;bg.fillRect(0,0,w,h);
    const glow=bg.createRadialGradient(x0,y0,0,x0,y0,unit*.54);
    glow.addColorStop(0,'#ff609d');glow.addColorStop(.6,'#ec1ec72b');glow.addColorStop(1,'#ba22fe00');
    bg.fillStyle=glow;bg.fillRect(0,0,w,h);
    for(const [x,y,size] of stars) {
      bg.fillStyle='rgba(202,217,255,'+(.9-y*.67)+')';
      bg.fillRect(x*w,y*y0,size,size);
    }
  }
  function sun() {
    const radius=unit*(.17+bass*.012), cy=y0-unit*.127;
    ctx.save();
    ctx.beginPath();ctx.arc(x0,cy,radius,0,Math.PI*2);ctx.clip();
    const g=ctx.createLinearGradient(0,cy-radius,0,cy+radius);
    g.addColorStop(0,'#fff1b8');g.addColorStop(.35,'#ff8d80');g.addColorStop(.74,'#ff37b2');g.addColorStop(1,'#bd2df0');
    ctx.fillStyle=g;ctx.fillRect(x0-radius,cy-radius,2*radius,radius*.85);
    for(let i=0;i<9;i++){
      const top=cy+(-.14 + i*.106)*radius;
      ctx.fillRect(x0-radius,top,2*radius,radius*(.098-i*.009));
    }
    ctx.restore();
  }
  const rows=56, side=36;
  const mesh=Array.from({length:rows},()=>new Float32Array((side*2+1)*2));
  function paint() {
    if(!w||!h)return;
    ctx.drawImage(sky,0,0,w,h);
    const a=analyser();
    if(a && isPlaying() && !still) a.getByteFrequencyData(bins);else bins.fill(0);
    bass=bass*.8+((bins[1]+bins[2]+bins[3]+bins[4])/1020)*.2;
    sun();
    const drift=.18*Math.sin(clock*.42), cam=1.67+bass*.13;
    for(let i=0;i<rows;i++){
      const z=(i+2-shift%1)*.83 + Math.pow(Math.max(0,i-43),2)*.64;
      const s=focal/z, data=mesh[i], world=z+shift*.83;
      for(let k=-side;k<=side;k++){
        const x=k*.62, d=Math.max(0,Math.abs(x)-2.48);
        const block=Math.min(1,d*.38);
        const freq=bins[Math.floor(d*3+i*.7)%105]/255;
        const amp=.53*Math.sin(.54*world+x*.75)+.29*Math.sin(.96*x-.16*world)+.18*Math.sin(.65*x+.92*world);
        const y=block*(1.5+1.3*amp+.075*d+2.7*freq+.4*bass);
        const n=(k+side)*2;
        data[n]=x0+(x-drift)*s;data[n+1]=y0+(cam-y)*s;
      }
    }
    // Draw far strips first so near peaks hide distant grid lines.
    ctx.lineWidth=.85;
    for(let i=rows-2;i>=0;i--){
      const row=mesh[i],far=mesh[i+1];
      const fade=1-i/rows;
      ctx.fillStyle='hsl('+(265-i*.12)+' 80% '+(7+i*.29)+'%)';
      ctx.strokeStyle='hsla('+(195+i*1.58)+' 100% 66% / '+(.06+.81*fade)+')';
      for(const sign of [-1,1]){
        const start=sign===-1?0:(side+4)*2, end=sign===-1?(side-4)*2:side*4;
        ctx.beginPath();
        for(let j=start;j<=end;j+=2)ctx.lineTo(row[j],row[j+1]);
        for(let j=end;j>=start;j-=2)ctx.lineTo(far[j],far[j+1]);
        ctx.closePath();ctx.fill();
        for(let j=start;j<=end;j+=2){ctx.moveTo(far[j],far[j+1]);ctx.lineTo(row[j],row[j+1]);}
        ctx.stroke();
        const ix=(side+sign*4)*2,mid=(side+sign*2)*2;
        ctx.lineWidth=1+fade*2;ctx.strokeStyle='#f150ff';
        ctx.beginPath();ctx.moveTo(row[ix],row[ix+1]);ctx.lineTo(far[ix],far[ix+1]);ctx.stroke();
        if((i+Math.floor(shift))%4<2){
          ctx.strokeStyle='rgba(149,187,255,'+fade*.95+')';
          ctx.beginPath();ctx.moveTo(row[mid],row[mid+1]);ctx.lineTo(far[mid],far[mid+1]);ctx.stroke();
        }
        ctx.lineWidth=.85;
        ctx.strokeStyle='hsla('+(195+i*1.58)+' 100% 66% / '+(.06+.81*fade)+')';
      }
    }
    const mist=ctx.createLinearGradient(0,y0-h*.11,0,y0+h*.16);
    mist.addColorStop(0,'#d160ff00');mist.addColorStop(.4,'#d586ff47');mist.addColorStop(1,'#b17eff00');
    ctx.fillStyle=mist;ctx.fillRect(0,0,w,h);
    const shade=ctx.createLinearGradient(0,h*.57,0,h);
    shade.addColorStop(0,'#03011500');shade.addColorStop(1,'#020211ec');
    ctx.fillStyle=shade;ctx.fillRect(0,0,w,h);
  }
  function loop(now){
    if(still||canvas.parentElement.hidden)return;
    if(now-last>=32){
      const delta=Math.min(.075,(now-last)/1000);
      shift+=delta*(isPlaying()?6+bass*6:1.9);
      clock+=delta;last=now;paint();
    }
    frame=requestAnimationFrame(loop);
  }
  function stop(){cancelAnimationFrame(frame);}
  function start(paused){
    stop();still=paused;last=performance.now();dimensions();paint();
    if(!paused)frame=requestAnimationFrame(loop);
  }
  new ResizeObserver(()=>{if(!canvas.parentElement.hidden){dimensions();paint();}}).observe(canvas);
  return {start,stop};
};

