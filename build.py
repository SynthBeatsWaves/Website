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
from player import library

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
if OUT.is_dir():
    shutil.rmtree(OUT)
OUT.mkdir()
for folder in ("assets", "audio"):
    shutil.copytree(ROOT / folder, OUT / folder)
# Retire the former portrait from the public site and the offline player.
(OUT / "assets/people/xalphyn.jpg").unlink(missing_ok=True)

def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))

cat, ed, info, waves = map(read, ("catalog", "editorial", "audio-info", "waveforms"))
people, stories = ed["people"], ed["articles"]
notes=read("notes")
boost=people[2]["links"][-1]["url"]
brand = "SynthBeatsWaves"
prod = (os.getenv("SITE_URL") or os.getenv("URL") or "https://synthbeatswaves.netlify.app").rstrip("/")
assert urlparse(prod).scheme in ("http", "https")
verify = '<meta name="google-site-verification" content="FXvEpDRPbKvmfXgxNOnh-hV_SBQ85dkaPlu-XgmfFho" />'
socials = {
    "YouTube": "https://youtube.com/@SynthBeatsWaves",
    "Instagram": "https://instagram.com/SynthBeatsWaves",
    "Threads": "https://threads.com/@SynthBeatsWaves",
    "Telegram": "https://t.me/synthbeatswaves",
    "X": "https://x.com/SynthBeatsWaves",
    "Discord": "https://discord.gg/22UH8gGYhE",
    "GitHub": "https://github.com/SynthBeatsWaves",
    "Audiomack": "https://audiomack.com/SynthBeatsWaves",
    "Spotify profile": "https://open.spotify.com/user/312uulkap3k73kxtijlc6lft7jq4",
}
nav = {"Home": "/", "Music": "/music/", "Player": "/app/", "Community": "/community/", "Articles": "/articles/", "About": "/about/", "Wiki": "/wiki/", "Contact": "/contact/"}
artist = {"@type":"Person", "@id":"https://xalphyn.netlify.app/profile/#artist", "name":"XALPHYN", "url":"https://xalphyn.netlify.app/"}
org = {"@type":"Organization","@id":prod+"/#label","name":brand,"url":prod+"/","alternateName":"SBW",
       "foundingDate":"2025-07-10","founder":artist,"logo":prod+"/assets/sbw-original.webp","sameAs":list(socials.values())}

def h(x):
    return html.escape(str(x), quote=True)

def tlink(t):
    return "/music/" + t["slug"] + "/"

def pic(slug):
    return "/assets/art/" + slug + ".webp"

def vid(e):
    return e["youtube"].rsplit("/",1)[-1]

def poster(e):
    key = e.get("poster", vid(e))
    url = "/assets/posters/" + key + ".webp"
    return url if (OUT/url[1:]).is_file() else ""

for slug in ("dreamy-souls","neon-hearts","oasis"):
    next(t for t in cat if t["slug"]==slug)["editions"][0]["poster"]=slug
next(t for t in cat if t["slug"]=="neon-dreams")["editions"][1]["poster"]="neon-dreams-2"

def square(e):
    return "/assets/squares/"+vid(e)+".webp"

def genre(t,e):
    return "Dark Heavy Synth / Electronic" if vid(e)=="4mwQzsyHeKE" else t["genre"]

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
lyrics = read("lyrics")
for sheet in lyrics.values():
    sheet["label"] = {"release":"Release lyrics", "draft":"Audio transcription · unverified", "excerpt":"Partial transcription · unverified"}[sheet["source"]]
    sheet["label"] += " · " + {"en":"English","es":"Español","pt":"Português"}[sheet["lang"]]
tracks = []
for t in catalogue:
    for e in t["editions"]:
        key = vid(e)
        e["genre"]=genre(t,e)
        a = info[key]
        src = "/audio/" + key + "." + a["ext"]
        assert (OUT/src[1:]).is_file() and (OUT/pic(t["slug"])[1:]).is_file(), e["title"]
        e["detail"]=tlink(t)+"recording-"+str(t["editions"].index(e)+1)+"/"
        tracks.append(dict(id=key, detail=e["detail"], title=e["title"], page=tlink(t), cover=square(e), file=src, lyrics=lyrics.get(key),
                           size=(OUT/src[1:]).stat().st_size, length=round(a["duration"],3), peaks=waves.get(key,[]), genre=genre(t,e)))
