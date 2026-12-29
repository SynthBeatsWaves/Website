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
      if ($('span', button)) $('span', button).textContent = on ? 'Pause' : (audio.currentTime > 0 && !audio.ended ? 'Resume' : 'Listen now');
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
    if ('mediaSession' in navigator) navigator.mediaSession.playbackState = on ? 'playing' : 'paused';
  }
  function syncTrack() {
    $('#now-title').textContent = current.title;
    $('#current').href = current.page;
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
    if (!visual.hidden || context) connectAnalysis();
    if (current !== track || !audio.getAttribute('src') || audio.error) loadTrack(track);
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
  function skip(delta) { start(tracks[(tracks.indexOf(current)+delta+tracks.length)%tracks.length]); }
  audio.volume = .8;
  audio.addEventListener('timeupdate',displayProgress);
  audio.addEventListener('loadedmetadata',displayProgress);
  audio.addEventListener('play',refreshButtons);
  audio.addEventListener('pause',refreshButtons);
  audio.addEventListener('ended',()=>skip(1));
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
  for (const track of tracks) {
    const row = document.createElement('button');
    row.className='song'; row.dataset.song=track.id;
    const cover = new Image(52,52); cover.alt='';cover.loading='lazy';cover.src=track.cover;
    const title = document.createElement('span'), length=document.createElement('small');
    title.textContent=track.title;length.textContent=time(Math.round(track.length));
    row.append(cover,title,length);$('.songs',modal).append(row);
  }
  modal.addEventListener('click',e=>{
    if (e.target!==modal) return;
    const r=modal.getBoundingClientRect();
    if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) modal.close();
  });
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
    queue:()=>{modal.showModal();$('.song.on',modal)?.scrollIntoView({block:'center'});},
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
    if(btn && btn.id==='hamburger'){setNav(!$('#menu').classList.contains('open'));return;}
    if($('#menu').classList.contains('open')) setNav(false);
    if(btn?.dataset.cmd){handlers[btn.dataset.cmd]();return;}
    if(btn?.dataset.play){toggle(trackById(btn.dataset.play));return;}
    if(btn?.dataset.song){modal.close();start(trackById(btn.dataset.song));return;}
    if(btn?.dataset.credit){copyCredit(btn);return;}
    const a=e.target.closest('a[href]');
    if(!a || a.target || a.hasAttribute('download') || e.button || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || a.origin!==location.origin) return;
    if(!a.pathname.endsWith('/')) return;
    if(!visual.hidden) exitVisual();
    if(a.pathname===location.pathname && a.search===location.search && a.hash) {
      const hit=document.getElementById(a.hash.slice(1));
      if(hit){e.preventDefault();history.replaceState(history.state,'',a);hit.scrollIntoView();if(hit.id==='main') hit.focus({preventScroll:true});}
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
    const sorts = {
      new:(a,b)=>b.date.localeCompare(a.date),old:(a,b)=>a.date.localeCompare(b.date),
      name:(a,b)=>a.name.localeCompare(b.name),popular:(a,b)=>b.views-a.views,quality:(a,b)=>b.bitrate-a.bitrate
    };
    function update(){
      const genre=$('#genre').value, format=$('#format').value;
      const q=$('#term').value.trim().toLowerCase();
      const sort=sorts[$('#order').value];
      let count=0;
      releases.sort((a,b)=>sort(a.dataset,b.dataset));
      for(const item of releases){
        const d=item.dataset;
        const hasFormat=format==='high'?Number(d.bitrate)>=192:d.formats.includes(format);
        const matched=d.name.toLowerCase().includes(q)||d.genre.toLowerCase().includes(q)||
          tracks.some(t=>t.title.toLowerCase().includes(q) && t.page===$('a',item).getAttribute('href'));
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
  // Star particles projected through a perspective camera. The image stays still.
  function sky(){
    cancelAnimationFrame(dustFrame);
    const skyCanvas=$('#dust');if(!skyCanvas || reduced.matches)return;
    const ctx=skyCanvas.getContext('2d');
    const dots=Array.from({length:195},()=>({x:Math.random()*2-1,y:Math.random()-.5,z:Math.random()*2+.1}));
    let last=0;
    function frame(now){
      dustFrame=requestAnimationFrame(frame);
      if(now-lastPaint<42 || scrollY>skyCanvas.clientHeight || !visual.hidden)return;
      const dt=Math.min((now-last)/1000,.09);last=lastPaint=now;
      const w=skyCanvas.clientWidth,h=skyCanvas.clientHeight;
      if(w!==skyCanvas.width || h!==skyCanvas.height){skyCanvas.width=w;skyCanvas.height=h;}
      ctx.clearRect(0,0,w,h);
      for(const pt of dots){
        pt.z-=dt*(playing() ? .092 : .033);
        if(pt.z<.1)pt.z=2.1;
        const x=w*(.73+pt.x/pt.z),y=h*(.57+pt.y/pt.z);
        if(x<0||x>w||y<0||y>h)continue;
        ctx.globalAlpha=.44*Math.min(1,2.1-pt.z)*(.7+.3*Math.sin(pt.x*19+now*.001))*(1-y/h);
        ctx.fillStyle=pt.x<0?'#77caff':'#ebb6ff';ctx.fillRect(x,y,1.7/pt.z,1.7/pt.z);
      }
    }
    dustFrame=requestAnimationFrame(frame);
  }
  reduced.addEventListener('change',sky);
  function init(){
    initSearch();
    if(!started) current=trackById($('#main').dataset.first)||tracks[0];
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
      const element=url.hash && document.getElementById(url.hash.slice(1));
      if(element) element.scrollIntoView();else window.scrollTo(0,pop ? scrollPositions.get(activeKey)||0 : 0);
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
