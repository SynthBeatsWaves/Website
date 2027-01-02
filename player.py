"""Markup shared by the installable player and the website."""
from symbols import icon
from html import escape

def library(tracks):
    rows=""
    for t in tracks:
        key,title=t["id"],escape(t["title"])
        minutes,seconds=divmod(round(t["length"]),60)
        rows+=f'''<li data-id="{key}">
        <button class="song-line" data-play="{key}" aria-label="Play {title}">
        <span class="tile"><img loading="lazy" src="{t["cover"]}" alt="">{icon("play")}</span>
        <span class="song-label"><b>{title}</b><small>{escape(t["genre"])}</small></span>
        <time>{minutes}:{seconds:02}</time></button>
        <button class="tool" data-fav="{key}" aria-label="Favorite {title}">{icon("heart")}</button>
        <button class="tool" data-save="{key}" aria-label="Save {title} offline">{icon("download")}</button>
        <button class="tool" data-info="{key}" aria-label="Options for {title}">{icon("dots")}</button></li>'''
    return f'''
<div class="wrap studio">
 <div class="player-side">
  <section class="showpiece" aria-label="Selected recording">
    <div class="sleeve-stage"><div class="vinyl"></div><img id="big-cover" alt="" src="{tracks[0]['cover']}"></div>
    <div class="spot"><div class="tag">{icon("wave")}<span id="source-label">Ready to play</span></div>
     <h2><a id="spot-title" href="{tracks[0]['page']}">{escape(tracks[0]['title'])}</a></h2>
     <a href="/community/xalphyn/">XALPHYN</a>
     <div class="actions"><button class="btn primary" data-cmd="toggle">{icon("play")}<span>Play</span></button>
       <button class="btn ghost" data-open-scene>{icon("expand")}Visualizer</button>
       <button class="btn ghost" id="spot-words" hidden>{icon("book")}Lyrics</button></div>
    </div>
  </section>
  <div class="app-state"><span id="cache-state" role="status">Checking offline library…</span><button data-install>App help</button></div>
  <div class="side-links">
    <a href="/community/">{icon("users")}Community</a><a href="/wiki/">{icon("book")}SBW Wiki</a>
    <a href="/videos/">{icon("youtube")}Videos</a><a href="/artwork/">{icon("disc")}Posters</a><a href="/articles/">{icon("list")}Articles</a>
  </div>
 </div>
 <section class="collection">
   <div class="lib-head"><h1>Library</h1><div>
    <button class="tool" data-mode="shuffle" title="Shuffle" aria-label="Shuffle" aria-pressed="false">{icon("shuffle")}</button>
    <button class="tool" data-mode="repeat" title="Repeat track" aria-label="Repeat track" aria-pressed="false">{icon("repeat")}</button>
    <button class="tool" data-cmd="queue" aria-label="View queue">{icon("list")}</button>
   </div></div>
   <label class="search">{icon("search")}<input id="find-song" type="search" placeholder="Search tracks, genres or lyrics" aria-label="Search tracks, genres or lyrics"></label>
   <div class="shelves" role="group" aria-label="Filter library">
    <button data-view="all" aria-pressed="true">All tracks</button><button data-view="lyrics">Lyrics</button><button data-view="favorites">Favorites</button><button data-view="offline">Offline</button><button data-view="recent">Recent</button>
   </div>
   <div class="library-stats"><span id="total-tracks" aria-live="polite">{len(tracks)} recordings</span>
    <button id="play-list">{icon("play")}Play all</button></div>
   <ul id="track-list">{rows}</ul>
   <p id="no-songs" hidden></p>
   <noscript>Enable JavaScript to stream and save tracks. <a href="/music/">Browse downloads</a></noscript>
 </section>
</div>
<dialog class="sheet" id="read-words" aria-labelledby="words-title">
 <form method="dialog"><button aria-label="Close lyrics" class="tool">{icon("close")}</button></form>
 <h2 id="words-title">Lyrics</h2><p id="words-meta"></p><button id="words-play" class="ed-play">{icon("play")}<span>Play</span></button><div class="verse" id="words-body"></div>
</dialog>
<dialog class="sheet" id="record-info" aria-labelledby="sheet-title">
 <form method="dialog"><button aria-label="Close track options" class="tool">{icon("close")}</button></form>
 <h2 id="sheet-title">Track</h2><p id="sheet-meta"></p>
 <button id="sheet-words" hidden>{icon("book")}Read lyrics</button>
 <a id="track-page" href="/music/">{icon("disc")}Track details &amp; videos</a>
 <button id="sheet-save">{icon("download")}<span>Save offline</span></button>
 <a id="file-link" href="{tracks[0]['file']}" download>{icon("download")}Download file</a>
 <button id="share-track">{icon("share")}Share track</button>
 <a href="/usage/">{icon("book")}Music use &amp; credits</a>
</dialog>
<dialog class="sheet" id="install-guide" aria-labelledby="install-title">
 <form method="dialog"><button class="tool" aria-label="Close app help">{icon("close")}</button></form>
 <h2 id="install-title">SBW Player</h2>
 <button id="native-install" hidden>{icon("download")}Install app</button>
 <h3>Android · Chrome</h3><p>Open the browser menu. Choose Install or Add to Home screen and follow the prompts.</p>
 <h3>iPhone · Safari</h3><p>Tap Share, then Add to Home Screen. Turn on Open as Web App if shown, then tap Add.</p>
 <h3>Listen offline</h3>
 <p>Open the installed app online first. Tap the download arrow next to a track and wait for a check mark. Your saved tracks appear under Offline. Tap a check mark to manage a saved recording.</p>
 <p>Saves and favorites stay in this browser or app on this device. Clearing site data or running low on storage can remove them. Use the three dots and Download file to keep a separate copy.</p>
</dialog>
'''