assert len(tracks)==len({t["id"] for t in tracks})
(OUT/"assets"/"queue.js").write_text("window.SBW_TRACKS="+json.dumps(tracks,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")+";\n")
version = hashlib.sha256(b"".join((OUT/"assets"/name).read_bytes() for name in
    ("site.css","player.css","player.js","queue.js","site.js","visualizer.js","wordmark.svg"))).hexdigest()[:10]

def brandlink():
    return '<a href="/" class="brand" aria-label="SynthBeatsWaves home"><span class="logo" aria-hidden="true"></span>SynthBeatsWaves</a>'

def join():
    return anchor(socials["Discord"],"Join Discord","btn discord","discord")

def header(path):
    links = ""
    for title, url in nav.items():
        active = ' aria-current="page"' if url==path or (url!="/" and path.startswith(url)) else ""
        links += f'<a href="{url}"{active}>{title}</a>'
    action = ('<button class="btn install" data-install>'+icon("download")+'Install</button>') if path=="/app/" else join()+anchor("/app/","Player","btn install back-to-app","disc")
    mark = brandlink().replace("</span>SynthBeatsWaves", "</span>SBW Player") if path=="/app/" else brandlink()
    return f'''<header><div class="wrap topline">{mark}<nav id="menu" aria-label="Main">{links}</nav>
    <div class="head-tools">{action}<button id="hamburger" aria-label="Open navigation" aria-controls="menu" aria-expanded="false">{icon("menu")}</button></div></div></header>'''

def footer():
    social_links = "".join(anchor(u,k) for k,u in socials.items())
    return f'''<footer><div class="wrap"><div class="foot-main"><div>{brandlink()}<p>Independent music community and label<br>founded by <a href="/community/xalphyn/">XALPHYN</a> in 2025.</p></div>
    <div class="foot-links"><h2>Explore</h2><a href="/videos/">Music videos</a><a href="https://xalphyn.netlify.app/map/?node=sbw">XALPHYN wiki map ↗</a><a href="/app/">SBW Player</a><a href="{h(boost)}" target="_blank" rel="noopener">Bass-boost playlist</a><a href="/music/">Music</a><a href="/usage/">Music usage &amp; credits</a><a href="/about/">Our story</a><a href="/wiki/">SBW Wiki</a><a href="/artwork/">Poster gallery</a><a href="/contact/">Contact</a></div>
    <div class="foot-links platforms"><h2>Find us online</h2>{social_links}</div></div>
    <div class="foot-note"><span>© 2027 SynthBeatsWaves</span><button id="intro-replay" type="button">Replay intro</button>{anchor(artist["url"],"XALPHYN’s website")}</div></div></footer>'''

initial = next(x for x in tracks if x["title"]=="Neon Dreams")

def control(key, label, css="", name=""):
    return f'<button class="control {css}" aria-label="{label}" title="{label}" data-cmd="{key}">{icon(name or key)}</button>'

def player():
    return f'''<audio id="audio" preload="none"></audio>
    <div id="deck" role="region" aria-label="Music player">
    <div class="player wrap">
      <a id="current" class="current" href="{initial["detail"]}">{img(initial["cover"],"","now-cover",False)}<span><strong id="now-title" aria-live="polite">{initial["title"]}</strong><span class="by">XALPHYN</span></span></a>
      <div class="transport">{control("prev","Previous track")}{control("toggle","Play","play-main","play")}{control("next","Next track")}</div>
      <div class="scrub"><span class="elapsed">0:00</span><label class="seek"><canvas aria-hidden="true"></canvas>
      <input type="range" aria-label="Seek" step="0.05" min="0" max="{initial["length"]}" value="0"></label><span class="total">{duration(initial["length"])}</span></div>
      <div class="volume">{control("mute","Mute","","sound")}<input type="range" aria-label="Volume" value="80" min="0" max="100"></div>
      <div class="options">{control("queue","Play queue","","list")}{control("visual","Open 3D visualizer","","expand")}</div>
    </div></div>
    <dialog id="queue" aria-labelledby="q-title"><div class="q-header"><h2 id="q-title">Play queue</h2>{control("close","Close queue")}</div><div class="songs"></div></dialog>
    <div id="visual" hidden><canvas aria-hidden="true"></canvas>
      <div class="visual-head wrap">{brandlink()}<div>{control("queue","Show queue","","list")}{control("motion","Pause animation","","pause")}{control("exit","Close visualizer","","close")}</div></div>
      <button id="scene-mode" type="button" aria-pressed="false" title="Change visualizer scene">Switch to tunnel</button><div class="visual-title"><span class="tag">XALPHYN</span><h2></h2></div></div>
    <div role="status" id="notice" hidden></div>'''

intro_markup = (ROOT/"intro.html").read_text() + "<script>" + (ROOT/"intro.js").read_text() + "</script>"
pages = []
def page(path, name, description, body, schema=None, image="/assets/city.webp", first=""):
    home = path=="/"
    title = (brand+" | Independent Music Label & Community") if home else name+" | "+brand
    noindex = path=="/404/" or os.getenv("CONTEXT") in ("deploy-preview","branch-deploy")
    if path != "/404/":
        pages.append(path)
    metadata = dict(schema or {"@type":"WebPage","name":name,"description":description,"url":prod+path,"publisher":org})
    metadata["@context"]="https://schema.org"
    metadata.setdefault("@id",prod+path+"#page")
    if path.startswith("/articles/"):
        metadata["about"]=[{"@id":org["@id"]},{"@id":artist["@id"]}]
    if path=="/community/xalphyn/":metadata["mainEntity"]["@id"]=artist["@id"]
    ld = json.dumps(metadata,ensure_ascii=False, separators=(",",":")).replace("<",r"\u003c")
    preload = '<link rel="preload" href="/assets/city.webp" as="image">' if home else ""
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{h(title)}</title><meta name="description" content="{h(description)}"><meta name="theme-color" content="#060711">
<link rel="canonical" href="{h(prod+path)}"><meta name="robots" content="{"noindex,follow" if noindex else "index,follow,max-image-preview:large"}">
<meta property="og:title" content="{h(title)}"><meta property="og:url" content="{h(prod+path)}"><meta property="og:site_name" content="{brand}">
<meta property="og:description" content="{h(description)}"><meta property="og:type" content="{"article" if metadata["@type"]=="Article" else "website"}">
<meta property="og:image" content="{h(prod+image)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@SynthBeatsWaves">
{verify if home else ""}<script type="application/ld+json">{ld}</script>
<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/assets/player-180.png">
<meta name="apple-mobile-web-app-title" content="SBW Player"><meta name="apple-mobile-web-app-capable" content="yes">
<link rel="icon" href="/assets/sbw-original.webp" type="image/webp">{preload}<link rel="preload" as="font" type="font/woff" crossorigin href="/assets/fonts/SpaceGrotesk_700Bold.woff">
<link rel="stylesheet" href="/assets/site.css?v={version}"><link rel="stylesheet" href="/assets/player.css?v={version}">
<script defer src="/assets/queue.js?v={version}"></script>
<script defer src="/assets/visualizer.js?v={version}"></script><script defer src="/assets/player.js?v={version}"></script><script defer src="/assets/site.js?v={version}"></script></head>
<body class="{"home" if home else "inside player-page" if path=="/app/" else "inside"}"><a href="#main" class="skip">Skip to content</a>{intro_markup}{sprite}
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
        data = f'''data-name="{h(name)}" data-genre="{h(" ".join(genre(t,x) for x in editions))}" data-date="{e['archiveDate']}" data-formats="{formats}"
            data-views="{sum(int(x['views'] or 0) for x in editions)}" data-bitrate="{max(int(info[vid(x)]['quality'].split()[-2]) for x in editions)}"'''
    extra = f'<div class="fine">{stamp(e)} · {len(editions)} {"versions" if len(editions)>1 else "version"}</div>' if detailed else ""
    return f'''<article class="release" {data}><div class="sleeve">
    <a tabindex="-1" aria-label="{h(name)} details" href="{tlink(t)}">{img(square(e))}</a>
    {play(e)}</div><h3>{anchor(tlink(t),name)}</h3><p>{h(t["genre"])}</p>{extra}</article>'''

def cards(lst,extra=""):
    return f'<div class="records {extra}">'+''.join(card(t) for t in lst)+'</div>'

def profiles():
    highlights = [
        ("17 titles · 27 recordings", "/music/", "Browse the catalog"),
        ("Dreamy Souls · AMV", "/music/dreamy-souls/", "Watch the collaboration"),
        ("Bass-boosted edits", people[2]["links"][-1]["url"], "Open the playlist")]
    cards = ""
    for i,p in enumerate(people):
        credit,link,label = highlights[i]
        profile = "/community/"+p["slug"]+"/"
        more = [("/articles/xalphyn-and-the-first-upload/","How SBW began"),("/articles/dreamy-souls-video/","Behind the edit"),("/articles/the-bass-boost-playlist/","Playlist guide")][i]
        cards += f"""<article class="member">
        <div class="portrait"><a href="{profile}" aria-label="{h(p['name'])} profile">{img(p["photo"],p["name"])}</a><span>{h(credit)}</span></div>
        <h3>{anchor(profile,p["name"])}</h3><strong>{h(p["role"])}</strong>
        <p>{h(p["dek"])}</p><div class="member-work">{anchor(more[0],more[1])}{anchor(p["links"][0]["url"],"Official profile ↗" if i==0 else "YouTube ↗")}</div><div class="bylines">{anchor(profile,"Read profile →")}{anchor(link,label)}</div>
        </article>"""
    return '<div class="profiles">'+cards+'</div>'

stories[3]["title"] = "A quieter 2027"
story_art = [pic("studio"), pic("neon-dreams"), "/assets/hero.webp", pic("neon-heartbeat-fade")]

story_art.extend(pic(a["art"]) for a in stories[4:])
def primary_cover(slug):
    return square(by_slug[slug]["editions"][0])
story_art[1]=primary_cover("neon-dreams")
story_art[3]=primary_cover("neon-heartbeat-fade")
for ix,story in enumerate(stories[4:],4):
    if story["art"] in by_slug:
        story_art[ix]=primary_cover(story["art"])
def stories_grid(limit=None):
    return '<div class="stories">'+''.join(
        f'''<a href="/articles/{s["slug"]}/">{img(image)}<div><span class="minor">{h(s["category"])}</span>
        <h3>{h(s["title"])}</h3><p>{h(s["dek"])}</p></div></a>'''
        for s,image in zip(stories[:limit],story_art))+'</div>'

# Scroll through three moments from the archive in release order.
def chapters():
    items = [
        ("neon-dreams","July 2025","One skyline, two recordings.","XALPHYN launched SynthBeatsWaves with Neon Dreams. Eight days later, a second recording gave that skyline a different sound.",1,"xalphyn-and-the-first-upload"),
        ("neon-hearts","November 2025","The city comes alive.","By Neon Hearts, XALPHYN was cutting film scenes to synthwave. A figure on a rain-soaked street replaced the still image of the early visualizers.",0,"from-visualizers-to-cinematic-videos"),
        ("dreamy-souls","July 2026","Two creators, one world.","MetsuVR brought his cat avatar and VRChat worlds to XALPHYN’s Dreamy Souls. Their first SBW video together arrived just after the label’s first anniversary.",0,"dreamy-souls-video")]
    out=""
    for i,(slug,month,title,copy,number,article) in enumerate(items,1):
        t=by_slug[slug]
        e=t["editions"][number]
        out+=f"""<section class="moment" id="chapter-{i}"><div class="wrap shot">
        <div class="frame"><a href="{e['detail']}">{img(poster(e),e['title']+' poster')}</a></div>
        <div class="caption"><div class="minor">0{i} / 03　 ·　 {month}</div><h2>{title}</h2>
        <p>{copy}</p><div class="actions">{play(e,'btn primary',e['title'])}
        {anchor('/articles/'+article+'/','Read the story →','text-link')}</div></div></div></section>"""
    return '<div class="history" id="story"><div class="route-rail" role="navigation" aria-label="History chapters"><a href="#chapter-1">01　Origins</a><a href="#chapter-2">02　Cinema</a><a href="#chapter-3">03　VRChat</a></div>'+out+'</div>'

def shelf():
    slides=[]
    for index,t in enumerate(tracks,1):
        link=t["detail"]
        slides.append(f"""<article><a href="{link}">{img(t['cover'],'')}<span>{h(t['title'])}</span></a>
            <button class="round" data-play="{t['id']}" aria-label="Play {h(t['title'])}">{icon('play')}</button></article>""")
    return f"""<section class="wrap block crate" aria-label="Browse recordings">
        <div class="section-head"><h2>All 27 recordings</h2><div class="stepper"><button aria-label="Previous cover" data-step="-1">←</button><button aria-label="Next cover" data-step="1">→</button></div></div>
        <div class="shelf" tabindex="0" aria-label="Swipe to browse recordings">{''.join(slides)}</div>
        <div class="facts">{anchor('/videos/','Watch the videos →')}{anchor('/app/','Open the player →')}{anchor('/artwork/#covers','All square covers →')}</div></section>"""

# Home
home = f'''<section class="hero"><div class="landscape" aria-hidden="true"></div><div class="signal" aria-hidden="true">{img("/assets/sbw-original.webp","","",False)}</div><canvas id="dust" aria-hidden="true"></canvas>
<div class="wrap hero-inner"><div class="hero-text">
{kicker("Independent Music Community & Label")}
<h1><span class="sr">SynthBeatsWaves</span>{img("/assets/wordmark.svg?v="+version,"","wordmark",False)}</h1>
<p>A project by <a href="/community/xalphyn/">XALPHYN</a><br> Synthwave, phonk and electronic music for creators.</p>
<div class="actions"><button data-cmd="toggle" class="btn primary listen">{icon("play")}<span>Listen now</span></button>
{anchor("/app/","Open player","btn ghost","disc")}</div>
</div></div>
<div class="wrap scene-tools"><a href="#story">↓　Our story</a><button type="button" data-open-scene>{icon("wave")} Visualizer</button><button id="motion" hidden>Pause motion</button></div></section>
<div id="player-space" class="wrap"></div>
<section class="wrap block first" id="transmissions">{heading("Latest releases","View all music","/music/")}{cards(catalogue[:5],"five")}</section>
{chapters()}
{shelf()}
<div class="wrap invite">{anchor("/about/","The full history →","text-link")}{anchor("/artwork/","Poster gallery","btn ghost")}{anchor("/wiki/","Explore SBW Wiki","btn primary","book")}</div>
<section class="wrap block">{heading("The community","All profiles","/community/")}{profiles()}</section>
<section class="wrap block">{heading("Articles","All articles","/articles/")}{stories_grid(4)}</section>'''
page("/",brand,"SynthBeatsWaves is an independent music community and label, a project by XALPHYN. Listen to synthwave, phonk and electronic music for creators.",home,org)

page("/app/","SBW Player","Stream all XALPHYN recordings, save music for offline listening and explore the SBW community.",library(tracks),
    {"@type":"WebApplication","name":"SBW Player","url":prod+"/app/","applicationCategory":"MultimediaApplication","publisher":org},first=tracks[0]["id"])

# Catalogue
def select(name, label, items):
    opts="".join(f'<option value="{h(k)}">{h(v)}</option>' for k,v in items)
    return f'<label class="select"><span class="sr">{label}</span><select aria-label="{label}" id="{name}">{opts}</select></label>'

genres = ["Synthwave","Retrowave","EDM","Phonk","Reggaeton","Electronic","Electronic Pop"]
filters = f'''<form id="filters" role="search"><label class="search">{icon("search")}
<input type="search" id="term" placeholder="Search tracks or lyrics" aria-label="Search tracks or lyrics" autocomplete="off"></label>
{select("genre","Genre",[("","All genres")]+[(g,g) for g in genres])}
{select("format","Quality and format",[("","All formats"),("4k","4K video"),("mp3","MP3 audio"),("m4a","M4A audio"),("high","192 kbps or higher")])}
{select("order","Sort tracks",[("new","Newest first"),("old","Oldest first"),("popular","Most viewed"),("quality","Highest bitrate"),("name","Title A–Z")])}
</form>'''
music = intro("XALPHYN","Music catalog",f'{len(cat)} tracks and {len(tracks)} recordings. Every video is now on YouTube, Instagram and Threads. New videos will go up on all three together.')
shortcuts = [
    ("/app/", "disc", "SBW Player", "Listen offline"),
    ("/app/?view=lyrics", "book", "Lyrics", "Browse by version"),
    (boost, "wave", "Bass boosts ↗", "By Skadoucher"),
    ("/artwork/", "library", "Artwork", "Covers & posters"),
]
music += '<div class="wrap film-shortcut">'+anchor("/videos/","Explore all music videos →","text-link","youtube")+'</div>'
music += '<div class="wrap catalog-links" role="group" aria-label="Explore music">'
for url, glyph, title, caption in shortcuts:
    external = ' target="_blank" rel="noopener noreferrer"' if url == boost else ""
    music += f'<a class="btn ghost" href="{h(url)}"{external}>{icon(glyph)}<span>{h(title)}<small>{h(caption)}</small></span></a>'
music += '</div>'
music += f'''<section class="wrap">{filters}<div class="results"><span role="status" id="count">{len(cat)} tracks</span>
<button class="more" id="reset-music" type="reset" form="filters" hidden>Reset filters</button>
{anchor("/usage/","Using the music","more")}</div>
<div id="catalog" class="records five">{"".join(card(t,True) for t in catalogue)}</div>
<div id="empty" hidden><h2>No tracks found</h2><p>Try a different title, lyric, genre or format.</p></div>
<p class="fine method">Dates follow the first YouTube upload in Pakistan time. Popularity uses the archived YouTube view count across versions. Quality uses the highest audio bitrate for each title. The 4K label comes from the original upload.</p></section>'''
page("/music/","Music catalog","Search every XALPHYN track on SBW by genre, audio quality or release date. Listen, download or watch on YouTube, Instagram and Threads.",music,
    {"@type":"ItemList","name":"SynthBeatsWaves music catalog","itemListElement":[{"@type":"ListItem","position":i+1,"url":prod+tlink(t),"name":t["title"]} for i,t in enumerate(catalogue)]},
    first=tracks[0]["id"])

editions_in_order = [e for t in cat for e in t["editions"]]
targets={e["title"]:tlink(t)+"#v-"+vid(e) for t in cat for e in t["editions"]}
targets.update({p["name"]:"/community/"+p["slug"]+"/" for p in people})
pattern=re.compile(r"(?<!\w)("+"|".join(re.escape(k) for k in sorted(targets,key=len,reverse=True))+r")(?!\w)")
def note(e):
    seen={e["title"]}
    def connect(m):
        if m[0] in seen:
            return m[0]
        seen.add(m[0])
        return anchor(targets[m[0]],m[0])
    return pattern.sub(connect,h(notes[vid(e)]))

def words(key):
    if key not in lyrics:
        return ""
    sheet=lyrics[key]
    sections=[]
    for block in sheet["text"].split("\n\n"):
        lines=block.splitlines()
        head=""
        if lines and lines[0].startswith("[") and lines[0].endswith("]"):
            head='<strong>'+h(lines.pop(0)[1:-1])+'</strong>'
        sections.append('<div>'+head+h("\n".join(lines))+'</div>')
    return f"""<details class="lyric-sheet" id="lyrics-{key}">
    <summary>Lyrics <small>{h(sheet['label'])}</small></summary>
    <div class="verse" lang="{sheet['lang']}">{''.join(sections)}</div></details>"""

def edition(e):
    key = vid(e)
    audio = info[key]
    ext = audio["ext"]
    url = "/audio/" + key + "." + ext
    video = " · "+e["quality"] if e["quality"] else ""
    links = "".join(anchor(e[k.lower()],k,"social",k.lower()) for k in ["YouTube","Instagram","Threads"])
    credit = f'“{e["title"]}” by XALPHYN · Presented by SynthBeatsWaves. {e["youtube"]}'
    art = f'<a class="mini" href="/artwork/#poster-{key}">{img(square(e),e["title"]+" cover")}</a>'
    return f'''<article class="edition" id="v-{key}"><div class="ed-title">
    {art}<div class="ed-info"><h3>{h(e["title"])}</h3><p>{h(e.get("genre", ""))} · {duration(audio["duration"])} · {h(audio["quality"])}</p></div>
    <div class="actions">{play(e,"btn primary ed-play","Play")}
    <a class="btn ghost" href="{url}" download="{h("XALPHYN - "+e["title"]+"."+ext)}">{icon("download")}Download {ext.upper()}</a></div></div>
    <p class="listen-note">{note(e)}</p>{words(key)}
    <div class="facts">{anchor(e["detail"],"Recording & videos →")}{anchor(square(e),"View square cover")}{anchor("/artwork/#reel-"+key,"Original poster") if poster(e) else ""}{anchor("/wiki/#release-"+key,"Find on timeline")}</div>
    <p class="fine">YouTube · {stamp(e)} · {duration(e["duration"])}{video} · {e["views"]:,} views (snapshot)</p>
    <div class="social-row">{links}{anchor("/app/?track="+key,"Open in player","social","disc")}<button class="social" data-credit="{h(credit)}">{icon("copy")}<span>Copy credit</span></button></div>
    </article>'''

def related(t):
    found = {a["title"]:"/articles/"+a["slug"]+"/" for a in stories if
        t["title"] in " ".join(p for section in a["sections"] for p in section["paragraphs"])}
    return '<div class="sources"><h2>In the SBW Wiki</h2>'+''.join(anchor(url,k) for k,url in found.items())+anchor("/artwork/","Browse the artwork")+anchor("/wiki/","Full index →")+anchor("/videos/","Music videos")+anchor("https://xalphyn.netlify.app/articles/xalphyn/#8-discography","XALPHYN discography ↗")+anchor("https://xalphyn.netlify.app/map/?node=sbw-music-"+t["slug"],"Explore the links on XALPHYN ↗")+'</div>'

for i,t in enumerate(catalogue):
    slug, editions = t["slug"], t["editions"]
    img_url = square(editions[0])
    others = sorted((x for x in catalogue if x!=t),key=lambda x: (x["genre"]!=t["genre"],abs(catalogue.index(x)-i)))[:4]
    extra = '<p>Video by <a href="/community/metsuvr/">MetsuVR</a>. First uploaded July 17, 2026 and announced for July 18.</p>' if slug=="dreamy-souls" else ""
    content = f'''<div class="wrap detail-top"><div class="crumb"><a href="/music/">Music</a> / {h(t["title"])}</div>
    <div class="feature"><div class="cover">{img(img_url,"Cover art for "+t["title"],"",False)}</div><div>
    {kicker(t["genre"])}<h1>{h(t["title"])}</h1><div class="credits">{anchor("/community/xalphyn/","XALPHYN")} <span>·</span> Presented by {anchor("/about/","SynthBeatsWaves")}</div>
    <p>{h(t["description"])}</p>{extra}<div class="actions">{play(editions[0],"btn primary ed-play","Play track")}{anchor("#listen","Versions & downloads","btn ghost","download")}{anchor("#lyrics-"+vid(editions[0]),"Lyrics","btn ghost","book") if vid(editions[0]) in lyrics else ""}</div>
    </div></div></div>
    <section class="wrap block" id="listen">{heading("Listen & download")}
    {"".join(edition(e) for e in editions)}
    <div class="notice"><h3>For creators</h3><p>Use the downloadable audio royalty-free in your content. Keep the artist credit with XALPHYN and leave the music out of Content ID. The permission covers audio only. {anchor("/usage/","Read the usage policy")}</p>
    <p class="fine">These recordings were created with AI and published as videos on SBW’s social channels. Dates use Pakistan time.</p></div>{related(t)}</section>
    <section class="wrap block">{heading("More to explore","All music","/music/")}{cards(others)}</section>'''
    schema = {"@type":"MusicRecording","name":t["title"],"genre":list(dict.fromkeys(genre(t,e) for e in editions)),"url":prod+tlink(t),"description":t["description"],
              "byArtist":artist,"publisher":org,"image":prod+img_url,"datePublished":editions[0]["archiveDate"],
              "duration":"PT"+str(round(info[vid(editions[0])]["duration"]))+"S",
              "subjectOf":[{"@type":"WebPage","name":e["title"]+" · Recording & videos","url":prod+e["detail"]} for e in editions],
              "audio":[{"@type":"AudioObject","name":e["title"],"image":prod+square(e),"contentUrl":prod+"/audio/"+vid(e)+"."+info[vid(e)]["ext"],
                         "duration":"PT"+str(round(info[vid(e)]["duration"]))+"S","uploadDate":e["archiveDate"]} for e in editions]}
    page(tlink(t),t["title"]+" by XALPHYN",t["description"],content,schema,img_url,vid(editions[0]))


# Stable URLs for the recordings independent of the video hosts.
chronology=sorted(((t,e) for t in cat for e in t["editions"]),key=lambda row:row[1]["archiveDate"])
xhub=artist["url"]
discography=xhub+"articles/xalphyn/#8-discography"
films=[]
for pos,(title,cut) in enumerate(chronology):
    ident=vid(cut)
    path=cut["detail"]
    sound=info[ident]
    label=cut["title"]
    master=tlink(title)
    track=next(x for x in tracks if x["id"]==ident)
    scenes="".join(anchor(cut[channel.lower()],channel+" ↗","social",channel.lower()) for channel in ("YouTube","Instagram","Threads"))
    alt=next((other for other in title["editions"] if other!=cut),None)
    neighbor=""
    for step,direction in [(-1,"Previous"),(1,"Next")]:
        if 0<=pos+step<len(chronology):
            _,n=chronology[pos+step]
            neighbor+=f'<a href="{n["detail"]}"><small>{direction} upload · {stamp(n)}</small><b>{h(n["title"])} →</b></a>'
    extra=""
    if alt:
        delta=round(sound["duration"])-round(info[vid(alt)]["duration"])
        sense=("the same length of time as" if not delta else f'{abs(delta)} second{"s" if abs(delta)!=1 else ""} {"longer" if delta>0 else "shorter"} than')
        extra=f'<h2>Compare the recordings</h2><p>This edition runs for {sense} {anchor(alt["detail"],alt["title"])}. {anchor(master+"#listen","Listen to both versions")} on the title page.</p>'
    if title["slug"]=="dreamy-souls":
        extra='<h2>Video collaboration</h2><p><a href="/community/metsuvr/">MetsuVR</a> filmed the VRChat worlds in this video. <a href="/articles/dreamy-souls-video/">Read the production story</a> and the distinction between the first upload and the public announcement.</p>'
    detail=f"""<div class="wrap detail-top"><div class="crumb"><a href="/music/">Music</a> / <a href="{master}">{h(title["title"])}</a> / Recording {title["editions"].index(cut)+1}</div>
    <div class="feature film-feature"><div class="cover">{img(square(cut),label+' sleeve','',False)}</div>
    <div>{kicker(f'Video archive · {pos+1:02d} / {len(chronology)}')}<h1>{h(label)}</h1>
    <div class="credits">{anchor('/community/xalphyn/','XALPHYN')} · Presented by {anchor('/about/',brand)}</div>
    <p>{h(cut['genre'])} · {duration(sound['duration'])} · {h(sound['quality'])}</p>
    <div class="actions">{play(cut,'btn primary ed-play','Play audio')}{anchor('/app/?track='+ident,'Open player','btn ghost','disc')}</div>
    <h2>Watch the video</h2><div class="social-row">{scenes}</div></div></div></div>
    <section class="wrap film-info"><div><div class="minor">Listening notes</div><p>{note(cut)}</p>{extra}
    <div class="facts">{anchor(master+'#v-'+ident,'Downloads & credits')}{anchor(master+'#lyrics-'+ident,'Lyrics') if ident in lyrics else ''}{anchor('/usage/','Music usage')}{anchor('/artwork/#poster-'+ident,'Sleeve')}{anchor('/artwork/#reel-'+ident,'Vertical poster') if poster(cut) else ''}</div></div>
    <div><div class="minor">First YouTube upload</div><h2><time datetime="{cut['archiveDate']}">{stamp(cut)}</time></h2>
    <p>Pakistan time · Video {duration(cut['duration'])} {h(cut.get('quality') or '')}</p><p>The three posts share this recording. The archive uses the first YouTube date, even where a social post appeared later.</p>
    {anchor('/wiki/#release-'+ident,'Find on the release timeline →','text-link')}</div></section>
    <div class="wrap">{related(title)}</div><div class="wrap film-nav">{neighbor}{anchor('/videos/','All 27 videos →')}</div>"""
    summary=f"{label} by XALPHYN. {notes[ident].split('. ')[0].rstrip('.')}. Watch on YouTube, Instagram or Threads."
    schema={"@type":"MusicRecording","@id":prod+path+"#recording","url":prod+path,"name":label,"description":notes[ident],
        "genre":cut["genre"],"byArtist":artist,"publisher":org,"datePublished":cut["archiveDate"],"image":prod+square(cut),
        "duration":f'PT{round(sound["duration"])}S',"mainEntityOfPage":prod+path,
        "audio":{"@type":"AudioObject","contentUrl":prod+track["file"],"duration":f'PT{round(sound["duration"])}S'},
        "video":{"@type":"VideoObject","name":label+" by XALPHYN","description":notes[ident],"url":cut["youtube"],
        "thumbnailUrl":prod+square(cut),"uploadDate":cut["archiveDate"],"duration":f'PT{round(cut["duration"])}S',
        "sameAs":[cut["instagram"],cut["threads"]]}}
    page(path,label+" · Recording & videos",summary,detail,schema,square(cut),ident)
    films.append(dict(id=ident,title=label,genre=cut["genre"],date=cut["archiveDate"],artist=artist['url'],url=prod+path,
        group=prod+master,duration=track['length'],notes=notes[ident],videos={net:cut[net] for net in ('youtube','instagram','threads')}))

video_intro=intro("Music videos","Video archive","27 recordings, each with three places to watch. Choose a sleeve for the story behind the recording or open a post directly.")
wall=''
for i,(title,cut) in enumerate(chronology,1):
    links="".join(anchor(cut[k.lower()],k,"",k.lower()) for k in ("YouTube","Instagram","Threads"))
    wall+=f"""<article data-filter="{h(cut['title']+' '+cut['archiveDate']+' '+cut['genre'])}"><a href="{cut['detail']}">
    <div class="film-art">{img(square(cut))}<span>{i:02d} / {len(chronology)}</span></div><h2>{h(cut['title'])}</h2></a>
    <div class="film-stamp"><time datetime="{cut['archiveDate']}">{stamp(cut)}</time> · {duration(cut['duration'])}{play(cut)}</div>
    <div class="film-links">{links}</div></article>"""
page("/videos/","Music videos","Browse all 27 recordings by XALPHYN with direct posts on YouTube, Instagram and Threads.",
    video_intro+f"""<div class="wrap wiki-tools" id="film-tools" hidden><label class="search">{icon('search')}<input id="find-film" type="search" placeholder="Title, genre or year" aria-label="Find a video"></label><span id="film-count" role="status"></span></div>
    <div class="wrap film-wall">{wall}</div><div class="wrap invite">{anchor('/wiki/#timeline','Release timeline')}{anchor(xhub+'articles/three-channels/','How the three channels work ↗')}</div>""",
    {"@type":"CollectionPage","name":"Music videos","url":prod+"/videos/","publisher":org,"mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","name":f['title'],"url":f['url'],"position":i} for i,f in enumerate(films,1)]}})

