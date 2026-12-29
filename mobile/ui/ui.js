'use strict';
const $=id=>document.getElementById(id), url='https://synthbeatswaves.netlify.app';
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const fmt=n=>Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0');
let index=0, selected=0, playing=false, started=false, tab='Music', shuffle=false, repeat=false, seek=false, time=0, stamp=0;
let mode='local', queue=tracks.map((_,i)=>i), positions=0, timer, fx, data, width;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let paused=reduced.matches, hearts=new Set();
try{hearts=new Set(JSON.parse(localStorage.favs||'[]'));}catch(_){}
function command(op,i=index,arg=''){
 if(window.SBW)window.SBW.command(op,i,String(arg));
 else if(window.webkit?.messageHandlers?.sbw)webkit.messageHandlers.sbw.postMessage({op,i,arg:String(arg)});
 else report('Open the installed player to use native controls.');
}
function report(msg){
 clearTimeout(timer);
 if(msg.includes('fail')||msg.includes('retry')){started=false;playing=false;sync()}
 $('toast').hidden=false;$('toast').textContent=msg;
 timer=setTimeout(()=>$('toast').hidden=true,4200);
}
function tick(ms,active){
 time=ms;stamp=performance.now();
 if(active!==playing){playing=active;sync()}
 if(!seek)$('seek').value=ms;
 $('time').textContent=fmt(ms/1000)+' / '+fmt(tracks[index].length);
}
function spectrum(id,w,b64){if(tracks[index].id===id){data=atob(b64);width=w}}
const meter={getByteFrequencyData(b){
 if(!data)return b.fill(0);
 const frame=Math.floor((time+Math.min(285,performance.now()-stamp))*.016);
 for(let i=0;i<b.length;i++)b[i]=data.charCodeAt(frame*width+Math.floor(Math.log1p(i)/Math.log(257)*width))||0;
}};
function visual(){
 $('visual').hidden=false;
 if(!fx)fx=sbwDrive(document.querySelector('canvas'),()=>meter,()=>playing);
 $('motion').textContent=paused?'Animate':'Pause motion';
 fx.start(paused);
}
function sync(){
 const t=tracks[index];
 $('front').src=t.cover;
 for(const key of ['title','now','label'])$(key).textContent=t.title;
 $('play').textContent=playing?'Pause':'Play';
 $('source').textContent=mode==='stream'?'STREAMING':'ON DEVICE';
 $('seek').max=Math.round(t.length*1000);
 for(const el of document.querySelectorAll('.row[data-index]'))el.classList.toggle('active',Number(el.dataset.index)===index);
 for(const el of document.querySelectorAll('[data-tab]'))el.setAttribute('aria-pressed',el.dataset.tab===tab);
 $('repeat').setAttribute('aria-pressed',repeat);$('shuffle').setAttribute('aria-pressed',shuffle);
}
function begin(i,kind='local'){
 index=i;mode=kind;started=true;playing=false;data=null;tick(0,false);sync();
 const script=document.createElement('script');script.src=tracks[index].id+'.js';script.onload=()=>script.remove();document.head.append(script);
 command(kind);
}
function step(delta){
 const n=queue.indexOf(index);
 if(shuffle&&queue.length>1)delta=1+Math.floor(Math.random()*(queue.length-1));
 begin(queue[(n+delta+queue.length)%queue.length],mode);
}
function ended(){if(repeat)begin(index,mode);else step(1)}
function docsForTab(){return tab==='People'?docs.people:[docs.about,...docs.articles]}
function render(){
 const query=$('search').value.trim().toLowerCase();
 let rows=[];
 if(tab==='Music'||tab==='Favorites'){
  tracks.forEach((t,i)=>{
   const liked=hearts.has(t.id);
   if((tab==='Favorites'&&!liked)||!(t.title+' '+t.genre+' XALPHYN').toLowerCase().includes(query))return;
   rows.push('<div class="row" data-index="'+i+'"><img alt="" src="'+t.cover+'"><button data-song="'+i+'"><b>'+esc(t.title)+'</b><span>'+esc(t.genre)+' · '+fmt(t.length)+'</span></button><button class="heart" aria-label="Favorite '+esc(t.title)+'" aria-pressed="'+liked+'" data-heart="'+i+'">'+(liked?'♥':'♡')+'</button><button aria-label="Options for '+esc(t.title)+'" data-info="'+i+'">•••</button></div>');
  });
 }else docsForTab().forEach((o,i)=>{
  if(!JSON.stringify(o).toLowerCase().includes(query))return;
  rows.push('<div class="row">'+(o.photo?'<img alt="" src="'+o.photo.replace('/assets/','')+'">':'')+'<button data-read="'+i+'"><b>'+esc(o.name||o.title)+'</b><span>'+esc(o.role||o.dek)+'</span></button></div>');
 });
 $('count').textContent=rows.length?rows.length+' · '+(tab==='Music'?'AVAILABLE OFFLINE':tab.toUpperCase()):tab==='Favorites'&&!query?'Tap a heart to save a favorite.':'No matches';
 $('rows').innerHTML=rows.join('');sync();
}
function link(path,name){return '<button data-url="'+esc(path.startsWith('/')?url+path:path)+'">'+esc(name)+' ↗</button>'}
function read(i){
 const o=docsForTab()[i];positions=document.querySelector('main').scrollTop;
 $('reader').innerHTML='<button data-do="close">‹ Back to '+tab+'</button>'+(o.photo?'<img alt="" src="'+o.photo.replace('/assets/','')+'">':'')+'<h1>'+esc(o.name||o.title)+'</h1><p>'+esc(o.dek)+'</p>'+o.sections.map(s=>'<h2>'+esc(s.heading)+'</h2>'+s.paragraphs.map(p=>'<p>'+esc(p)+'</p>').join('')).join('')+tracks.map((t,n)=>o.sections.some(s=>s.paragraphs.some(p=>p.includes(t.title)))?'<button data-listen="'+n+'">▶ '+esc(t.title)+'</button>':'').join('')+o.links.map(l=>link(l.url,l.label)).join('');
 $('home').hidden=true;$('reader').hidden=false;document.querySelector('main').scrollTop=0;
}
function options(i){
 selected=i;const t=tracks[i];
 $('options').innerHTML='<img src="'+t.cover+'" alt=""><h2>'+esc(t.title)+'</h2><p>XALPHYN · '+t.archiveDate+' · '+(t.size/1000000).toFixed(1)+' MB</p><button data-do="local">Play offline</button><button data-do="stream">Stream from SBW</button><button data-do="export">Save a copy to Files</button>'+'<p>'+esc(t.note)+'</p>'+link(t.page+'#v-'+t.id,'Credits & recording')+['YouTube','Instagram','Threads'].map(k=>link(t[k.toLowerCase()],k)).join('');
 $('sheet').showModal();
}
function back(){
 if($('sheet').open)$('sheet').close();
 else if(!$('visual').hidden){fx.stop();$('visual').hidden=true}
 else if(!$('reader').hidden){$('reader').hidden=true;$('home').hidden=false;document.querySelector('main').scrollTop=positions}
 else if(tab!=='Music'||$('search').value){tab='Music';$('search').value='';render()}
 else return false;
 return true;
}
$('search').oninput=render;
$('seek').oninput=()=>{seek=true;$('time').textContent=fmt($('seek').value/1000)};
$('seek').onchange=()=>{seek=false;if(started)command('seek',index,$('seek').value);else $('seek').value=0};
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 const d=b.dataset;
 if(d.url){
  if(d.url.startsWith(url+'/articles/')||d.url.startsWith(url+'/community/')){
   const shelf=d.url.startsWith(url+'/articles/')?'Wiki':'People';
   const n=(shelf==='Wiki'?[docs.about,...docs.articles]:docs.people).findIndex(o=>d.url.endsWith('/'+o.slug+'/'));
   if(n>=0){tab=shelf;$('search').value='';render();read(n);return}
  }
  return command('link',index,d.url)
 }
 if(d.tab){tab=d.tab;$('search').value='';render()}
 if(d.heart){const id=tracks[+d.heart].id;if(hearts.has(id))hearts.delete(id);else hearts.add(id);try{localStorage.favs=JSON.stringify([...hearts])}catch(_){}render()}
 if(d.song){queue=Array.from(document.querySelectorAll('[data-song]'),x=>+x.dataset.song);begin(+d.song)}
 if(d.read)read(+d.read);
 if(d.listen){queue=tracks.map((_,i)=>i);begin(+d.listen)}
 if(d.info)options(+d.info);
 switch(d.do){
 case 'info':$('options').innerHTML='<img src="player-192.png" alt=""><h2>SynthBeatsWaves</h2><p>An independent music community and label by XALPHYN. All 27 recordings are included on this device. Open a track’s ••• menu to stream instead, save a file or see the original videos.</p>'+link('/','Website')+link('/usage/','Music usage')+link(docs.people[2].links.find(l=>l.url.includes('playlist?list=')).url,'Skadoucher’s bass-boost playlist')+link('/artwork/','Poster gallery')+link('https://t.me/synthbeatswaves','Telegram');$('sheet').showModal();break;
 case 'dismiss':case 'close':back();break;
 case 'details':options(index);break;
 case 'local':case 'stream':$('sheet').close();queue=tracks.map((_,i)=>i);begin(selected,d.do);break;
 case 'export':$('sheet').close();command('export',selected);break;
 case 'next':step(1);break;
 case 'prev':step(-1);break;
 case 'play':if(!started)begin(index);else command(playing?'pause':'resume');break;
 case 'shuffle':shuffle=!shuffle;sync();break;
 case 'repeat':repeat=!repeat;sync();break;
 case 'visual':visual();break;
 case 'motion':paused=!paused;visual();break;
 }
});
render();
