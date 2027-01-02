(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const all = (s, root = document) => [...root.querySelectorAll(s)];
  const tracks = window.SBW_TRACKS;
  const audio = $('#audio'), deck = $('#deck'), modal = $('#queue');
  const body = document.body, seek = $('.seek input'), volume = $('.volume input');
  const visual = $('#visual'), surface = $('#surface');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const trackById = id => tracks.find(t => t.id === id);
  const cmd = key => $('[data-cmd="' + key + '"]');
  let current = trackById($('#main').dataset.first) || tracks[0], started = false;
  let noticeTimer = 0, context, analyser, source, fx, pausedFx = reduced.matches;
  let library;
  let activeNav, lastFocus, dustFrame, lastPaint = 0;
  const playing = () => !audio.paused && !audio.ended;
  function time(seconds) {
    const t = Math.floor(seconds || 0);
    return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0');
  }
  function notify(message) {
    const box = $('#notice');
    clearTimeout(noticeTimer);
    box.textContent = message;
    box.hidden = false;
    noticeTimer = setTimeout(() => { box.hidden = true; }, 3900);
  }
  function glyph(button, name, label) {
    $('use', button)?.setAttribute('href','#ic-' + name);
    button.setAttribute('aria-label',label);
    if (button.hasAttribute('title')) button.title = label;
  }
  function refreshButtons() {
    const on = playing();
    all('[data-cmd="toggle"]').forEach(button => {
      glyph(button, on ? 'pause' : 'play', (on ? 'Pause ' : 'Play ') + current.title);
      if ($('span', button)) $('span', button).textContent = on ? 'Pause' : (audio.currentTime > 0 && !audio.ended ? 'Resume' : button.closest('.spot')?'Play':'Listen now');
    });
    all('[data-play]').forEach(button => {
      const track = trackById(button.dataset.play);
      const active = on && track === current;
      glyph(button,active ? 'pause' : 'play',(active ? 'Pause ' : 'Play ') + track.title);
      button.classList.toggle('on',active);
      if (button.classList.contains('ed-play')) $('span',button).textContent = active ? 'Pause' : (button.closest('.feature') ? 'Play track' : 'Play');
    });
    all('.song').forEach(b => {
      b.classList.toggle('on', b.dataset.song === current.id);
      b.setAttribute('aria-current',String(b.dataset.song === current.id));
    });
    library?.refresh();
    if ('mediaSession' in navigator) navigator.mediaSession.playbackState = on ? 'playing' : 'paused';
  }
  function syncTrack() {
    $('#now-title').textContent = current.title;
    $('#current').href = current.detail;
    $('.now-cover').src = current.cover;
    $('.visual-title h2').textContent = current.title;
    seek.max = current.length;
    $('.total').textContent = time(Math.round(current.length));
    if (started && 'mediaSession' in navigator && 'MediaMetadata' in window) {
      navigator.mediaSession.metadata = new MediaMetadata({
        artist:'XALPHYN', title:current.title, album:'SynthBeatsWaves',
        artwork:[{src:current.cover, type:'image/webp'}]
      });
    }
    refreshButtons();
    displayProgress();
  }
  const wave = $('.seek canvas'), pen = wave.getContext('2d');
  function drawWave() {
    const w = wave.clientWidth, h = wave.clientHeight, scale = Math.min(2,devicePixelRatio || 1);
    if (!w || !h) return;
    if (wave.width !== Math.round(w*scale) || wave.height !== Math.round(h*scale)) {
      wave.width = Math.round(w*scale); wave.height = Math.round(h*scale);
    }
    pen.setTransform(scale,0,0,scale,0,0);
    pen.clearRect(0,0,w,h);
    const count = Math.max(20, Math.floor(w/(h<30 ? 3.5 : 4.1)));
    const step = w/count;
    const gradient = pen.createLinearGradient(0,0,w,0);
    gradient.addColorStop(0,'#3dedff');gradient.addColorStop(.5,'#716eff');gradient.addColorStop(1,'#cc70ff');
    const progress = Number(seek.value) / Number(seek.max);
    pen.lineWidth = Math.max(1,step*.54); pen.lineCap = 'round';
    for (let i=0;i<count;i++) {
      const x = (i+.5)*step;
      const peak = current.peaks[Math.floor(i*current.peaks.length/count)] ?? 39;
      const v = Math.max(.3, Math.pow(peak / 100, 1.42) * h * .44);
      pen.strokeStyle = gradient;
      pen.globalAlpha = (i/count <= progress || !started) ? .96 : .38;
      pen.beginPath(); pen.moveTo(x,h/2-v); pen.lineTo(x,h/2+v); pen.stroke();
    }
    pen.globalAlpha = 1;
    if (started) {
      pen.fillStyle = '#fff';pen.fillRect(Math.max(0,Math.min(w-2,w*progress)), 1, 2, h-2);
    }
  }
  function displayProgress() {
    if (Number.isFinite(audio.duration)) seek.max = audio.duration;
    seek.value = audio.currentTime || 0;
    $('.elapsed').textContent = time(audio.currentTime);
    seek.setAttribute('aria-valuetext', time(audio.currentTime)+' of '+time(Math.round(current.length)));
    drawWave();
  }
  function positionDeck() {
    const slot = $('#player-space');
    const rect = slot?.getBoundingClientRect();
    const inline = !!rect && visual.hidden && (!started || (rect.bottom > 0 && rect.top < innerHeight));
    deck.classList.toggle('inline',inline);
    body.classList.toggle('has-player',started || !visual.hidden);
    deck.style.top = inline ? (scrollY + rect.top) + 'px' : '';
  }
  addEventListener('scroll',positionDeck,{passive:true});
  new ResizeObserver(positionDeck).observe(surface);
  new ResizeObserver(drawWave).observe(wave);
  function connectAnalysis() {
    try {
      if (!context) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (!AudioContext) return;
        context = new AudioContext();
        analyser = context.createAnalyser();
        analyser.fftSize = 512;
        analyser.smoothingTimeConstant = .83;
        source = context.createMediaElementSource(audio);
        source.connect(analyser);
        analyser.connect(context.destination);
      }
      if (context.state === 'suspended') context.resume().catch(() => {});
    } catch (_) { analyser = null; }
  }
  function loadTrack(track) {
    current = track;
    audio.src = current.file;
    started = true;
    positionDeck();
    syncTrack();
  }
  async function start(track=current) {
    if(!track || !library.playable(track))return;
    if (!visual.hidden || context || ($('#dust') && !frozen && !reduced.matches)) connectAnalysis();
    if (current !== track || !audio.getAttribute('src') || audio.error) loadTrack(track);
    else if(audio.ended)audio.currentTime=0;
    try {
      await audio.play();
      if (track === current) $('#notice').hidden = true;
    } catch (err) {
      if (err.name !== 'AbortError' && current === track) notify('Couldn’t play this file. Try again or open the track to download it.');
    }
  }
  function toggle(track=current) {
    if (track === current && playing()) audio.pause();
    else start(track);
  }
  function skip(delta) { library.move(delta,false); }
  audio.volume = .8;
  audio.addEventListener('timeupdate',displayProgress);
  audio.addEventListener('loadedmetadata',displayProgress);
  audio.addEventListener('play',refreshButtons);
  audio.addEventListener('pause',refreshButtons);
  audio.addEventListener('playing',()=>library.played(current));
  audio.addEventListener('ended',()=>library.move(1,true));
  audio.addEventListener('error',()=>{refreshButtons(); notify('Audio unavailable. Try again or open the track page.');});
  seek.addEventListener('input',()=>{
    const at = Number(seek.value);
    if (!started) loadTrack(current);
    audio.currentTime = at;
    displayProgress();
  });
  volume.addEventListener('input',()=>{audio.volume=Number(volume.value)/100;audio.muted=false;});
  audio.addEventListener('volumechange',()=>{
    const off = audio.muted || audio.volume===0;
    volume.value = off ? 0 : audio.volume*100;
    volume.style.setProperty('--v',volume.value+'%');
    glyph(cmd('mute'),off ? 'silent':'sound',off?'Unmute':'Mute');
  });
  if ('mediaSession' in navigator) {
    const actions = {
      play:()=>start(), pause:()=>audio.pause(), nexttrack:()=>skip(1), previoustrack:()=>skip(-1),
      seekto:x=>{if (Number.isFinite(x.seekTime)) audio.currentTime=x.seekTime;}
    };
    Object.entries(actions).forEach(([key,fn])=>{try{ navigator.mediaSession.setActionHandler(key,fn); }catch(_){}});
  }
  function buildQueue(){
    $('.songs',modal).replaceChildren();
    for (const track of library.queue()) {
      const row = document.createElement('button');
    row.className='song'; row.dataset.song=track.id;
      const cover = new Image(52,52); cover.alt='';cover.loading='lazy';cover.src=track.cover;
      const title = document.createElement('span'), length=document.createElement('small');
      title.textContent=track.title;length.textContent=time(Math.round(track.length));
      row.append(cover,title,length);$('.songs',modal).append(row);
    }
    refreshButtons();
  }
  modal.addEventListener('click',e=>{
    if (e.target!==modal) return;
    const r=modal.getBoundingClientRect();
    if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) modal.close();
  });
  const sceneMode=$('#scene-mode');
  function setScene(tunnel){
    sceneMode.setAttribute('aria-pressed',String(tunnel));
    sceneMode.textContent=tunnel?'Switch to highway':'Switch to tunnel';
    fx?.setTunnel(tunnel);
  }
  sceneMode.onclick=()=>{
    const tunnel=sceneMode.getAttribute('aria-pressed')!=='true';
    setScene(tunnel);
    try{localStorage.setItem('sbw:scene',tunnel?'tunnel':'highway')}catch{}
  };
  function openVisual() {
    lastFocus=document.activeElement;
    glyph(cmd('visual'),'expand','Exit 3D visualizer');
    visual.hidden=false;
    surface.inert=true;
    body.classList.add('immersive');
    positionDeck();
    connectAnalysis();
    if (!fx) fx=window.sbwDrive($('canvas',visual),()=>analyser,playing);
    fx.start(pausedFx);
    try{setScene(localStorage.getItem("sbw:scene")==="tunnel")}catch{}
    glyph(cmd('motion'),pausedFx?'play':'pause',pausedFx?'Animate scene':'Pause animation');
    cmd('exit').focus({preventScroll:true});
  }
  function exitVisual() {
    if(visual.hidden) return;
    fx?.stop();visual.hidden=true;surface.inert=false;
    glyph(cmd('visual'),'expand','Open 3D visualizer');
    body.classList.remove('immersive');
    positionDeck();lastFocus?.focus({preventScroll:true});
  }
  const handlers = {
    toggle:()=>toggle(), prev:()=>skip(-1), next:()=>skip(1),
    mute:()=>{if(!audio.volume){audio.volume=.8;audio.muted=false;}else audio.muted=!audio.muted;},
    queue:()=>{buildQueue();modal.showModal();$('.song.on',modal)?.scrollIntoView({block:'center'});},
    close:()=>modal.close(), visual:()=>visual.hidden?openVisual():exitVisual(),exit:exitVisual,
    motion:()=>{
      pausedFx=!pausedFx;fx.start(pausedFx);
      glyph(cmd('motion'),pausedFx?'play':'pause',pausedFx?'Animate scene':'Pause animation');
    }
  };
  function setNav(open){
    $('#menu').classList.toggle('open',open);
    $('#hamburger').setAttribute('aria-expanded',String(open));
    glyph($('#hamburger'),open?'close':'menu', open?'Close navigation':'Open navigation');
  }
  async function copyCredit(button){
    const text=button.dataset.credit;
    try{await navigator.clipboard.writeText(text);}
    catch(_){
      const temp=document.createElement('textarea');
      temp.value=text;temp.readOnly=true;button.after(temp);temp.select();
      const ok=document.execCommand('copy');
      if(!ok){notify('Select and copy the credit below.');return;}
      temp.remove();button.focus();
    }
    $('span',button).textContent='Copied';glyph(button,'check','Credit copied');
    setTimeout(()=>{$('span',button).textContent='Copy credit';glyph(button,'copy','Copy credit');},2300);
  }
  document.addEventListener('click',e=>{
    const btn=e.target.closest('button');
    if(btn?.closest('.scene-tools')&&btn.hasAttribute('data-open-scene')){openVisual();return;}
    if(btn && btn.id==='hamburger'){setNav(!$('#menu').classList.contains('open'));return;}
    if($('#menu').classList.contains('open')) setNav(false);
    if(btn?.dataset.cmd){handlers[btn.dataset.cmd]();return;}
    if(btn?.dataset.play){
      const item=trackById(btn.dataset.play);
      if(!library.playable(item))return;
      library.select(item,!!btn.closest('#track-list'));
      toggle(item);return;
    }
    if(btn?.dataset.song){modal.close();start(trackById(btn.dataset.song));return;}
    if(btn?.dataset.credit){copyCredit(btn);return;}
    const a=e.target.closest('a[href]');
    if(!a || a.target || a.hasAttribute('download') || e.button || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || a.origin!==location.origin) return;
    if(!a.pathname.endsWith('/')) return;
    if(!visual.hidden) exitVisual();
    if(a.pathname===location.pathname && a.search===location.search && a.hash) {
      const hit=document.getElementById(a.hash.slice(1));
      if(hit){if(hit.matches("details"))hit.open=true;e.preventDefault();history.replaceState(history.state,'',a);hit.scrollIntoView();if(hit.id==='main') hit.focus({preventScroll:true});}
      return;
    }
    e.preventDefault();visit(new URL(a.href));
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && !modal.open){if(!visual.hidden)exitVisual();else setNav(false);}
    if(e.code==='Space' && !e.repeat && !modal.open && (e.target===body || e.target===$('#main')) && (started || body.classList.contains('home'))){e.preventDefault();toggle();}
  });


  // Preserve search and filter selections in the address bar, including on Back.
  function initSearch(){
    const form=$('#filters');
    if (!form) return;
    const list=$('#catalog'), releases=all('.release',list);
    const inputs=all('input,select',form), params=new URLSearchParams(location.search);
    for(const el of inputs) if(params.has(el.id)){
      const value=params.get(el.id);
      if(el.tagName==='INPUT'||[...el.options].some(o=>o.value===value)) el.value=value;
    }
    const simplify=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f'’]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
    const searchIndex=new Map(releases.map(item=>{
      const url=$('a',item).getAttribute('href');
      const editions=tracks.filter(t=>t.page===url);
      return [item,[item.dataset.name,item.dataset.genre,...editions.flatMap(t=>[t.title,t.lyrics?.text||''])].map(simplify)];
    }));
    const sorts = {
      new:(a,b)=>b.date.localeCompare(a.date),old:(a,b)=>a.date.localeCompare(b.date),
      name:(a,b)=>a.name.localeCompare(b.name),popular:(a,b)=>b.views-a.views,quality:(a,b)=>b.bitrate-a.bitrate
    };
    function update(){
      const genre=$('#genre').value, format=$('#format').value;
      const q=simplify($('#term').value);
      $('#reset-music').hidden=!inputs.some(el=>el.tagName==='INPUT'?el.value:el.selectedIndex>0);
      const sort=sorts[$('#order').value];
      let count=0;
      releases.sort((a,b)=>sort(a.dataset,b.dataset));
      for(const item of releases){
        const d=item.dataset;
        const hasFormat=format==='high'?Number(d.bitrate)>=192:d.formats.includes(format);
        const matched=searchIndex.get(item).some(value=>value.includes(q));
        item.hidden=!(matched && d.genre.includes(genre) && hasFormat);
        list.append(item);
        if(!item.hidden)count++;
      }
      $('#count').textContent=count+' track'+(count===1?'':'s');
      $('#empty').hidden=count!==0;
      const u=new URL(location.href);
      for(const el of inputs) {
        if(el.value && el.selectedIndex!==0) u.searchParams.set(el.id,el.value);
        else u.searchParams.delete(el.id);
      }
      if(u.href!==location.href) history.replaceState(history.state,'',u);
      docURL=location.pathname+location.search;
    }
    form.addEventListener('submit',e=>e.preventDefault());
    form.addEventListener('input',update);
    form.addEventListener('reset',()=>requestAnimationFrame(update));update();
  }
  function recordShelf(){
    const rail=$('.shelf');
    if(!rail)return;
    const records=all('article',rail);
    const [prev,next]=all('.stepper button');
    let queued=false;
    function draw(){
      queued=false;
      const middle=rail.scrollLeft+rail.clientWidth/2;
      const motion=!frozen&&!reduced.matches;
      for(const item of records){
        const displacement=(item.offsetLeft+item.offsetWidth/2-middle)/rail.clientWidth;
        const lean=motion?Math.max(-1,Math.min(1,displacement*2)):0;
        item.style.setProperty('--yaw',(-lean*28)+'deg');
        item.style.setProperty('--z',(-Math.abs(lean)*55)+'px');
      }
      prev.disabled=rail.scrollLeft<2;
      next.disabled=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2;
    }
    function refresh(){if(!queued){queued=true;requestAnimationFrame(draw)}}
    rail.addEventListener('scroll',refresh,{passive:true});
    new ResizeObserver(refresh).observe(rail);
    for(const b of [prev,next])b.onclick=()=>{
      const pitch=records[1].offsetLeft-records[0].offsetLeft;
      rail.scrollBy({left:Number(b.dataset.step)*pitch,behavior:reduced.matches||frozen?'instant':'smooth'});
    };
    draw();
  }
  let frozen=false;
  function setupFilms(){
    const input=$('#find-film');
    if(!input)return;
    const tiles=all('.film-wall article');
    $('#film-tools').hidden=false;
    input.oninput=()=>{
      const parts=input.value.toLowerCase().trim().split(/\s+/);
      let found=0;
      for(const item of tiles){
        item.hidden=!parts.every(q=>item.dataset.filter.toLowerCase().includes(q));
        if(!item.hidden)found++;
      }
      $('#film-count').textContent=found?found+' of '+tiles.length+' recordings':'No matches. Try a title or year.';
    };
    input.oninput();
  }
  function setupWiki(){
    const input=$('#lookup');
    if(!input)return;
    const groups=all('.directory section,.chronology');
    const entries=all('.directory a,.chronology > a').map(a=>[a,(a.innerText+' '+(a.dataset.search||'')+' '+a.href).toLowerCase()]);
    function filter(){
      const terms=input.value.trim().toLowerCase().split(/\s+/);
      let n=0;
      for(const [a,key] of entries){
        a.hidden=!terms.every(word=>key.includes(word));
        if(!a.hidden)n++;
      }
      for(const g of groups)g.hidden=!g.querySelector(':scope > a:not([hidden])');
      for(const grid of all('.directory'))grid.hidden=!$('a:not([hidden])',grid);
      $('#found').textContent=!input.value?'':n?n+' matching links':'No matches. Try a shorter search.';
    }
    input.value=new URLSearchParams(location.search).get('q')||history.state?.wikiQuery||'';
    input.addEventListener('input',()=>{
      const link=new URL(location.href);
      if(input.value)link.searchParams.set('q',input.value);else link.searchParams.delete('q');
      history.replaceState({...history.state,wikiQuery:input.value},'',link);
      docURL=link.pathname+link.search;
      filter();
    });filter();
  }
  const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x));
  let ticking=false;
  function progress(){
    ticking=false;
    const essay=$('.essay');
    if(essay){
      const box=essay.getBoundingClientRect();
      essay.style.setProperty('--progress',clamp((innerHeight*.42-box.top)/box.height,0,1));
      const sections=all('.essay article section');
      const active=sections.filter(s=>s.getBoundingClientRect().top<innerHeight*.42).length;
      all('aside a',essay).forEach((a,i)=>a.classList.toggle('active',i===Math.max(0,active-1)));
    }
    const hero=$('.hero');
    if(!hero)return;
    const still=frozen||reduced.matches;
    hero.style.setProperty('--travel',still?0:clamp(scrollY/hero.offsetHeight,0,1));
    const historyBlock=$('.history');
    if(historyBlock){
      const bounds=historyBlock.getBoundingClientRect();
      historyBlock.style.setProperty('--elapsed',clamp((innerHeight*.54-bounds.top)/bounds.height,0,1));
      const current=Math.max(0,all('.moment').filter(m=>m.getBoundingClientRect().top<innerHeight*.54).length-1);
      all('.route-rail a').forEach((a,i)=>{if(i===current)a.setAttribute('aria-current','step');else a.removeAttribute('aria-current')});
    }
    all('.moment').forEach((m,i)=>{
      const r=m.getBoundingClientRect();
      const z=still?0:clamp((r.top+r.height/2-innerHeight/2)/innerHeight,-1,1);
      m.style.setProperty('--turn',z*(i%2?-53:53));
      m.style.setProperty('--rise',z*Math.min(95,innerHeight*.09));
      m.style.setProperty('--depth',-275*z*z);
    });
  }
  function schedule(){if(!ticking){ticking=true;requestAnimationFrame(progress);}}
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',schedule);
  // A tilted, perspective-projected 3D spectrum surrounding the label mark.
  function sky(){
    cancelAnimationFrame(dustFrame);schedule();
    const canvas=$('#dust'), hero=$('.hero'),signal=$('.signal'),toggle=$('#motion');
    if(!canvas)return;
    toggle.hidden=reduced.matches;
    toggle.textContent=frozen?'Resume motion':'Pause motion';
    toggle.onclick=()=>{frozen=!frozen;sky();};
    hero.onpointermove=null;
    hero.style.setProperty('--tilt',0);
    const ctx=canvas.getContext('2d');
    if(!ctx||reduced.matches||frozen){canvas.width=1;return;}
    let target=0, tilt=0;
    hero.onpointermove=e=>{if(e.pointerType==='mouse')target=e.clientX/innerWidth-.5;};
    hero.onpointerleave=()=>{target=0;};
    const dots=Array.from({length:310},()=>({x:Math.random()*2-1,y:Math.random()-.5,z:Math.random()*2+.1}));
    const bins=new Uint8Array(256);
    let last=0;
    function frame(now){
      dustFrame=requestAnimationFrame(frame);
      if(document.documentElement.classList.contains('intro-active') || now-lastPaint<32 || scrollY>hero.offsetHeight || !visual.hidden)return;
      const dt=Math.min((now-last)/1000,.09);last=lastPaint=now;
      const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(1.5,devicePixelRatio||1);
      if(Math.round(w*d)!==canvas.width||Math.round(h*d)!==canvas.height){
        canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);
      }
      ctx.clearRect(0,0,w,h);
      tilt+=(target-tilt)*.1;
      hero.style.setProperty('--tilt',tilt);
      const travel=clamp(scrollY/h,0,1),r=signal.clientWidth*.52,cx=signal.offsetLeft;
      const cy=signal.offsetTop+(matchMedia("(max-width:760px)").matches?signal.offsetHeight/2:0);
      const pulse=analyser&&playing();
      if(pulse)analyser.getByteFrequencyData(bins);
      const time=now/1000, energy=pulse?bins[4]/255:0;
      for(const pt of dots){
        pt.z-=dt*(.04+energy*.2);
        if(pt.z<.1)pt.z=2.1;
        const z=.1+((pt.z-.1-travel*1.4+2)%2);
        const x=w*(.67+(pt.x+tilt*.024)/z),y=cy+h*pt.y/z;
        if(x<0||x>w||y<0||y>h)continue;
        ctx.globalAlpha=.67*Math.min(1,2.1-z)*(.7+.3*Math.sin(pt.x*19+time))*(1-y/h);
        ctx.fillStyle=pt.x<0?'#77caff':'#ebb6ff';ctx.fillRect(x,y,1.6/z,1.6/z);
      }
      ctx.save();ctx.translate(cx,cy);ctx.rotate(-.16+tilt*.24+travel*.42);
      ctx.globalCompositeOperation='lighter';
      const scale=1+travel*.8;
      for(let k=0;k<2;k++){
        const radius=r*(k?1.04:1)*scale;
        for(let j=0;j<264;j++){
          const a=j*Math.PI/132+time*(k?-.055:.11);
          const z=Math.sin(a);
          const depth=1/(1-z*.095);
          const x=radius*Math.cos(a)*depth;
          const y=radius*(z*.94+Math.sin(3*a+time)*.013)*depth;
          const amp=pulse?bins[Math.floor(84*(.5+.5*Math.sin(3*a)))]/255:.1;
          const bar=k?.004:.012+amp*.085+.018*Math.pow(Math.sin(a*6+time),4);
          ctx.globalAlpha=clamp((k?.24:.64)+.17*Math.cos(4*a-time),.03,1);
          ctx.strokeStyle=x<0?'#45cfff':'#b970ff';ctx.lineWidth=k?1:1.55;
          ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x*(1+bar),y*(1+bar));ctx.stroke();
        }
      }
      ctx.restore();ctx.globalAlpha=1;
    }
    dustFrame=requestAnimationFrame(frame);
  }
  reduced.addEventListener('change',sky);
  library=window.createSBWLibrary({tracks,current:()=>current,start,playing,notify,glyph,scene:openVisual,
    choose:t=>{if(!started){current=t;syncTrack();}}
  });
  function revealWords(){
    const target=document.getElementById(location.hash.slice(1));
    if(target?.matches("details.lyric-sheet"))target.open=true;
  }
  window.addEventListener("hashchange",revealWords);
  function init(){
    setupFilms();
    revealWords();
    initSearch();setupWiki();recordShelf();
    const pick=library.init();
    if(!started) current=pick||trackById($('#main').dataset.first)||tracks[0];
    else if(pick && !playing() && pick!==current && new URLSearchParams(location.search).has('track')){
      audio.removeAttribute('src');
      audio.load();
      started=false;
      current=pick;
      library.select(pick,false);
    }
    positionDeck();syncTrack();sky();
  }
  // Every route has its own HTML document. Keep only the player mounted on local navigation.
  const scrollPositions = new Map();
  let activeKey = history.state?.key || 'first';
  history.replaceState({key:activeKey},'');
  history.scrollRestoration='manual';
  let docURL=location.pathname+location.search;
  async function visit(url, pop=false, key=null){
    activeNav?.abort();
    const controller=activeNav=new AbortController();
    scrollPositions.set(activeKey,scrollY);
    try{
      const response=await fetch(url.href,{signal:controller.signal,headers:{Accept:'text/html'}});
      if(!response.ok || !response.headers.get('content-type')?.includes('text/html'))throw new Error('Full navigation required');
      const next=new DOMParser().parseFromString(await response.text(),'text/html');
      const main=$('#main',next), top=$('header',next);
      if(!main || !top || !$('script[src*="queue.js"]',next))throw new Error('Page is outside this catalog');
      if(controller.signal.aborted)return;
      exitVisual();
      activeKey=key||Math.random().toString(36).slice(2);
      if(!pop) history.pushState({key:activeKey},'',url);
      else if(!key) history.replaceState({key:activeKey},'');
      document.title=next.title;
      const metadata='meta[name="description"],meta[property^="og:"],meta[name="robots"],meta[name="google-site-verification"],link[rel="canonical"],script[type="application/ld+json"]';
      all(metadata,document.head).forEach(el=>el.remove());
      all(metadata,next.head).forEach(el=>document.head.append(el));
      $('header',surface).replaceWith(top);
      $('#main').replaceWith(main);
      body.classList.toggle('home',!!$('#player-space'));body.classList.toggle('inside',!$('#player-space'));
      init();docURL=location.pathname+location.search;
      main.focus({preventScroll:true});
      revealWords();const element=url.hash && document.getElementById(url.hash.slice(1));
      if(pop && scrollPositions.has(activeKey))window.scrollTo(0,scrollPositions.get(activeKey));
      else if(element)element.scrollIntoView();
      else window.scrollTo(0,0);
      positionDeck();
    }catch(err){
      if(err.name!=='AbortError') location.assign(url.href);
    }
  }
  addEventListener('popstate',e=>{
    if(location.pathname+location.search===docURL){
      const target=location.hash && document.getElementById(location.hash.slice(1));
      if(target)target.scrollIntoView();else window.scrollTo(0,0);
      return;
    }
    visit(new URL(location.href),true,e.state?.key);
  });
  init();docURL=location.pathname+location.search;
})();