# Editorial cross-links are resolved at build time so every article works without JavaScript.
references = {t["title"]:tlink(t) for t in cat}
references.update({e["title"]:tlink(t)+"#v-"+vid(e) for t in cat for e in t["editions"][1:]})
references.update({"bass-boost playlist":boost,"SBW Wiki":"/wiki/","poster gallery":"/artwork/","usage policy":"/usage/","music catalog":"/music/","video archive":"/videos/","community profiles":"/community/","XALPHYN":"/community/xalphyn/","Skadoucher Bass Boosts":"/community/skadoucher-bass-boosts/","MetsuVR":"/community/metsuvr/","SynthBeatsWaves":"/about/"})
matcher = re.compile(r'(?<!\w)('+"|".join(re.escape(k) for k in sorted(references,key=len,reverse=True))+r')(?!\w)')

# Editorial listening notes point at the precise edition discussed in a section.
listening = {
    "the-neon-series":{0:"Neon Dreams",1:"Neon Pulse 2",2:"Neon Hearts"},
    "memory-reboot-editions":{0:"Memory Reboot",1:"Memory Reboot 2"},
    "voices-and-versions":{0:"Beat The Odds 2",1:"Infinity Drive",2:"Galactic Dreams"},
    "september-languages":{0:"Noche Salvaje",1:"Bajo La Luna 2",2:"Cara Dura!"},
    "from-poster-to-sleeve":{0:"Dreamy Souls",1:"Midnight Journey 2",2:"Rise of Tron"},
    "crediting-the-edit":{0:"Beat The Odds 2",1:"OASIS"},
    "xalphyn":{1:"Neon Dreams",3:"Neon HeartBeat Fade"},
    "metsuvr":{2:"Dreamy Souls"},
    "what-is-synthbeatswaves":{0:"Neon Dreams"},
    "xalphyn-and-the-first-upload":{0:"Neon Dreams",3:"Neon Dreams 2"},
    "from-visualizers-to-cinematic-videos":{1:"Rise of Tron",2:"Dreamy Souls"},
    "first-summer":{0:"Neon Dreams 2",1:"Memory Reboot",2:"Infinity Drive",3:"Neon Pulse 2"},
    "september-experiments":{0:"Neon Pulse 2",1:"Midnight Journey",2:"Bajo La Luna",3:"Galactic Dreams"},
    "four-cinematic-releases":{0:"Rise of Tron",1:"TRONVERSE",2:"Neon Hearts",3:"OASIS"},
    "originals-and-alternates":{1:"Beat The Odds 2",2:"Dreamy Souls"},
    "dreamy-souls-video":{0:"Dreamy Souls"},
    "the-bass-boost-playlist":{2:"Beat The Odds 2"},
    "about":{0:"Neon Dreams",4:"OASIS",5:"Dreamy Souls"}
}
def sample(name):
    if not name:
        return ""
    t,e=next((t,e) for t in cat for e in t["editions"] if e["title"]==name)
    target=e["detail"]
    return f"""<div class="sample"><a href="{target}">{img(square(e))}
        <span><b>{h(name)}</b><small>XALPHYN · {stamp(e)}</small></span></a>
        {play(e,"round")}{anchor(e["youtube"],"Video","text-link","youtube")}</div>"""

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
        linked = {path}
        title = h(s["heading"].replace(" | "," · "))
        toc += f'<a href="#part-{n+1}">{title}</a>'
        ps = "".join("<p>"+matcher.sub(cite,h(p))+"</p>" for p in s["paragraphs"])
        if s.get("posts"):
            ps += '<div class="actions">' + ''.join(anchor(p['url'],p['label']+' ↗','btn ghost') for p in s['posts']) + '</div>'
        clip = sample(listening.get(obj.get("slug","about"),{}).get(n))
        sections += f'<section id="part-{n+1}"><h2>{title}</h2>{ps}{clip}</section>'
    if obj in people:
        related_stories=[story for story in stories if obj["name"] in " ".join(" ".join(part["paragraphs"]) for part in story["sections"])]
        listed={ref["url"] for ref in obj["links"]}
        for story in related_stories:
            url="/articles/"+story["slug"]+"/"
            if url not in listed:
                links+=anchor(url,story["title"])
    links += anchor("/wiki/","Browse the SBW Wiki →")
    focus={
        "2027-a-quieter-chapter":("plans-2027","The Silent Era"),
        "xalphyn-and-the-first-upload":("digital-identity","How the public identity began"),
        "what-is-synthbeatswaves":("synthbeatswaves","The founder’s account of SBW"),
        "dreamy-souls-video":("three-channels","The three video channels"),
        "crediting-the-edit":("credits","Artist and publisher credits"),
        "the-bass-boost-playlist":("credits","Credit and attribution"),
        "from-visualizers-to-cinematic-videos":("timeline","The project timeline"),
        "originals-and-alternates":("ai-and-distribution","How the catalogue was produced"),
        "from-poster-to-sleeve":("avatar","The artist’s visual identity"),
        "xalphyn":("person-behind-xalphyn","The person behind the name"),
        "about":("a-side-project","Where SBW fits in"),
    }
    slug,label=focus.get(obj.get("slug","about"),("artist","XALPHYN as an artist"))
    links+=anchor(xhub+"articles/"+slug+"/",label+" ↗")
    links+=anchor(xhub+"book/#chapter-6","SBW in the XALPHYN book ↗")
    links+=anchor(xhub+"map/?node=sbw-"+path.strip("/").replace("/","-"),"Connections on the XALPHYN wiki map ↗")
    return f'''<div class="wrap essay"><aside><span class="minor">On this page</span>{toc}</aside>
    <article><div class="reading"></div>{sections}<div class="sources"><h2>Related links</h2>{links}</div></article></div>'''

