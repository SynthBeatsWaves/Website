import html,json,re,shutil,math,random
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'dist'
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
for name in ('assets','audio'):
 shutil.copytree(ROOT/name,OUT/name)
def read(name,default=None):
 p=ROOT/'data'/f'{name}.json'
 return json.loads(p.read_text()) if p.exists() else default
cat=read('catalog'); ed=read('editorial',{})
info=read('audio-info',{})
brand='SynthBeatsWaves'
socials={'YouTube':'https://youtube.com/@SynthBeatsWaves','Instagram':'https://instagram.com/SynthBeatsWaves','Threads':'https://threads.com/@SynthBeatsWaves','X · updates':'https://x.com/SynthBeatsWaves','Audiomack':'https://audiomack.com/SynthBeatsWaves','Spotify profile':'https://open.spotify.com/user/312uulkap3k73kxtijlc6lft7jq4','Discord':'https://discord.gg/22UH8gGYhE','GitHub':'https://github.com/SynthBeatsWaves'}
nav={'Home':'/','Music':'/music/','Community':'/community/','About':'/about/','Articles':'/articles/','Contact':'/contact/'}
def h(x):return html.escape(str(x),quote=True)
def link(s,u,cls='btn'):return f'<a class="{cls}" href="{h(u)}">{h(s)}</a>'
def links(ls):return '<div class="btns">'+''.join(link(l['label'],l['url'],'social') for l in ls)+'</div>'
def mark():return '<img class="logo" src="/assets/sbw-logo.png" width="36" height="36" alt="">'
def page(path,title,desc,body,schema=None):
 active='/'+path.strip('/').split('/')[0]+'/' if path!='/' else '/'
 menu=''.join(f'<a href="{u}"'+(' aria-current="page"' if u==active else '')+f'>{k}</a>' for k,u in nav.items())
 meta= f'<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace("<",chr(92)+"u003c")}</script>' if schema else ''
 full=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080911"><title>{h(title+" | "+brand if path!="/" else brand+" · Independent music community")}</title><meta name="description" content="{h(desc)}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}"><link rel="icon" href="/assets/sbw-logo.png" type="image/png"><link rel="stylesheet" href="/assets/site.css"><script defer src="/assets/site.js"></script>{meta}{('<meta name="google-site-verification" content="FXvEpDRPbKvmfXgxNOnh-hV_SBQ85dkaPlu-XgmfFho" />' if path == '/' else '')}</head><body><a class="skip" href="#main">Skip to content</a><header class="header"><div class="shell bar"><a class="brand" href="/">{mark()}{brand}</a><nav aria-label="Main">{menu}</nav></div></header><main id="main">{body}</main><footer class="footer"><div class="shell"><div><a class="brand" href="/">{mark()}{brand}</a><p>Independent music community &amp; label founded by XALPHYN. Est. July 10, 2025.</p><a class="small" href="/usage/">Music usage &amp; credit policy</a></div>{links([dict(label=k,url=v) for k,v in socials.items()])}</div></footer></body></html>'''
 dest=OUT/path.strip('/')/'index.html';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(full,encoding='utf-8')
