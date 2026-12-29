"""Build the full static archive for Netlify with Python's standard library."""
import hashlib
import html
import json
import os
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape
from symbols import icon, sprite

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
if OUT.is_dir():
    shutil.rmtree(OUT)
OUT.mkdir()
for folder in ("assets", "audio"):
    shutil.copytree(ROOT / folder, OUT / folder)

def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))

cat, ed, info, waves = map(read, ("catalog", "editorial", "audio-info", "waveforms"))
people, stories = ed["people"], ed["articles"]
brand = "SynthBeatsWaves"
prod = (os.getenv("SITE_URL") or os.getenv("URL") or "https://synthbeatswaves.netlify.app").rstrip("/")
assert urlparse(prod).scheme in ("http", "https")
verify = '<meta name="google-site-verification" content="FXvEpDRPbKvmfXgxNOnh-hV_SBQ85dkaPlu-XgmfFho" />'
socials = {
    "YouTube": "https://youtube.com/@SynthBeatsWaves",
    "Instagram": "https://instagram.com/SynthBeatsWaves",
    "Threads": "https://threads.com/@SynthBeatsWaves",
    "X": "https://x.com/SynthBeatsWaves",
    "Discord": "https://discord.gg/22UH8gGYhE",
    "GitHub": "https://github.com/SynthBeatsWaves",
    "Audiomack": "https://audiomack.com/SynthBeatsWaves",
    "Spotify profile": "https://open.spotify.com/user/312uulkap3k73kxtijlc6lft7jq4",
}
nav = {"Home": "/", "Music": "/music/", "Community": "/community/", "Articles": "/articles/", "About": "/about/", "Contact": "/contact/"}
artist = {"@type":"Person", "@id":prod+"/community/xalphyn/#artist", "name":"XALPHYN", "url":"https://xalphyn.netlify.app/"}
org = {"@type":"Organization","@id":prod+"/#label","name":brand,"url":prod+"/","alternateName":"SBW",
       "foundingDate":"2025-07-10","founder":artist,"logo":prod+"/assets/sbw-logo.png","sameAs":list(socials.values())}

def h(x):
    return html.escape(str(x), quote=True)

def tlink(t):
    return "/music/" + t["slug"] + "/"

def pic(slug):
    return "/assets/art/" + slug + ".webp"

def vid(e):
    return e["youtube"].rsplit("/",1)[-1]

def duration(n):
    m, sec = divmod(round(n),60)
    return f"{m}:{sec:02}"

def stamp(e):
    return date.fromisoformat(e["archiveDate"]).strftime("%d %b %Y").lstrip("0")

def anchor(url, label, cls="", glyph=""):
    ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith("https://") else ""
    return f'<a class="{cls}" href="{h(url)}"{ext}>{icon(glyph) if glyph else ""}{h(label)}</a>'

def img(url,alt="",cls="",lazy=True):
    return f'<img alt="{h(alt)}" class="{cls}" src="{h(url)}" decoding="async" loading="{"lazy" if lazy else "eager"}">'

by_slug = {t["slug"]:t for t in cat}
catalogue = sorted(cat,key=lambda t:t["editions"][0]["archiveDate"],reverse=True)
tracks = []
for t in catalogue:
    for e in t["editions"]:
        key = vid(e)
        a = info[key]
        src = "/audio/" + key + "." + a["ext"]
        assert (OUT/src[1:]).is_file() and (OUT/pic(t["slug"])[1:]).is_file(), e["title"]
        tracks.append(dict(id=key, title=e["title"], page=tlink(t), cover=pic(t["slug"]), file=src,
                           length=round(a["duration"],3), peaks=waves.get(key,[]), genre=t["genre"]))