def banner(image):
    return '<div class="wrap banner">'+img(image,"","",False)+'</div>'

page("/community/","Community","Meet XALPHYN, MetsuVR and Skadoucher Bass Boosts.",intro("Behind the music","Community",
    "Meet the artist who started SBW and the creators who took the tracks into VRChat and bass-boosted edits.")+
    f'''<section class="wrap">{profiles()}</section><section class="wrap block">{heading("Community projects")}
    <div class="stories"><a href="/music/dreamy-souls/">{img(primary_cover("dreamy-souls"))}<div><span class="minor">MetsuVR</span><h3>Dreamy Souls</h3><p>Watch the VRChat music video or play the original recording.</p></div></a>
    <a href="{h(people[2]["links"][-1]["url"])}" target="_blank" rel="noopener noreferrer">{img(primary_cover("neon-pulse"))}<div><span class="minor">Skadoucher Bass Boosts</span><h3>Bass-boosted edits</h3><p>Hear the selection of XALPHYN tracks that Skadoucher edited for his YouTube playlist.</p></div></a></div>
    </section><section class="wrap invite"><h2>Join the community</h2><div class="actions">{anchor(socials["Telegram"],"Telegram","btn ghost")}{join()}</div></section>''')
for i,p in enumerate(people):
    path = "/community/"+p["slug"]+"/"
    body = f'''<div class="wrap detail-top"><div class="crumb"><a href="/community/">Community</a> / {h(p["name"])}</div>
    <div class="feature bio">{img(p["photo"],p["name"]+" profile image","avatar",False)}<div>
    {kicker(p["role"])}<h1>{h(p["name"])}</h1><p>{h(p["dek"])}</p>
    <div class="actions">{anchor(p["links"][0]["url"],["Official profile","MetsuVR on YouTube","YouTube channel"][i],"btn primary")}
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

gallery = intro("Visual archive","Covers & posters","A square sleeve for each recording. The reel collection preserves the available vertical artwork. Open Instagram to view any of the 27 releases.")
gallery += '<div class="wrap actions"><a class="btn primary" href="#covers">27 square covers</a><a class="btn ghost" href="#reels">Reel posters</a><a class="btn ghost" href="/SBW-Square-Covers.zip">Get all covers ↓</a></div>'
for tall in (False, True):
    collection = "reels" if tall else "covers"
    gallery += f'<section class="wrap block" id="{collection}">'+heading("Reel posters" if tall else "Square covers")+'<div class="exhibits">'
    for t in cat:
        for e in t["editions"]:
            key=vid(e)
            src=poster(e) if tall else square(e)
            if not src:
                continue
            jump="reel-" if tall else "poster-"
            ref=("#poster-"+key) if tall else ("#reel-"+key if poster(e) else "")
            pairing=anchor(ref,"Square cover" if tall else "Reel poster","social") if ref else ""
            gallery += f"""<article id="{jump}{key}"><a class="print {'vertical' if tall else 'square'}" href="{src}" target="_blank" rel="noopener">{img(src,"Open full artwork for "+e["title"])}</a>
            <span class="minor">{stamp(e)} · {"Reel poster" if tall else "Cover art"}</span>
            <h3>{anchor(tlink(t)+"#v-"+key,e["title"])}</h3><div class="social-row">{play(e,"social","Play")}{anchor(e["instagram"],"Reel","social","instagram")}{pairing}</div></article>"""
    gallery+="</div></section>"
gallery+='<section class="wrap block"><h2>More reels on Instagram</h2><div class="social-row">'+''.join(anchor(e["instagram"],e["title"],"social","instagram") for t in cat for e in t["editions"] if not poster(e))+'</div></section>'
page("/artwork/","Covers & posters","Browse the square sleeves, original vertical posters and matching reels for XALPHYN’s recordings.",gallery)

wiki = intro("Reference","SBW Wiki","Explore the people, artwork and stories behind 17 titles and 27 recordings.")+'''<div class="wrap wiki-tools"><label class="search">'''+icon("search")+'''<input id="lookup" type="search" aria-label="Search the wiki" placeholder="Search titles, lyrics, people and stories"></label><span id="found" role="status"></span></div><div class="wrap directory">'''
wiki += directory("Tracks",{t["title"]:tlink(t) for t in sorted(cat,key=lambda x:x["title"].lower())})
wiki += '<div>'+directory("People",{p["name"]:"/community/"+p["slug"]+"/" for p in people})
wiki += directory("Articles",{a["title"]:"/articles/"+a["slug"]+"/" for a in stories})+'</div>'
wiki += directory("Lyrics",{t["title"]:t["page"]+"#lyrics-"+t["id"] for t in tracks if t["lyrics"]})
wiki += directory("Label",{"Video archive":"/videos/","XALPHYN map":xhub+"map/?node=sbw","Profile book":xhub+"book/#chapter-6","Discography":discography,"SBW Player":"/app/","Skadoucher’s bass-boost playlist":boost,"History":"/about/","Telegram":socials["Telegram"],"Poster gallery":"/artwork/","Music catalog":"/music/","Music usage & credits":"/usage/","Contact":"/contact/","XALPHYN’s website":artist["url"],"Artist profile":artist["url"]+"profile/","A quieter 2027":"/articles/2027-a-quieter-chapter/","Three video channels":artist["url"]+"articles/three-channels/"})+'</div>'
wiki += '<section class="wrap block chronology" id="timeline">'+heading("Release timeline","Music catalog","/music/")+'<p>First YouTube uploads in Pakistan time. Each row opens the corresponding recording.</p>'
for t,e in chronology:
    wiki += f"""<a id="release-{vid(e)}" data-search="{h(notes[vid(e)])} {e['archiveDate']}" href="{tlink(t)}#v-{vid(e)}">{img(square(e))}<time datetime="{e['archiveDate']}">{stamp(e)}</time><b>{h(e["title"])}</b><span>{h(genre(t,e))}</span><small>{duration(info[vid(e)]["duration"])}</small></a>"""
wiki += "</section>"
wiki += '<div class="wrap directory edition-index">'+directory("Recording guides",{f["title"]:urlparse(f["url"]).path for f in films})
wiki += directory("Archive data",{"Wiki JSON":"/wiki.json","Page list":"/llms.txt","Complete articles and recording notes":"/llms-full.txt","XALPHYN graph":xhub+"graph.json"})+'</div>' 
for item in stories+people:
    href=("/articles/" if "category" in item else "/community/")+item["slug"]+"/"
    context=" ".join([item["dek"]]+[s["heading"]+" "+" ".join(s["paragraphs"]) for s in item["sections"]])
    wiki=wiki.replace('href="'+href+'"','href="'+href+'" data-search="'+h(context)+'"')
for t in tracks:
    if t["lyrics"]:
        link=t["page"]+"#lyrics-"+t["id"]
        wiki=wiki.replace('href="'+link+'"','href="'+link+'" data-search="lyrics '+h(" ".join(t["lyrics"]["text"].split()))+'"')
page("/wiki/","SBW Wiki","An index of all SynthBeatsWaves tracks, contributors, articles and creator resources.",wiki)

contact = intro("Community channels","Contact","For collaborations, music usage questions or credit corrections, reach out on Discord or Instagram. Include the track title and a link so we can find the right version.")
contact += f'''<div class="wrap actions">{join()}{anchor(socials["Telegram"],"Telegram","btn ghost")}{anchor(socials["Instagram"],"Instagram","btn ghost","instagram")}</div>'''
contact += '<div class="wrap directory">'+directory("Music videos",{k:socials[k] for k in ["YouTube","Instagram","Threads"]})
contact += directory("Announcements",{"SBW on X":socials["X"],"Label articles":"/articles/"})
contact += directory("Other profiles",{k:socials[k] for k in ["GitHub","Audiomack","Spotify profile"]})+'</div>'
page("/contact/","Contact","Contact SynthBeatsWaves about music, credits or collaborations through the official community channels.",contact)

usage = intro("For creators","Music usage & credits","The audio downloads on SynthBeatsWaves are free to use in your own content under the label’s royalty-free usage policy.")
usage += f'''<div class="wrap terms">
    <h2>Using the audio</h2><p>Choose a version on a <a href="/music/">track page</a> and download the recording. You can use it in a video, stream or edit. Do not present the music as your own, claim ownership or register it with Content ID or a similar rights-claiming service.</p>
    <h2>Crediting collaborators</h2><p>{anchor("/articles/crediting-the-edit/","Follow a release from recording to edit")} or visit {anchor(boost,"Skadoucher’s bass-boost playlist")} to compare with the source videos.</p>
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
# Export only public editorial text, metadata and URLs. Audio and lyrics remain in the player.
from html.parser import HTMLParser
class PublicText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words=[]
        self.inside=False
        self.ignore=0
    def handle_starttag(self,tag,attrs):
        if tag=="main":self.inside=True
        if tag in ("svg","button","script","style"):self.ignore+=1
        if tag in ("p","h2","h1","h3","section","article","li","div"):self.words.append("\n")
    def handle_endtag(self,tag):
        if tag=="main":self.inside=False
        if tag in ("svg","button","script","style"):self.ignore-=1
        if tag in ("p","h2","h1","h3","li"):self.words.append("\n")
    def handle_data(self,txt):
        if self.inside and not self.ignore:self.words.append(txt)