def title(k,t,d):return f'<div class="page-top"><div class="shell"><div class="eyebrow">{h(k)}</div><h1>{h(t)}</h1><p>{h(d)}</p></div></div>'
def slug(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def block(s):return '<section class="block shell">'+s+'</section>'
def heading(k,t,action=''):return f'<div class="head"><div><div class="eyebrow">{h(k)}</div><h2>{h(t)}</h2></div>{action}</div>'
def cover(t,k):
 uid=t['slug']; idx=k+1; rng=random.Random(uid); art=t.get('art','')
 palette=[(241,190),(286,227),(346,277),(211,280),(313,218),(175,241),(185,260),(260,210),(344,276),(35,321),(161,315),(246,193),(354,20),(6,187),(319,227),(184,273),(265,198)]
 a,b=palette[k%len(palette)]; A=f'hsl({a} 98% 65%)'; B=f'hsl({b} 95% 62%)'
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 720"><defs><radialGradient id="bg" cx="65%" cy="35%"><stop stop-color="hsl({a} 48% 24%)"/><stop offset="1" stop-color="#080813"/></radialGradient><linearGradient id="s" x2="100%" y2="100%"><stop stop-color="{A}"/><stop offset="1" stop-color="{B}"/></linearGradient><filter id="gl"><feGaussianBlur stdDeviation="8"/></filter></defs><path fill="url(#bg)" d="M0 0h720v720H0z"/>']
 for j in range(52):
  x,y=rng.randrange(22,700),rng.randrange(20,620)
  s.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.5,1,1,1.8])}" fill="#dcd2ff" opacity="{rng.choice([.2,.3,.55])}"/>')
 s.append(f'<path d="M0 465H720" stroke="{B}" opacity=".23"/>')
 for j in range(-6,8):
  s.append(f'<path d="M{360+j*15} 465L{360+j*155} 720" stroke="{B}" opacity=".17"/>')
 for j in range(8):
  y=464+4.8*j*j;s.append(f'<path d="M0 {y}H720" stroke="{B}" opacity=".17"/>')
 form=''
 mod=k%6
 if mod==0:
  form=''.join(f'<ellipse cx="370" cy="325" rx="{79+j*20}" ry="{42+j*(10+(k%4))}" transform="rotate({-24+j*5} 370 325)" fill="none" stroke="url(#s)" stroke-width="{2+(j%3)}" opacity="{.95-j*.07}"/>' for j in range(9))
 elif mod==1:
  form=''.join(f'<path d="M{125+j*32} {414-j*21}l{75-j*3} {-142+j*10} {48+j*4} 110" fill="none" stroke="url(#s)" stroke-width="{2+j%3}" opacity="{.56+j*.05}"/>' for j in range(9))
 elif mod==2:
  form=''.join(f'<rect x="{209-j*10}" y="{199-j*9}" width="{250+j*20}" height="{250+j*18}" rx="{j*2}" fill="none" stroke="url(#s)" stroke-width="{1+j%4}" transform="rotate({17+j*7} 334 324)" opacity="{.85-j*.067}"/>' for j in range(9))
 elif mod==3:
  for j in range(11):
   pts=' '.join(f'{x},{int(292+j*11+math.sin(x/43+j*.47)*68*math.exp(-((x-360)/185)**2)+math.sin(x/(22+k))*9)}' for x in range(85,641,5))
   form+=f'<polyline points="{pts}" fill="none" stroke="url(#s)" stroke-width="{2+j%3}" opacity="{.50+j*.035}"/>'
 elif mod==4:
  form=''.join(f'<path d="M{265-j*10} {435+j*9}l{75+j*11} {-240-j*9} {75+j*11} {240+j*9} -{150+j*22} 0" fill="none" stroke="url(#s)" stroke-width="{2+j%2}" opacity="{.92-j*.078}"/>' for j in range(9))
 else:
  form=''.join(f'<path d="M{157+j*19} {338+j*8}q{155-j*13} {-235+j*11} {397-j*34} {-130+j*17}q{-50+j*5} {183-j*8} {-397+j*34} {130-j*17}" fill="none" stroke="url(#s)" stroke-width="{2+j%3}" opacity="{.95-j*.07}"/>' for j in range(10))
 # Individual silhouettes distinguish each cover within a shared editorial grid.
 motif=''
 if k in (0,6):
  x=70
  for j in range(28):
   b0=rng.randrange(13,29); tall=rng.randrange(18,108)
   motif+=f'<rect x="{x}" y="{461-tall}" width="{b0}" height="{tall}" fill="#080a19" stroke="{B}" stroke-opacity=".42"/>'
   for q0 in range(3,tall-4,11):motif+=f'<path d="M{x+4} {461-tall+q0}h{b0-9}" stroke="{B}" opacity=".31"/>'
   x+=b0+5
   if x>642:break
 elif k in (4,5,7):
  motif=f'<path d="M47 546L328 416h93l232 130" fill="#090b1e" stroke="{B}" stroke-width="2"/><path d="M221 548l150-132" stroke="#dfe4ff" stroke-width="3" stroke-dasharray="21 20" opacity=".6"/>'
  if k==7:motif+=f'<circle cx="525" cy="206" r="67" fill="{A}" opacity=".36"/><circle cx="545" cy="193" r="64" fill="#181831"/>'
 elif k in (8,9):
  motif=f'<circle cx="374" cy="312" r="105" fill="url(#s)" opacity=".36"/><path d="M72 430q150-45 290 0t283 0" stroke="{B}" fill="none" opacity=".8"/>'
  if k==8:
   for x,direction in ((148,1),(572,-1)):
    motif+=f'<path d="M{x} 455q{direction*4} -128 {direction*54} -238m0 0q{-direction*47} -19 {-direction*100} 33m{direction*100} -33q{direction*42} -24 {direction*106} 24m{-direction*106} -24q{direction*28} -60 {direction*53} -64" stroke="#0b0a1a" stroke-width="12" fill="none"/>'
 elif k in (11,16):
  for j in range(11):
   x,y=rng.randrange(175,545),rng.randrange(174,435); radius=rng.randrange(5,26)
   motif+=f'<path d="M{x-radius} {y}h{radius*2}m{-radius} {-radius}v{radius*2}" stroke="{A}" opacity=".44"/>'
 elif k in (12,13):
  for j in range(9):
   x,y=97+j*57,165+j*14
   motif+=f'<path d="M{x} 528V{y+86}l48 -62v-45" fill="none" stroke="{B}" stroke-width="2" opacity=".55"/><circle cx="{x+48}" cy="{y-21}" r="4" fill="{A}"/>'
 elif k==15:
  motif=f'<path d="M65 455q138-72 258 0t330-9M104 487q160-44 280 0t237-7" stroke="{B}" fill="none" opacity=".62"/><ellipse cx="359" cy="466" rx="94" ry="12" fill="{A}" opacity=".18"/>'
 elif k==14:
  motif=f'<circle cx="293" cy="318" r="64" stroke="{A}" fill="none" opacity=".7"/><circle cx="427" cy="318" r="64" stroke="{B}" fill="none" opacity=".7"/>'
 elif k==2:
  motif=''.join(f'<path d="M145 {y}h42m346 0h42" stroke="{B}" stroke-width="3"/>' for y in range(236,430,17))
 elif k==3:
  motif=f'<path d="M150 335h111l23-43 32 74 35-117 39 86h177" fill="none" stroke="{A}" stroke-width="4" opacity=".53"/>'
 elif k==1:
  motif=f'<path d="M142 469h72v-35h72v-35h72v-35h72v-35h72v-35h72" fill="none" stroke="{A}" stroke-width="4" opacity=".5"/>'
 elif k==10:
  motif=f'<path d="M129 418l136-50-32-62 104-43-14-71 98 110 138-69-45 149 89 47" stroke="{B}" fill="none" stroke-width="6" opacity=".53"/>'
 s.append(motif)
 s.extend([f'<g filter="url(#gl)" opacity=".8">{form}</g>',form,f'<path d="M42 112V42h70m496 0h70v70M42 608v70h70m496 0h70v-70" fill="none" stroke="{B}" opacity=".55"/>',f'<text x="53" y="78" fill="#dbd5ee" font-size="15" letter-spacing="5" font-family="monospace">SBW // {idx:02d}</text>',f'<text x="55" y="607" fill="#faf6ff" font-size="{min(51,540/max(8,len(t["title"])) * 1.7)}" font-weight="800" font-family="system-ui,sans-serif">{h(t["title"].upper())}</text>',f'<text x="56" y="644" fill="{A}" font-size="14" letter-spacing="5" font-family="monospace">XALPHYN  /  {h(t["genre"].upper())}</text></svg>'])
 (OUT/'assets'/'covers').mkdir(exist_ok=True);(OUT/'assets'/'covers'/f'{uid}.svg').write_text(''.join(s))
