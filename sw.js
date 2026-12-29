// Build prepends the release-specific shell name and the public resource list.
// Only explicit saves in the player write into the separate, persistent audio cache.
const AUDIO = 'sbw-audio-v1';
const paths = new Set(FILES);
self.addEventListener('install',event=>event.waitUntil((async()=>{
  const shell=await caches.open(SHELL);
  await shell.addAll(FILES.map(path=>new Request(path,{cache:'reload'})));
  await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  await Promise.all((await caches.keys()).filter(k=>k.startsWith('sbw-shell-') && k!==SHELL).map(k=>caches.delete(k)));
  await self.clients.claim();
})()));

function byteRange(range,size){
  const parts=/^bytes=(\d*)-(\d*)$/i.exec(range.trim());
  if(!parts || (!parts[1]&&!parts[2]))return null;
  const start=parts[1]?Number(parts[1]):Math.max(0,size-Number(parts[2]));
  const end=parts[1] && parts[2]?Math.min(Number(parts[2]),size-1):size-1;
  return start<=end && start<size?[start,end]:null;
}

async function recording(req,url){
  const saved=await (await caches.open(AUDIO)).match(url.pathname);
  if(!saved)return fetch(req);
  const range=req.headers.get('Range');
  if(!range)return saved;
  const data=await saved.blob();
  const bytes=byteRange(range,data.size);
  if(!bytes)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+data.size}});
  const [from,to]=bytes;
  return new Response(data.slice(from,to+1,data.type),{status:206,headers:{
    'Content-Type':data.type,'Content-Length':String(to-from+1),'Accept-Ranges':'bytes',
    'Content-Range':'bytes '+from+'-'+to+'/'+data.size
  }});
}
self.addEventListener('fetch',event=>{
  const req=event.request,url=new URL(req.url);
  if(url.origin!==self.location.origin || req.method!=='GET')return;
  if(url.pathname.startsWith('/audio/')){
    event.respondWith(recording(req,url));
    return;
  }
  const path=url.pathname;
  if(!paths.has(path))return;
  event.respondWith((async()=>{
    const cached=await (await caches.open(SHELL)).match(path);
    return cached || fetch(req);
  })());
});