index=["# SynthBeatsWaves","> Independent music community and label founded by XALPHYN. Dates refer to the first YouTube uploads in Pakistan time.","","- [Artist hub]("+xhub+")","- [Network]("+xhub+"graph.json)","- [Release data]("+prod+"/wiki.json)"]
long=index[:]
records=[]
for path in sorted(pages):
    source=(OUT/path.strip("/")/"index.html").read_text()
    title=html.unescape(re.search(r'<title>(.+?)</title>',source)[1].split(' | ')[0])
    index.append("- ["+title+"]("+prod+path+")")
    records.append({"url":prod+path,"title":title})
    if path.startswith(("/articles/","/community/")) or path in ("/about/","/usage/"):
        reader=PublicText()
        reader.feed(source)
        long+=["","# "+title,prod+path]+[line.strip() for line in "".join(reader.words).splitlines() if line.strip()]
for f in films:long+=["","## "+f['title'],f['url'],f['date'],f['notes'],*f['videos'].values()]
(OUT/"wiki.json").write_text(json.dumps(dict(label=org,pages=records,recordings=films),ensure_ascii=False,indent=2))
(OUT/"llms.txt").write_text("\n".join(index)+"\n")
(OUT/"llms-full.txt").write_text("\n".join(long)+"\n")
print(f"Built {len(list(OUT.rglob('index.html')))} pages including 404, {len(cat)} titles, {len(tracks)} audio files.")