def yt(e):return urlsplit(e['youtube']).path.split('/')[-1]
def asset(e):
 return next((p.name for p in (OUT/'audio').glob(f'{yt(e)}.*') if p.suffix in ('.mp3','.m4a')),None)
def audio(e):return bool(asset(e))
def trackcard(t):
 ee=t['editions']; dates=[e.get('archiveDate') or e['date'] for e in ee if e.get('date')]; views=[e['views'] for e in ee if isinstance(e.get('views'),int)]
 q='audio' if any(map(audio,ee)) else 'video'
 ds={'title':t['title'],'search':t['title']+' '+' '.join(e['title'] for e in ee)+' '+t['genre'],'genre':t['genre'],'date':max(dates).replace('-','') if dates else '', 'views':sum(views) if views else '', 'quality':q,'video':('4k' if any(str(e.get('quality','')).upper().startswith('4K') for e in ee) else '')}
 attrib=' '.join(f'data-{key}="{h(val)}"' for key,val in ds.items())
 return f'<a class="card" href="/music/{t["slug"]}/" {attrib}><img width="720" height="720" src="/assets/covers/{t["slug"]}.svg" alt="" loading="lazy"><div class="inside"><span class="tag">{h(t["genre"])}</span><h3>{h(t["title"])}</h3><p>{len(ee)} '+('editions' if len(ee)!=1 else 'edition')+(' · Audio' if q=='audio' else ' · Video')+'</p></div></a>'
