(() => {
  'use strict';
  let installEvent;
  window.addEventListener('beforeinstallprompt',event=>{
    event.preventDefault();
    installEvent=event;
    const btn=document.getElementById('native-install');
    if(btn)btn.hidden=false;
  });
  window.createSBWLibrary=({tracks,current,start,playing,notify,glyph,scene,choose})=>{
    const $=sel=>document.querySelector(sel);
    const find=id=>tracks.find(t=>t.id===id);
    const read=key=>{
      try{
        const value=JSON.parse(localStorage.getItem('sbw:'+key));
        if(Array.isArray(value))return value.filter(find);
      }catch(_){}
      return [];
    };
    function write(key,value){
      try{localStorage.setItem('sbw:'+key,JSON.stringify(value));return true;}
      catch(_){return false;}
    }
    const favorites=new Set(read('favorites'));
    let recent=read('recent');
    const saved=new Set(),pending=new Set();
    const cacheName='sbw-audio-v1';
    const worker=navigator.serviceWorker;
    let ready=false,checking=false,failed=false,selected,shuffle=false,repeat=false;
    let view='all',shown=tracks,queue=tracks,base=tracks,firstOpen=true;
    let nodes=new Map();
    const installed=()=>matchMedia('(display-mode: standalone)').matches || navigator.standalone;
    const mb=n=>(n/1000000).toFixed(1)+' MB';
    const active=()=>!!$('#track-list');
    const available=()=>navigator.onLine?queue:queue.filter(t=>saved.has(t.id));
    const savedTracks=()=>tracks.filter(t=>saved.has(t.id));
    const modeLabel=()=>navigator.onLine?'Online':'Offline';
    function status(){
      if(!active())return;
      const count=saved.size;
      const size=mb(savedTracks().reduce((sum,t)=>sum+t.size,0));
      $('#cache-state').textContent=failed?'Offline storage unavailable. Reopen online.':
        !ready?'Preparing offline library…':modeLabel()+' · '+count+' saved'+(count?' · '+size:'');
      if(installed())$('.head-tools [data-install]').textContent='App help';
      $('#native-install').hidden=!installEvent;
    }
    async function scan(){
      if(!window.caches)return;
      const cache=await caches.open(cacheName);
      const keys=new Set((await cache.keys()).map(r=>new URL(r.url).pathname));
      saved.clear();
      tracks.filter(t=>keys.has(t.file)).forEach(t=>saved.add(t.id));
    }
    async function setup(){
      if(checking)return checking;
      checking=prepare();
      return checking;
    }
    async function prepare(){
      failed=false;
      try{
        await Promise.resolve();
        if(!worker||!window.caches)throw Error('Unavailable');
        await scan();
        if(active() && !navigator.onLine && saved.size){
          setView('offline');
          if(!saved.has(current().id) && !playing())choose(savedTracks()[0]);
        }
        render();
        if(worker.controller)ready=true;
        if(ready && !navigator.onLine)return;
        const reg=await worker.register('/sw.js',{scope:'/',updateViaCache:'none'});
        if(!reg.active){
          const sw=reg.installing||reg.waiting;
          if(sw)await new Promise((resolve,reject)=>{
            function changed(){
              if(sw.state==='activated')resolve();
              if(sw.state==='redundant')reject(Error('Installation failed'));
            }
            sw.addEventListener('statechange',changed);
            changed();
          });
        }
        await worker.ready;
        if(!worker.controller)await new Promise(resolve=>worker.addEventListener('controllerchange',resolve,{once:true}));
        ready=true;
        await scan();
      }catch(_){
        ready=!!worker?.controller;
        failed=!ready;
      }finally{checking=false;render();}
    }
    function label(button,text){
      button.title=text;
      button.setAttribute('aria-label',text);
    }
    function sync(){
      if(!active())return;
      const t=current();
      const cover=$('#big-cover');
      if(cover.getAttribute('src')!==t.cover)cover.src=t.cover;
      const title=$('#spot-title');
      title.href=t.page+'#v-'+t.id;
      title.textContent=t.title;
      $('#spot-words').hidden=!t.lyrics;
      $('#source-label').textContent=playing()?(saved.has(t.id)?'Playing offline copy':'Now playing'):(saved.has(t.id)?'Saved offline':'Ready to play');
      $('.showpiece').classList.toggle('spinning',playing());
      for(const [id,row] of nodes){
        row.classList.toggle('selected',t.id===id);
        row.classList.toggle('cached',saved.has(id));
      }
    }
    function rowSync(t){
      const row=nodes.get(t.id);
      if(!row)return;
      const heart=row.querySelector('[data-fav]'),save=row.querySelector('[data-save]');
      const liked=favorites.has(t.id),stored=saved.has(t.id),busy=pending.has(t.id);
      heart.setAttribute('aria-pressed',String(liked));
      label(heart,(liked?'Unfavorite ':'Favorite ')+t.title);
      save.disabled=busy;
      save.classList.toggle('busy',busy);
      save.classList.toggle('stored',stored);
      glyph(save,busy?'disc':stored?'check':'download',busy?'Saving '+t.title:stored?'Manage saved '+t.title:'Save '+t.title+' offline');
      save.title=save.getAttribute('aria-label');
    }
    function render(){
      if(!active())return;
      const normalize=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f'’]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
      const term=normalize($('#find-song').value);
      const list=view==='lyrics'?tracks.filter(t=>t.lyrics):view==='favorites'?[...favorites].reverse().map(find):view==='recent'?recent.map(find):view==='offline'?savedTracks():tracks;
      shown=list.filter(t=>normalize(t.title+' '+t.genre+' XALPHYN '+(t.lyrics?.text||'')).includes(term));
      const set=new Set(shown.map(t=>t.id));
      for(const t of tracks){
        const row=nodes.get(t.id);
        if(!row)continue;
        row.hidden=!set.has(t.id);
        row.style.order=shown.indexOf(t);
        rowSync(t);
      }
      const empty=$('#no-songs');
      empty.hidden=!!shown.length;
      empty.textContent=term?'No matches. Try a different title, genre or lyric.':view==='favorites'?'Tap the heart beside a recording to keep it here.':view==='offline'?'Tap a download arrow in All tracks to save music on this device.':'Play a recording to start your listening history.';
      $('#total-tracks').textContent=shown.length+(shown.length===1?' recording':' recordings')+' · '+Math.round(shown.reduce((n,t)=>n+t.length,0)/60)+' min';
      $('#play-list').disabled=!shown.length;
      document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===view)));
      for(const [key,state] of [['shuffle',shuffle],['repeat',repeat]])$('[data-mode="'+key+'"]').setAttribute('aria-pressed',String(state));
      status();sync();
    }
    function setView(v){
      view=v;
      $('#find-song').value='';
      render();
    }
    function lineUp(items,first){
      base=items.slice();
      queue=base.slice();
      if(!shuffle)return;
      if(first)queue=queue.filter(t=>t!==first);
      for(let i=queue.length-1;i>0;i--){
        const j=Math.floor(Math.random()*(i+1));
        [queue[j],queue[i]]=[queue[i],queue[j]];
      }
      if(first)queue.unshift(first);
    }
    function options(t){
      selected=t;
      $('#sheet-words').hidden=!t.lyrics;
      $('#sheet-title').textContent=t.title;
      $('#sheet-meta').textContent='XALPHYN · '+t.file.split('.').pop().toUpperCase()+' · '+mb(t.size);
      $('#track-page').href=t.page+'#v-'+t.id;
      const file=$('#file-link');
      file.href=t.file;
      file.download='XALPHYN - '+t.title+'.'+t.file.split('.').pop();
      const save=$('#sheet-save');
      save.querySelector('span').textContent=saved.has(t.id)?'Remove offline copy':'Save offline';
      save.disabled=pending.has(t.id);
      $('#record-info').showModal();
    }
    async function saveTrack(t,remove=false){
      if(pending.has(t.id))return;
      if(!remove && saved.has(t.id)){options(t);return;}
      if(!remove && !navigator.onLine){notify('Connect to the internet to save this track.');return;}
      pending.add(t.id);rowSync(t);
      if(!ready){
        notify('Preparing offline music…');
        await setup();
        if(!ready){
          pending.delete(t.id);render();
          notify('Offline storage unavailable. Use Download file to keep a copy.');
          return;
        }
      }
      const stop=new AbortController();
      const timeout=setTimeout(()=>stop.abort(),90000);
      try{
        const cache=await caches.open(cacheName);
        if(remove){
          await cache.delete(t.file);
          saved.delete(t.id);
          notify('Offline copy removed. The original is still available online.');
        }else{
          const response=await fetch(t.file,{cache:'no-store',signal:stop.signal});
          if(response.status!==200)throw Error('Incomplete');
          const bytes=await response.arrayBuffer();
          if(bytes.byteLength!==t.size)throw Error('Wrong file size');
          const sound=new Response(bytes,{headers:{
            'Content-Type':t.file.endsWith('.mp3')?'audio/mpeg':'audio/mp4',
            'Content-Length':String(bytes.byteLength),'Accept-Ranges':'bytes'
          }});
          await cache.put(t.file,sound);
          saved.add(t.id);
          notify(t.title+' saved for offline listening.');
        }
      }catch(e){
        notify(e.name==='QuotaExceededError'?'Storage full. Remove an offline copy and try again.':'Couldn’t update offline music. Check storage and your connection.');
      }finally{
        clearTimeout(timeout);
        pending.delete(t.id);
        render();
      }
    }
    async function install(){
      if(installEvent){
        const e=installEvent;
        installEvent=null;
        if($('#install-guide').open)$('#install-guide').close();
        try{await e.prompt();await e.userChoice;status();return;}catch(_){}
      }
      if(!$('#install-guide').open)$('#install-guide').showModal();
    }
    async function share(){
      const t=selected,url=new URL('/app/?track='+t.id,location.origin).href;
      try{
        if(navigator.share)await navigator.share({title:t.title+' — XALPHYN',url});
        else{
          await navigator.clipboard.writeText(url);
          $('#record-info').close();
          notify('Track link copied.');
        }
      }catch(e){if(e.name!=='AbortError')window.prompt('Copy this track link',url);}
    }
    document.addEventListener('click',e=>{
      if(!active())return;
      const b=e.target.closest('button');
      if(!b)return;
      const {view:v,mode,fav,save,info}=b.dataset;
      if(v)setView(v);
      if(fav){
        if(favorites.has(fav))favorites.delete(fav);else favorites.add(fav);
        if(!write('favorites',[...favorites]))notify('Favorites will only last for this session.');
        render();
      }
      if(info)options(find(info));
      if(b.id==='sheet-words'||b.id==='spot-words'){
        const t=b.id==='sheet-words'?selected:current();
        if(!t?.lyrics)return;
        $('#record-info').close();
        const dialog=$('#read-words'),body=$('#words-body');
        $('#words-title').textContent=t.title;
        $('#words-meta').textContent=t.lyrics.label;
        const play=$('#words-play'),on=playing()&&current()===t;
        play.dataset.play=t.id;
        glyph(play,on?'pause':'play',(on?'Pause ':'Play ')+t.title);
        play.querySelector('span').textContent=on?'Pause':'Play';
        body.lang=t.lyrics.lang;
        body.replaceChildren();
        for(const block of t.lyrics.text.split('\n\n')){
          const lines=block.split('\n'),part=document.createElement('div');
          if(/^\[.+\]$/.test(lines[0])){
            const heading=document.createElement('strong');
            heading.textContent=lines.shift().slice(1,-1);
            part.append(heading);
          }
          part.append(lines.join('\n'));
          body.append(part);
        }
        dialog.showModal();dialog.scrollTop=0;
      }
      if(save)saveTrack(find(save));
      if(b.id==='sheet-save'){
        $('#record-info').close();
        saveTrack(selected,saved.has(selected.id));
      }
      if(b.id==='share-track')share();
      if(b.id==='native-install'||(b.hasAttribute('data-install')&&b.closest('header')))install();
      else if(b.hasAttribute('data-install'))$('#install-guide').showModal();
      if(b.hasAttribute('data-open-scene'))scene();
      if(mode==='shuffle'){
        shuffle=!shuffle;
        lineUp(base,current());
        render();notify(shuffle?'Shuffle on':'Shuffle off');
      }
      if(mode==='repeat'){
        repeat=!repeat;
        render();notify(repeat?'Repeating this track':'Repeat off');
      }
      if(b.id==='play-list'){
        const list=shown.filter(t=>navigator.onLine||saved.has(t.id));
        if(!list.length){notify('Save music before listening offline.');return;}
        lineUp(list);start(queue[0]);
      }
    });
    function network(){
      if(!navigator.onLine && active() && saved.size)setView('offline');
      if(navigator.onLine && !ready && active())setup();
      render();
    }
    window.addEventListener('online',network);
    window.addEventListener('offline',network);
    window.addEventListener('appinstalled',()=>{installEvent=null;status();});
    document.addEventListener('visibilitychange',()=>{
      if(active() && !document.hidden)scan().then(render).catch(()=>{});
    });
    return {
      init(){
        nodes.clear();
        document.body.classList.toggle('player-page',active());
        if(!active()){
          if(worker?.controller && !ready)setup();
          return null;
        }
        document.querySelectorAll('#track-list li').forEach(n=>nodes.set(n.dataset.id,n));
        const params=new URLSearchParams(location.search);
        if(firstOpen || params.has('view') || params.has('track'))view=['favorites','offline','recent','lyrics'].includes(params.get('view'))?params.get('view'):'all';
        firstOpen=false;
        $('#find-song').addEventListener('input',render);
        const linked=find(params.get('track'));
        if(linked && current()!==linked && playing())$('#find-song').value=linked.title;
        render();setup();
        return linked||find(recent[0]);
      },
      refresh:sync,
      played(t){
        recent=[t.id,...recent.filter(id=>id!==t.id)].slice(0,27);
        write('recent',recent);
        if(view==='recent')render();
        sync();
      },
      select(t,inList){lineUp(inList?shown:tracks,t);},
      queue(){
        const order=available();
        const list=order.length?order:!navigator.onLine?savedTracks():queue;
        return list.length?list:tracks;
      },
      move(delta,auto){
        if(auto && repeat){start(current());return;}
        let list=available();
        if(!list.length && !navigator.onLine)list=savedTracks();
        if(!list.length){notify('No offline tracks saved.');return;}
        const index=list.indexOf(current());
        start(list[index<0?0:(index+delta+list.length)%list.length]);
      },
      playable(t){
        if(!navigator.onLine && ready && !saved.has(t.id)){
          notify('This track isn’t saved. Choose a track under Offline.');
          return false;
        }
        return true;
      }
    };
  };
})();