# Local sleeve pack in chronological order. No recordings or unpublished source files.
from zipfile import ZipFile, ZipInfo
with ZipFile(OUT/"SBW-Square-Covers.zip","w") as bundle:
    for pos,e in enumerate(editions_in_order,1):
        path=OUT/square(e)[1:]
        bundle.writestr(ZipInfo(f'{pos:02d} - XALPHYN - {e["title"]}.webp'),path.read_bytes())

# Cache complete pages, local artwork and player assets, never bulk-download music.
shutil.copyfile(ROOT/"manifest.webmanifest",OUT/"manifest.webmanifest")
shell=sorted(pages+["/manifest.webmanifest"]+[
    "/"+file.relative_to(OUT).as_posix() for file in (OUT/"assets").rglob("*")
    if file.is_file() and file.suffix in {".css",".js",".woff",".webp",".jpg",".png",".svg"}
    and file.name!="sbw-logo.png" and file.parent.name!="covers"])
digest=hashlib.sha256((ROOT/"sw.js").read_bytes())
for url in shell:
    file=OUT/url[1:]
    if file.is_dir():
        file=file/"index.html"
    digest.update(url.encode())
    digest.update(file.read_bytes())
(OUT/"sw.js").write_text("const SHELL='sbw-shell-"+digest.hexdigest()[:16]+"';\nconst FILES="+json.dumps(shell)+";\n"+(ROOT/"sw.js").read_text())