def grid(cards,n=''):return '<div class="grid '+n+'">'+''.join(cards)+'</div>'
def fmtdate(s):
 if not s:return 'Date not verified'
 d=date.fromisoformat(s);return f'{d:%B} {d.day}, {d.year}'
def dur(v):
 if not v:return 'Duration not available'
 m,s=divmod(round(float(v)),60);return f'{m}:{s:02d}'
def edition(e):
 vid=yt(e);a=info.get(vid,{ }); chosen=asset(e); ext=chosen.split('.')[-1] if chosen else ''; ds=e.get('archiveDate') or e.get('date')
 listen=f'<audio aria-label="{h(e["title"])} audio player" controls preload="none" src="/audio/{chosen}"></audio><br><a class="btn primary" href="/audio/{chosen}" download="{h(e["title"])}.{ext}">Download {ext.upper()}</a>' if chosen else '<p class="small missing">No downloadable file in this archive yet. Watch the published music video below.</p>'
 chips=[fmtdate(ds),dur(a.get('duration') or e.get('duration'))]+[s for s in (a.get('quality'),e.get('quality')) if s]
 note=f'<p class="small">{h(e["dateNote"])}</p>' if e.get('dateNote') else ''
 return f'<section class="panel"><div class="eyebrow">Edition</div><h2>{h(e["title"])}</h2><div class="meta">'+''.join(f'<span class="chip">{h(s)}</span>' for s in chips)+f'</div>{note}<div>{listen}</div>'+links([dict(label=k,url=e[k.lower()]) for k in ('YouTube','Instagram','Threads')])+'</section>'
def personart(p,card=False):
 src=p.get('photo')
 return f'<img class="{("portrait" if card else "portrait-head")}" width="500" height="500" src="{h(src)}" alt="{h(p["name"])} profile picture" loading="lazy">' if src else f'<div class="person-mark" aria-hidden="true">{h(p["initials"])}</div>'
def personcard(p):
 return f'<a class="card" href="/community/{p["slug"]}/">{personart(p,True)}<div class="inside"><span class="tag">{h(p["role"])}</span><h3>{h(p["name"])}</h3><p>{h(p["dek"])}</p></div></a>'
def storycard(a):
 return f'<a class="card" href="/articles/{a["slug"]}/"><div class="inside"><span class="tag">{h(a["category"])}</span><h3>{h(a["title"])}</h3><p>{h(a["dek"])}</p></div></a>'
def articlebody(a):
 sec=a.get('sections',[])
 prose=''.join(f'<section class="anchor" id="{slug(t["heading"])}"><h2>{h(t["heading"])}</h2>'+''.join(f'<p>{h(p)}</p>' for p in t['paragraphs'])+'</section>' for t in sec)
 if a.get('links'):prose+='<h2>Related links</h2>'+links(a['links'])
 toc='<aside class="toc"><div class="eyebrow">In this page</div>'+''.join(link(t['heading'],'#'+slug(t['heading']),'toclink') for t in sec)+'</aside>'
 return block('<div class="article-grid"><div class="bodycopy">'+prose+'</div>'+toc+'</div>')
for k,t in enumerate(cat):
 cover(t,k)
 desc=t['description'];slug0=t['slug']; artist={'@type':'Person','name':'XALPHYN','url':'https://xalphyn.netlify.app/'}
 cs={'@context':'https://schema.org','@type':'MusicRecording','name':t['title'],'genre':t['genre'],'description':desc,'byArtist':artist,'sameAs':[e['youtube'] for e in t['editions']]}
 desc2=f'<div class="detail shell"><a class="back" href="/music/">← Music archive</a><div class="detail-grid"><img width="720" height="720" src="/assets/covers/{slug0}.svg" alt="Original cover for {h(t["title"])}"><div><div class="eyebrow">XALPHYN / {h(t["genre"])}</div><h1>{h(t["title"])}</h1><p class="dek">{h(desc)}</p><div class="meta"><span class="chip">Artist · XALPHYN</span><span class="chip">Presented by SBW</span><span class="chip">AI-assisted archive</span></div></div></div></div>'
 other=[v for v in cat if v['slug']!=slug0]; other=sorted(other,key=lambda x:x['genre']!=t['genre'])[:3]
 page(f'/music/{slug0}/',t['title'],desc,desc2+block(heading('Music archive','Listen & watch')+''.join(edition(e) for e in t['editions'])+'<p class="small"><a href="/usage/">Use in your content? Read the credits and usage policy →</a></p>')+block(heading('Keep exploring','More from the archive')+grid(map(trackcard,other))),cs)