assert len(tracks)==len({t["id"] for t in tracks})
(OUT/"assets"/"queue.js").write_text("window.SBW_TRACKS="+json.dumps(tracks,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")+";\n")
version = hashlib.sha256(b"".join((OUT/"assets"/name).read_bytes() for name in
    ("site.css","queue.js","site.js","visualizer.js","wordmark.svg"))).hexdigest()[:10]

def brandlink():
    return '<a href="/" class="brand" aria-label="SynthBeatsWaves home"><span class="logo" aria-hidden="true"></span>SynthBeatsWaves</a>'

def join():
    return anchor(socials["Discord"],"Join Discord","btn discord","discord")

def header(path):
    links = ""
    for title, url in nav.items():
        active = ' aria-current="page"' if url==path or (url!="/" and path.startswith(url)) else ""
        links += f'<a href="{url}"{active}>{title}</a>'
    return f'''<header><div class="wrap topline">{brandlink()}<nav id="menu" aria-label="Main">{links}</nav>
    <div class="head-tools">{join()}<button id="hamburger" aria-label="Open navigation" aria-controls="menu" aria-expanded="false">{icon("menu")}</button></div></div></header>'''

def footer():
    social_links = "".join(anchor(u,k) for k,u in socials.items())
    return f'''<footer><div class="wrap"><div class="foot-main"><div>{brandlink()}<p>Independent music community and label<br>founded by <a href="/community/xalphyn/">XALPHYN</a> in 2025.</p></div>
    <div class="foot-links"><h2>Explore</h2><a href="/music/">Music</a><a href="/usage/">Music usage &amp; credits</a><a href="/about/">Our story</a><a href="/wiki/">SBW Wiki</a><a href="/contact/">Contact</a></div>
    <div class="foot-links platforms"><h2>Find us online</h2>{social_links}</div></div>
    <div class="foot-note"><span>© 2026 SynthBeatsWaves</span>{anchor(artist["url"],"XALPHYN’s website")}</div></div></footer>'''

initial = next(x for x in tracks if x["title"]=="Neon Dreams")

def control(key, label, css="", name=""):
    return f'<button class="control {css}" aria-label="{label}" title="{label}" data-cmd="{key}">{icon(name or key)}</button>'

def player():
    return f'''<audio id="audio" preload="none"></audio>
    <div id="deck" role="region" aria-label="Music player">
    <div class="player wrap">
      <a id="current" class="current" href="{initial["page"]}">{img(initial["cover"],"","now-cover",False)}<span><strong id="now-title" aria-live="polite">{initial["title"]}</strong><span class="by">XALPHYN</span></span></a>
      <div class="transport">{control("prev","Previous track")}{control("toggle","Play","play-main","play")}{control("next","Next track")}</div>
      <div class="scrub"><span class="elapsed">0:00</span><label class="seek"><canvas aria-hidden="true"></canvas>
      <input type="range" aria-label="Seek" step="0.05" min="0" max="{initial["length"]}" value="0"></label><span class="total">{duration(initial["length"])}</span></div>
      <div class="volume">{control("mute","Mute","","sound")}<input type="range" aria-label="Volume" value="80" min="0" max="100"></div>
      <div class="options">{control("queue","Play queue","","list")}{control("visual","Open 3D visualizer","","expand")}</div>
    </div></div>
    <dialog id="queue" aria-labelledby="q-title"><div class="q-header"><h2 id="q-title">Play queue</h2>{control("close","Close queue")}</div><div class="songs"></div></dialog>
    <div id="visual" hidden><canvas aria-hidden="true"></canvas>
      <div class="visual-head wrap">{brandlink()}<div>{control("queue","Show queue","","list")}{control("motion","Pause animation","","pause")}{control("exit","Close visualizer","","close")}</div></div>
      <div class="visual-title"><span class="tag">XALPHYN</span><h2></h2></div></div>
    <div role="status" id="notice" hidden></div>'''

pages = []
def page(path, name, description, body, schema=None, image="/assets/night-drive.webp", first=""):
    home = path=="/"
    title = (brand+" | Independent Music Label & Community") if home else name+" | "+brand
    noindex = path=="/404/" or os.getenv("CONTEXT") in ("deploy-preview","branch-deploy")
    if path != "/404/":
        pages.append(path)
    metadata = dict(schema or {"@type":"WebPage","name":name,"description":description,"url":prod+path,"publisher":org})
    metadata["@context"]="https://schema.org"
    ld = json.dumps(metadata,ensure_ascii=False, separators=(",",":")).replace("<",r"\u003c")
    preload = '<link rel="preload" href="/assets/night-drive.webp" as="image">' if home else ""
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{h(title)}</title><meta name="description" content="{h(description)}"><meta name="theme-color" content="#060711">
<link rel="canonical" href="{h(prod+path)}"><meta name="robots" content="{"noindex,follow" if noindex else "index,follow,max-image-preview:large"}">
<meta property="og:title" content="{h(title)}"><meta property="og:url" content="{h(prod+path)}"><meta property="og:site_name" content="{brand}">
<meta property="og:description" content="{h(description)}"><meta property="og:type" content="{"article" if metadata["@type"]=="Article" else "website"}">
<meta property="og:image" content="{h(prod+image)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@SynthBeatsWaves">
{verify if home else ""}<script type="application/ld+json">{ld}</script>
<link rel="icon" href="/assets/badge.webp" type="image/webp">{preload}<link rel="preload" as="font" type="font/woff" crossorigin href="/assets/fonts/SpaceGrotesk_700Bold.woff">
<link rel="stylesheet" href="/assets/site.css?v={version}"><script defer src="/assets/queue.js?v={version}"></script>
<script defer src="/assets/visualizer.js?v={version}"></script><script defer src="/assets/site.js?v={version}"></script></head>
<body class="{"home" if home else "inside"}"><a href="#main" class="skip">Skip to content</a>{sprite}
<div id="surface">{header(path)}<main id="main" tabindex="-1" data-first="{h(first or initial["id"])}">{body}</main>{footer()}</div>{player()}</body></html>'''
    dest = OUT / path.strip("/") / "index.html"
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(doc,encoding="utf-8")


def kicker(text):
    return f'<div class="tag">{icon("wave")}{h(text)}</div>'

def heading(text, label="", url=""):
    side = anchor(url,label,"more") if label else ""
    return f'<div class="section-head"><h2>{h(text)}</h2>{side}</div>'

def intro(tag, title, desc):
    return f'<div class="intro wrap">{kicker(tag)}<h1>{h(title)}</h1><p>{h(desc)}</p></div>'

def play(e, cls="round", label=""):
    return f'<button class="{cls}" data-play="{vid(e)}" aria-label="Play {h(e["title"])}">{icon("play")}<span>{h(label)}</span></button>'

def card(t, detailed=False):
    editions, name = t["editions"], t["title"]
    e = editions[0]
    data = ""
    if detailed:
        formats = " ".join(sorted({info[vid(e)]["ext"] for e in editions}))
        if any(x["quality"]=="4K" for x in editions):
            formats += " 4k"
        data = f'''data-name="{h(name)}" data-genre="{h(t['genre'])}" data-date="{e['archiveDate']}" data-formats="{formats}"
            data-views="{sum(int(x['views'] or 0) for x in editions)}" data-bitrate="{max(int(info[vid(x)]['quality'].split()[-2]) for x in editions)}"'''
    extra = f'<div class="fine">{stamp(e)} · {len(editions)} {"versions" if len(editions)>1 else "version"}</div>' if detailed else ""
    return f'''<article class="release" {data}><div class="sleeve">
    <a tabindex="-1" aria-label="{h(name)} details" href="{tlink(t)}">{img(pic(t['slug']))}</a>
    {play(e)}</div><h3>{anchor(tlink(t),name)}</h3><p>{h(t["genre"])}</p>{extra}</article>'''

def cards(lst,extra=""):
    return f'<div class="records {extra}">'+''.join(card(t) for t in lst)+'</div>'

def profiles():
    return '<div class="profiles">'+''.join(
        f'''<a href="/community/{p["slug"]}/">{img(p["photo"])}<div><h3>{h(p["name"])}</h3><span>{h(p["role"].split(" · ")[-1] if i else "Founder & artist")}</span></div></a>'''
        for i,p in enumerate(people))+'</div>'

stories[3]["title"] = "A quieter 2027"
story_art = [pic("studio"), pic("neon-dreams"), "/assets/hero.webp", pic("neon-heartbeat-fade")]

def stories_grid():
    return '<div class="stories">'+''.join(
        f'''<a href="/articles/{s["slug"]}/">{img(image)}<div><span class="minor">{h(s["category"])}</span>
        <h3>{h(s["title"])}</h3><p>{h(s["dek"])}</p></div></a>'''
        for s,image in zip(stories,story_art))+'</div>'

# Home
home = f'''<section class="hero"><div class="landscape" aria-hidden="true"></div><canvas id="dust" aria-hidden="true"></canvas>
<div class="wrap hero-inner"><div class="hero-text">
{kicker("Independent music label")}
<h1><span class="sr">SynthBeatsWaves</span>{img("/assets/wordmark.svg?v="+version,"","wordmark",False)}</h1>
<p>A music community founded by <a href="/community/xalphyn/">XALPHYN</a>. <br>Synthwave, phonk and electronic music for creators.</p>
<div class="actions"><button data-cmd="toggle" class="btn primary listen">{icon("play")}<span>Listen now</span></button>
{anchor("/music/","Explore music","btn ghost","library")}</div>
</div></div></section>
<div id="player-space" class="wrap"></div>
<section class="wrap block first" id="transmissions">{heading("Latest releases","View all music","/music/")}{cards(catalogue[:5],"five")}</section>
<section class="wrap origin"><div class="origin-art">{img("/assets/hero.webp")}</div><div>
{kicker("Our story")}<h2>It started with <br>Neon Dreams.</h2>
<p>On July 10, 2025, XALPHYN posted a single visualizer on YouTube. One image, a little motion and a synthwave track. By December, he was cutting whole scenes to the beat.</p>
<div class="actions">{anchor("/about/","Read our story","btn ghost","book")}{anchor("/music/neon-dreams/","Neon Dreams","text-link","music")}</div>
</div></section>
<section class="wrap block">{heading("The community","All profiles","/community/")}{profiles()}</section>
<section class="wrap block">{heading("Articles","All articles","/articles/")}{stories_grid()}</section>'''
page("/",brand,"Listen to XALPHYN’s synthwave, electronic and phonk tracks. Find royalty-free audio for your videos and meet the SynthBeatsWaves community.",home,org)

# Catalogue
def select(name, label, items):
    opts="".join(f'<option value="{h(k)}">{h(v)}</option>' for k,v in items)
    return f'<label class="select"><span class="sr">{label}</span><select aria-label="{label}" id="{name}">{opts}</select></label>'

genres = ["Synthwave","Retrowave","EDM","Phonk","Reggaeton","Electronic","Electronic Pop"]
filters = f'''<form id="filters" role="search"><label class="search">{icon("search")}
<input type="search" id="term" placeholder="Search tracks" aria-label="Search tracks" autocomplete="off"></label>
{select("genre","Genre",[("","All genres")]+[(g,g) for g in genres])}
{select("format","Quality and format",[("","All formats"),("4k","4K video"),("mp3","MP3 audio"),("m4a","M4A audio"),("high","192 kbps or higher")])}
{select("order","Sort tracks",[("new","Newest first"),("old","Oldest first"),("popular","Most viewed"),("quality","Highest bitrate"),("name","Title A–Z")])}
</form>'''
music = intro("XALPHYN","Music catalog",f'{len(cat)} tracks and {len(tracks)} recordings. Listen here, download the audio or watch the original videos.')
music += f'''<section class="wrap">{filters}<div class="results"><span role="status" id="count">{len(cat)} tracks</span>
{anchor("/usage/","Using the music","more")}</div>
<div id="catalog" class="records five">{"".join(card(t,True) for t in catalogue)}</div>
<div id="empty" hidden><h2>No tracks found</h2><p>Try a different title, genre or format.</p><button class="btn ghost" type="reset" form="filters">Clear filters</button></div>
<p class="fine method">Dates follow the first YouTube upload in Pakistan time. Popularity uses the archived YouTube view count across versions. Quality uses the highest audio bitrate for each title. The 4K label comes from the original upload.</p></section>'''
page("/music/","Music catalog","Search every XALPHYN track on SBW by genre, audio quality or release date. Listen, download or watch on YouTube, Instagram and Threads.",music,
    {"@type":"ItemList","name":"SynthBeatsWaves music catalog","itemListElement":[{"@type":"ListItem","position":i+1,"url":prod+tlink(t),"name":t["title"]} for i,t in enumerate(catalogue)]},
    first=tracks[0]["id"])

def edition(e):
    key = vid(e)
    audio = info[key]
    ext = audio["ext"]
    url = "/audio/" + key + "." + ext
    video = " · "+e["quality"] if e["quality"] else ""
    links = "".join(anchor(e[k.lower()],k,"social",k.lower()) for k in ["YouTube","Instagram","Threads"])
    credit = f'“{e["title"]}” by XALPHYN · Presented by SynthBeatsWaves. {e["youtube"]}'
    return f'''<article class="edition" id="v-{key}"><div class="ed-title">
    <div><h3>{h(e["title"])}</h3><p>{duration(audio["duration"])} · {h(audio["quality"])}</p></div>
    <div class="actions">{play(e,"btn primary ed-play","Play")}
    <a class="btn ghost" href="{url}" download="{h("XALPHYN - "+e["title"]+"."+ext)}">{icon("download")}Download {ext.upper()}</a></div></div>
    <p class="fine">YouTube · {stamp(e)} · {duration(e["duration"])}{video} · {e["views"]:,} views (snapshot)</p>
    <div class="social-row">{links}<button class="social" data-credit="{h(credit)}">{icon("copy")}<span>Copy credit</span></button></div>
    </article>'''

for i,t in enumerate(catalogue):
    slug, editions = t["slug"], t["editions"]
    img_url = pic(slug)
    others = sorted((x for x in catalogue if x!=t),key=lambda x: (x["genre"]!=t["genre"],abs(catalogue.index(x)-i)))[:4]
    extra = '<p>Video by <a href="/community/metsuvr/">MetsuVR</a>. First uploaded July 17, 2026 and announced for July 18.</p>' if slug=="dreamy-souls" else ""
    content = f'''<div class="wrap detail-top"><div class="crumb"><a href="/music/">Music</a> / {h(t["title"])}</div>
    <div class="feature"><div class="cover">{img(img_url,"Cover art for "+t["title"],"",False)}</div><div>
    {kicker(t["genre"])}<h1>{h(t["title"])}</h1><div class="credits">{anchor("/community/xalphyn/","XALPHYN")} <span>·</span> Presented by {anchor("/about/","SynthBeatsWaves")}</div>
    <p>{h(t["description"])}</p>{extra}<div class="actions">{play(editions[0],"btn primary ed-play","Play track")}{anchor("#listen","Versions & downloads","btn ghost","download")}</div>
    </div></div></div>
    <section class="wrap block" id="listen">{heading("Listen & download")}
    {"".join(edition(e) for e in editions)}
    <div class="notice"><h3>For creators</h3><p>Use the downloadable audio royalty-free in your content. Keep the artist credit with XALPHYN and leave the music out of Content ID. The permission covers audio only. {anchor("/usage/","Read the usage policy")}</p>
    <p class="fine">These recordings were created with AI and published as videos on SBW’s social channels. Dates use Pakistan time.</p></div></section>
    <section class="wrap block">{heading("More to explore","All music","/music/")}{cards(others)}</section>'''
    schema = {"@type":"MusicRecording","name":t["title"],"genre":t["genre"],"url":prod+tlink(t),"description":t["description"],
              "byArtist":artist,"publisher":org,"image":prod+img_url,"datePublished":editions[0]["archiveDate"],
              "duration":"PT"+str(round(info[vid(editions[0])]["duration"]))+"S",
              "sameAs":[editions[0][k] for k in ("youtube","instagram","threads")],
              "audio":[{"@type":"AudioObject","name":e["title"],"contentUrl":prod+"/audio/"+vid(e)+"."+info[vid(e)]["ext"],
                         "duration":"PT"+str(round(info[vid(e)]["duration"]))+"S","uploadDate":e["archiveDate"]} for e in editions]}
    page(tlink(t),t["title"]+" by XALPHYN",t["description"],content,schema,img_url,vid(editions[0]))


# Editorial cross-links are resolved at build time so every article works without JavaScript.
references = {t["title"]:tlink(t) for t in cat}
references.update({"XALPHYN":"/community/xalphyn/","Skadoucher Bass Boosts":"/community/skadoucher-bass-boosts/","MetsuVR":"/community/metsuvr/","SynthBeatsWaves":"/about/"})
matcher = re.compile(r'(?<!\w)('+"|".join(re.escape(k) for k in sorted(references,key=len,reverse=True))+r')(?!\w)')

def essay(obj, path):
    links = "".join(anchor(u["url"],u["label"]) for u in obj["links"])
    sections, toc, linked = "", "", {path}
    def cite(match):
        ref = references[match[0]]
        if ref in linked:
            return match[0]
        linked.add(ref)
        return anchor(ref,match[0])
    for n,s in enumerate(obj["sections"]):
        title = h(s["heading"].replace(" | "," · "))
        toc += f'<a href="#part-{n+1}">{title}</a>'
        ps = "".join("<p>"+matcher.sub(cite,h(p))+"</p>" for p in s["paragraphs"])
        sections += f'<section id="part-{n+1}"><h2>{title}</h2>{ps}</section>'
    return f'''<div class="wrap essay"><aside><span class="minor">On this page</span>{toc}</aside>
    <article>{sections}<div class="sources"><h2>Related links</h2>{links}</div></article></div>'''

def banner(image):
    return '<div class="wrap banner">'+img(image,"","",False)+'</div>'

page("/community/","Community","Meet XALPHYN, MetsuVR and Skadoucher Bass Boosts.",intro("Behind the music","Community",
    "Meet the artist who started SBW and the creators who took the tracks into VRChat and bass-boosted edits.")+
    f'''<section class="wrap">{profiles()}</section><section class="wrap block">{heading("Community projects")}
    <div class="stories"><a href="/music/dreamy-souls/">{img(pic("dreamy-souls"))}<div><span class="minor">MetsuVR</span><h3>Dreamy Souls</h3><p>Watch the VRChat music video or play the original recording.</p></div></a>
    <a href="{h(people[2]["links"][-1]["url"])}" target="_blank" rel="noopener noreferrer">{img(pic("neon-pulse"))}<div><span class="minor">Skadoucher Bass Boosts</span><h3>Bass-boosted edits</h3><p>Hear the selection of XALPHYN tracks that Skadoucher edited for his YouTube playlist.</p></div></a></div>
    </section><section class="wrap invite"><h2>Join the community</h2>{join()}</section>''')
for i,p in enumerate(people):
    path = "/community/"+p["slug"]+"/"
    body = f'''<div class="wrap detail-top"><div class="crumb"><a href="/community/">Community</a> / {h(p["name"])}</div>
    <div class="feature bio">{img(p["photo"],p["name"]+" profile image","avatar",False)}<div>
    {kicker(p["role"])}<h1>{h(p["name"])}</h1><p>{h(p["dek"])}</p>
    <div class="actions">{anchor(p["links"][0]["url"],["Artist website","MetsuVR on YouTube","YouTube channel"][i],"btn primary")}
    {anchor(["/music/","/music/dreamy-souls/",p["links"][-1]["url"]][i],["Music catalog","Dreamy Souls","Bass-boost playlist"][i],"btn ghost","music")}</div></div></div></div>'''
    schema = {"@type":"ProfilePage","url":prod+path,"mainEntity":{"@type":"Person","name":p["name"],"image":prod+p["photo"],
             "description":p["dek"],"sameAs":[a["url"] for a in p["links"] if "@" in a["url"] or a["url"]==artist["url"]]}}
    page(path,p["name"],p["dek"],body+essay(p,path),schema,p["photo"])
page("/articles/","Articles","Read the story of XALPHYN, the first upload and the shift to cinematic music videos.",intro("From the label","Articles",
    "Stories from the editing timeline, the people behind the videos and the plans for 2027.")+'<section class="wrap">'+stories_grid()+'</section>')
for i,s in enumerate(stories):
    path = "/articles/"+s["slug"]+"/"
    content = intro(s["category"],s["title"],s["dek"])+banner(story_art[i])+essay(s,path)
    more = stories[(i+1)%len(stories)]
    content += f'''<div class="wrap invite"><div><span class="minor">Read next</span><h2>{anchor("/articles/"+more["slug"]+"/",more["title"])}</h2></div>{anchor("/articles/","All articles","btn ghost","book")}</div>'''
    page(path,s["title"],s["dek"],content,{"@type":"Article","headline":s["title"],"publisher":org,"author":org,
        "image":prod+story_art[i],"description":s["dek"],"url":prod+path},story_art[i])

about=ed["about"]
page("/about/",about["title"],about["dek"],intro("Our history",about["title"],about["dek"])+banner("/assets/hero.webp")+essay(about,"/about/")+
     f'<section class="wrap block">{heading("The people behind SBW","All profiles","/community/")}{profiles()}</section>',{"@type":"AboutPage","name":about["title"],"about":org},"/assets/hero.webp")

def directory(name, links):
    return '<section><h2>'+h(name)+'</h2>'+''.join(anchor(url,k) for k,url in links.items())+'</section>'

wiki = intro("Reference","SBW Wiki","Browse every track, profile and chapter of the SynthBeatsWaves story.")+'<div class="wrap directory">'
wiki += directory("Tracks",{t["title"]:tlink(t) for t in sorted(cat,key=lambda x:x["title"].lower())})
wiki += '<div>'+directory("People",{p["name"]:"/community/"+p["slug"]+"/" for p in people})
wiki += directory("Articles",{a["title"]:"/articles/"+a["slug"]+"/" for a in stories})+'</div>'
wiki += directory("Label",{"History":"/about/","Music catalog":"/music/","Music usage & credits":"/usage/","Contact":"/contact/","XALPHYN’s website":artist["url"]})+'</div>'
page("/wiki/","SBW Wiki","An index of all SynthBeatsWaves tracks, contributors, articles and creator resources.",wiki)

contact = intro("Community channels","Contact","For collaborations, music usage questions or credit corrections, reach out on Discord or Instagram. Include the track title and a link so we can find the right version.")
contact += f'''<div class="wrap actions">{join()}{anchor(socials["Instagram"],"Instagram","btn ghost","instagram")}</div>'''
contact += '<div class="wrap directory">'+directory("Music videos",{k:socials[k] for k in ["YouTube","Instagram","Threads"]})
contact += directory("Announcements",{"SBW on X":socials["X"],"Label articles":"/articles/"})
contact += directory("Other profiles",{k:socials[k] for k in ["GitHub","Audiomack","Spotify profile"]})+'</div>'
page("/contact/","Contact","Contact SynthBeatsWaves about music, credits or collaborations through the official community channels.",contact)

usage = intro("For creators","Music usage & credits","The audio downloads on SynthBeatsWaves are free to use in your own content under the label’s royalty-free usage policy.")
usage += f'''<div class="wrap terms">
    <h2>Using the audio</h2><p>Choose a version on a <a href="/music/">track page</a> and download the recording. You can use it in a video, stream or edit. Do not present the music as your own, claim ownership or register it with Content ID or a similar rights-claiming service.</p>
    <h2>Suggested credit</h2><p>Use the Copy credit button beside a recording to get the correct title, artist and video link. For the first track, that looks like this.</p>
    <blockquote>“Neon Dreams” by XALPHYN · Presented by SynthBeatsWaves. {anchor(cat[0]["editions"][0]["youtube"],"Original video")}</blockquote>
    <h2>What the permission covers</h2><p>This permission applies to the downloadable audio. Artwork, video footage and other creators’ visuals have separate rights. Platform rules and automated claims may still apply.</p>
    <p>The 2025–2026 catalog was created with AI music tools and published as videos and visualizers on social platforms. These tracks were never formally distributed to music stores.</p>
    {anchor("/contact/","Ask about a track","btn ghost")}</div>'''
page("/usage/","Music usage & credits","How to use and credit XALPHYN’s music in videos, streams and edits.",usage)
page("/404/","Page not found","This page could not be found.",intro("404","Page not found","This link may have changed. Find the track or story in the SBW Wiki.")+
    f'<div class="wrap actions">{anchor("/wiki/","Browse the wiki","btn primary")}{anchor("/","Home","btn ghost")}</div>')
shutil.copyfile(OUT/"404"/"index.html", OUT/"404.html")
shutil.copytree(ROOT/"artwork"/"track-covers",OUT/"assets"/"covers")
locs = "".join(f'<url><loc>{escape(prod+p)}</loc></url>\n' for p in sorted(pages))
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+locs+'</urlset>')
(OUT/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+prod+"/sitemap.xml\n")
print(f"Built {len(list(OUT.rglob('index.html')))} pages including 404, {len(cat)} titles, {len(tracks)} audio files.")