genres=''.join(f'<option>{h(g)}</option>' for g in sorted({t['genre'] for t in cat}))
filters=f'''<form class="filters" id="filters" role="search"><label>Find a track<input type="search" name="q" placeholder="Try Neon Pulse"></label><label>Genre<select name="genre"><option value="">All genres</option>{genres}</select></label><label>Sort by<select name="order"><option value="">Catalog order</option><option value="new">Newest first</option><option value="old">Oldest first</option><option value="views">YouTube views</option><option value="az">Title A–Z</option></select></label><label>Media quality / availability<select name="quality"><option value="">All media</option><option value="audio">Downloadable audio</option><option value="4k">4K video</option><option value="video">Video only</option></select></label></form>'''
page('/music/','Music archive','Find each XALPHYN video release, alternate edition and available audio.',title('The catalog / 2025–26','Music archive','Find every XALPHYN track in the archive by genre or title. Alternate versions are grouped with the original.')+block(filters+f'<p class="count" id="results" role="status">{len(cat)} tracks shown</p><p class="small">Date and view sorting uses available public metadata; unverified entries follow verified ones. Dates refer to first publication on YouTube, not store distribution. Near-midnight dates use Pakistan time. Views are an archive snapshot.</p><div id="catalog" class="grid four">'+''.join(map(trackcard,cat))+'</div>'))
people=ed.get('people',[]);stories=ed.get('articles',[])
page('/community/','Community','Meet XALPHYN, MetsuVR and Skadoucher Bass Boosts.',title('Behind the signal','Community','Meet the artist and the independent creators whose edits and collaborations helped SynthBeatsWaves grow.')+block(grid(map(personcard,people),'people')))
for p in people:
 lead='<div class="detail shell"><a class="back" href="/community/">← Community</a><div class="detail-grid">'+personart(p)+f'<div><div class="eyebrow">{h(p["role"])}</div><h1>{h(p["name"])}</h1><p class="dek">{h(p["dek"])}</p>{links(p["links"])}</div></div></div>'
 page(f'/community/{p["slug"]}/',p['name'],p['dek'],lead+articlebody({**p,'links':[]}))
page('/articles/','Articles','Read the story, people and release history behind SBW.',title('The SBW wiki','Articles','Origin stories, production notes and updates from the SynthBeatsWaves archive.')+block(grid(map(storycard,stories))))
for a in stories:
 page(f'/articles/{a["slug"]}/',a['title'],a['dek'],title(a['category'],a['title'],a['dek'])+articlebody(a),{'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['dek'],'publisher':{'@type':'Organization','name':brand}})
a=ed.get('about',{'title':'About SynthBeatsWaves','dek':'Independent music community and label by XALPHYN.'})
page('/about/',a['title'],a['dek'],title('The documentary',a['title'],a['dek'])+articlebody(a))
page('/contact/','Contact','Contact SynthBeatsWaves through its official community channels.',title('Open a channel','Contact','Questions about using a track, reporting a credit, or collaborating? Reach out through an official channel. No form or account is required.')+block(heading('Official channels','Get in touch')+links([dict(label=k,url=socials[k]) for k in ('Discord','X · updates','Instagram','YouTube')])+'<p class="small">X is for announcements and updates. Find music videos on YouTube, Instagram and Threads.</p>'))
page('/usage/','Music usage policy','How to use and credit the SynthBeatsWaves archive.',title('Credits / Creator use','Music usage policy','Use only the tracks for which SynthBeatsWaves provides a download, subject to the terms below.')+block('<div class="bodycopy panel"><h2>Royalty-free use in your content</h2><p>SynthBeatsWaves makes the available audio downloads free to use in your own content under this archive policy. Do not claim that you created or own the track or enroll it in Content ID or a similar rights-claiming system.</p><h2>Suggested credit</h2><p>“[Track title]” by XALPHYN · presented by SynthBeatsWaves. Link to the track page or original upload.</p><h2>Audio is separate from the music video</h2><p>This applies to the downloadable audio, not third-party visuals or other material in a music video. The archive consists of AI-created or AI-assisted works published as videos; it is not a list of releases distributed to streaming services. Platform policies and automated claims can still apply.</p><p><a href="/contact/">Ask about a specific use or report a credit issue →</a></p></div>'))
main='''<div class="hero"><canvas id="signal-wave" aria-hidden="true"></canvas><div class="hero-light" aria-hidden="true"></div><div class="shell"><div class="hero-copy"><div class="eyebrow">Independent music community &amp; label</div><h1>SynthBeats<span>Waves.</span></h1><p>Neon synths, bass-heavy experiments and cinematic edits. An independent music project by XALPHYN, and an archive of the people and tracks that shaped it.</p><div class="actions"><a class="btn primary" href="/music/">Explore the catalog →</a><a class="btn" href="/about/">Read the story</a></div><a class="scroll-cue mono" href="#transmissions">Scroll to explore <span aria-hidden="true">↓</span></a></div></div></div>'''
main+=f'<div class="signal"><div class="shell mono"><span class="dot">● On air since July 2025</span><span>{len(cat)} tracks / {sum(len(t["editions"]) for t in cat)} video editions</span><span>2027 · Quiet period, not a closure</span></div></div>'
featured=[next((t for t in cat if slug0==t['slug']),None) for slug0 in ('neon-dreams','memory-reboot','dreamy-souls')]
main+='<div id="transmissions" class="anchor"></div>'+block(heading('01 / Music archive','Start listening',link('All tracks →','/music/'))+grid(trackcard(t) for t in featured if t))
labels=[('10 JUL 2025','The first transmission','Neon Dreams opens the archive.','/music/neon-dreams/'),('2025–26','From visualizers to film','The edits grow into cinematic music videos.','/articles/visualizers-to-cinematic-videos/'),('2027','A quieter chapter','The archive stays online while XALPHYN steps back.','/articles/2027-a-quieter-chapter/')]
routes={a['title']:a['slug'] for a in stories}
labels[1]=(*labels[1][:3],'/articles/'+routes.get('From visualizers to cinematic videos','')+'/')
labels[2]=(*labels[2][:3],'/articles/'+routes.get('2027: A quieter chapter','')+'/')
timeline=''.join(f'<a class="era" href="{h(url)}"><span class="mono">{h(period)}</span><strong>{h(label)}</strong><span>{h(dek)}</span></a>' for period,label,dek,url in labels)
main+='<section class="interlude" aria-labelledby="interlude-h"><div class="field" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div><div class="shell interlude-inner"><div><div class="eyebrow">02 / The documentary</div><h2 id="interlude-h">The story behind the signal.</h2><p>Three chapters in how a single music video became a label and community archive.</p><a class="btn" href="/about/">Read the full history →</a></div><div class="eras">'+timeline+'</div></div></section>'
main+=block(heading('03 / People','Meet the community',link('All profiles →','/community/'))+grid(map(personcard,people),'people'))
main+=block(heading('04 / Field notes','Read the archive',link('All articles →','/articles/'))+grid(map(storycard,stories)))
page('/',brand,'SynthBeatsWaves is an independent electronic music community and label by XALPHYN. Explore the catalog, people and history.',main,{'@context':'https://schema.org','@type':'Organization','name':brand,'foundingDate':'2025-07-10','founder':{'@type':'Person','name':'XALPHYN','url':'https://xalphyn.netlify.app/'},'sameAs':[socials[k] for k in ('YouTube','Instagram','Threads','X · updates','Audiomack','GitHub')]})
page('/404/','Not found','This archive page could not be found.',title('Signal lost','Page not found','This address does not match an archive page.')+block(link('Browse the music archive','/music/')))
shutil.copyfile(OUT/'404'/'index.html',OUT/'404.html')
# Set SITE_URL to the final verified production URL when bundling for a custom deployment.
import os
base=(os.environ.get('SITE_URL') or os.environ.get('URL') or '').rstrip('/')
if base.startswith('https://'):
 from xml.sax.saxutils import escape
 sitemap=[]
 for p in OUT.rglob('index.html'):
  rel=p.parent.relative_to(OUT); path='/' if str(rel)=='.' else '/'+str(rel)+'/'
  if path=='/404/':continue
  canonical=base+path
  p.write_text(p.read_text().replace('</head>',f'<link rel="canonical" href="{h(canonical)}"><meta property="og:url" content="{h(canonical)}"></head>'))
  sitemap.append(f'<url><loc>{escape(canonical)}</loc></url>')
 (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(sorted(sitemap))+'</urlset>')
 (OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
else:(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n')
print(f'Built {len(list(OUT.rglob("index.html")))} pages, {len(cat)} tracks, {sum(len(t["editions"]) for t in cat)} editions, {len(list((OUT/"audio").glob("*.*")))} audio files.')
