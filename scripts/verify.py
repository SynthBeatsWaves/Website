"""Smoke checks for the generated HTML. No network calls or third-party packages."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
site = root / "dist"
catalog = json.loads((root / "data/catalog.json").read_text())
info = json.loads((root / "data/audio-info.json").read_text())

class Page(HTMLParser):
    def __init__(self, doc):
        super().__init__()
        self.ids, self.links, self.files, self.tags = [], [], [], Counter()
        self.canonical, self.schema, self.in_schema = "", "", False
        self.feed(doc.read_text())
        self.close()

    def handle_starttag(self, tag, pairs):
        self.tags[tag] += 1
        attrs = dict(pairs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_schema = True
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        if tag == "meta" and attrs.get("name") in ("description","google-site-verification"):
            assert attrs.get("content")
            self.tags[attrs["name"]] += 1
        if tag == "img":
            assert "alt" in attrs
        if "download" in attrs:
            self.files.append(attrs["href"])
        for key in ("href","src"):
            if key in attrs:
                self.links.append(attrs[key])

    def handle_data(self, text):
        if self.in_schema:
            self.schema += text

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

pages = {}
for file in site.rglob("index.html"):
    path="/" + file.relative_to(site).as_posix()[:-len("index.html")]
    pages[path] = Page(file)
sitemap = {n.text for n in ElementTree.parse(site/"sitemap.xml").iterfind(".//{*}loc")}
assert sitemap == {p.canonical for u,p in pages.items() if u != "/404/"}
assert (site/"404.html").read_bytes() == (site/"404/index.html").read_bytes()
assert (site/"robots.txt").read_text().strip().endswith(pages["/"].canonical + "sitemap.xml")
downloads = set()
for url,p in pages.items():
    assert len(set(p.ids)) == len(p.ids), url
    assert urlsplit(p.canonical).path == url, url
    assert p.tags["google-site-verification"] == (url == "/"), url
    assert p.tags["h1"] == p.tags["title"] == p.tags["description"] == 1, url
    assert json.loads(p.schema)["@context"] == "https://schema.org", url
    downloads.update(p.files)
    for ref in p.links:
        resolved = urlsplit(urljoin(url,ref))
        if resolved.netloc:
            assert resolved.scheme == "https", ref
            continue
        path = resolved.path
        if path.endswith("/"):
            assert path in pages,(url,ref)
            assert not resolved.fragment or resolved.fragment in pages[path].ids,(url,ref)
        else:
            assert (site/path.lstrip("/")).is_file(),(url,ref)

expected = set()
for t in catalog:
    p=pages["/music/"+t["slug"]+"/"]
    schema=json.loads(p.schema)
    assert schema["byArtist"]["name"]=="XALPHYN" and schema["publisher"]["name"]=="SynthBeatsWaves"
    for e in t["editions"]:
        key=e["youtube"].rsplit("/",1)[1]
        filename=key+"."+info[key]["ext"]
        audio="/audio/"+filename
        assert audio in p.files
        assert all(e[k] in p.links for k in ("youtube","instagram","threads"))
        assert (root/"audio"/filename).read_bytes() == (site/"audio"/filename).read_bytes(), filename
        expected.add(audio)
assert downloads == expected
assert len(sitemap)+1==len(pages)
queue=json.loads((site/"assets/queue.js").read_text().strip()[len("window.SBW_TRACKS="):-1])
assert {item["file"] for item in queue} == expected
assert len(queue) == len(expected)
assert not (site / "layout-check.html").exists()
print(f"Passed {len(pages)} page checks, {len(sitemap)} sitemap URLs, {len(expected)} unchanged downloads and {sum(len(p.links) for p in pages.values())} references.")

telegram = "https://t.me/synthbeatswaves"
threads = "https://www.threads.com/share/D3oPVTjIH"
assert all(telegram in p.links for p in pages.values())
assert all(pages[path].links.count(telegram)>=2 for path in ("/wiki/", "/contact/", "/community/"))
assert threads in pages["/music/dreamy-souls/"].links and threads in pages["/articles/dreamy-souls-video/"].links
assert len(set(link for link in pages["/artwork/"].links if link.startswith("/assets/posters/")))==21
for t in catalog:
    for e in t["editions"]:
        key=e["youtube"].rsplit("/",1)[1]
        for route in ("/wiki/","/artwork/"):
            assert "/music/"+t["slug"]+"/#v-"+key in pages[route].links
print("Verified Telegram links, Dreamy Souls on Threads, 21 posters and 27 edition links in the gallery and timeline.")

logo = "/assets/sbw-original.webp"
assert (site / logo[1:]).read_bytes() == (root / logo[1:]).read_bytes()
for url,p in pages.items():
    assert {"sbw-intro","intro-replay"} <= set(p.ids),url
    assert logo in p.links,url
assert json.loads(pages["/"].schema)["logo"].endswith(logo)
print("Checked original logo, preloader and replay control on every page.")

# Verify app entry points, icon sizes and the offline manifest against this exact build.
import struct
manifest = json.loads((site/"manifest.webmanifest").read_text())
assert manifest["start_url"] == "/app/" and manifest["display"] == "standalone"
assert manifest["scope"] == "/" and all("/app/" in p.links for p in pages.values())
for icon in manifest["icons"] + [{"src":"/assets/player-180.png", "sizes":"180x180"}]:
    dimensions = struct.unpack(">II", (site/icon["src"][1:]).read_bytes()[16:24])
    assert dimensions == tuple(map(int, icon["sizes"].split("x")))
worker = (site/"sw.js").read_text()
assert worker.endswith((root/"sw.js").read_text())
paths = json.loads(worker.splitlines()[1][len("const FILES="):-1])
assert len(set(paths)) == len(paths)
assert set(pages)-{"/404/"} <= set(paths)
assert not any(path.startswith("/audio/") for path in paths)
assert {"/assets/player.css", "/assets/site.js", "/assets/player.js", "/assets/queue.js",
        "/assets/visualizer.js", "/manifest.webmanifest"} <= set(paths)
for item in queue:
    assert "/app/?track="+item["id"] in pages[item["page"]].links
    assert item["size"] == (site/item["file"][1:]).stat().st_size
    assert item["cover"] in paths
print(f"Checked player links, installation icons and {len(paths)} offline resources. Music requires an explicit save.")

playlist="https://youtube.com/playlist?list=PLUBSz3vPIh8X0Tmosxzqx1dnqTEYOIvEv&si=QjfHrHmsOKWYn87u"
assert {ref for page in pages.values() for ref in page.links if 'playlist?list=' in ref}=={playlist}
assert all(playlist in pages[page].links for page in ('/community/skadoucher-bass-boosts/', '/community/', '/articles/the-bass-boost-playlist/', '/wiki/', '/music/'))
notes=json.loads((root/'data/notes.json').read_text())
assert set(notes)=={t['id'] for t in queue}
assert len({t["cover"] for t in queue})==27
unique=set()
for t in queue:
    assert t['cover'] == '/assets/squares/'+t['id']+'.webp'
    data=(site/t['cover'][1:]).read_bytes()
    unique.add(data)
    assert data[12:16]==b'VP8 ' and data[26:28]==data[28:30] and int.from_bytes(data[26:28],"little")>=600
    assert t["cover"] in pages["/artwork/"].links
    assert 'release-'+t['id'] in pages['/wiki/'].ids
assert len(unique)==27
print('Verified 27 unique square covers, edition notes, timeline anchors and the Skadoucher playlist.')
from zipfile import ZipFile
with ZipFile(site/"SBW-Square-Covers.zip") as covers:
    assert len(covers.namelist())==27 and {covers.read(n) for n in covers.namelist()}==unique

sheets=json.loads((root/"data/lyrics.json").read_text())
assert set(sheets)=={t["id"] for t in queue if t.get("lyrics")}
for item in queue:
    key=item["id"]
    target="lyrics-"+key
    assert (target in pages[item["page"]].ids)==(key in sheets)
    assert (item["page"]+"#"+target in pages["/wiki/"].links)==(key in sheets)
    if key in sheets:
        sheet=item["lyrics"]
        assert sheet["text"].strip()==sheets[key]["text"] and sheet["text"]
        assert sheet["source"]=="release" or "unverified" in sheet["label"]
        assert not any(s in sheet["text"] for s in ("━━","http","#XALPHYN","OFFICIAL LYRICS"))
for name in ("sheet-words","spot-words","read-words","words-title","words-meta","words-body"):
    assert name in pages["/app/"].ids
print(f"Checked {len(sheets)} lyric sheets, player data and edition-specific wiki links.")

# Every published version has three distinct destinations. Reposts keep the original date.
for network in ('youtube','instagram','threads'):
    videos = [e[network] for title in catalog for e in title['editions']]
    assert len(videos) == len(set(videos)) == 27 and all(v.startswith('https://') for v in videos), network
year_page = pages['/articles/2027-a-quieter-chapter/'].links
updates = json.loads((root/'data/editorial.json').read_text())['articles']
year = next(item for item in updates if item['slug']=='2027-a-quieter-chapter')
posts = [post for section in year['sections'] for post in section.get('posts',[])]
assert len(posts)==4 and all(post['url'] in year_page for post in posts)
assert 'https://xalphyn.netlify.app/articles/plans-2027/' in year_page
assert 'https://xalphyn.netlify.app/profile/' in pages['/community/xalphyn/'].links
print('Checked 81 video destinations and the linked 2027 announcement pages.')

# Release pages, the app and the public data must agree on the exact edition.
export=json.loads((site/'wiki.json').read_text())
assert {row['url'] for row in export['pages']}==sitemap
assert len(export['recordings'])==len(queue)
assert len({row['url'] for row in export['recordings']})==len(queue)
assert export['label']['founder']['@id']=='https://xalphyn.netlify.app/profile/#artist'
assert '/assets/people/xalphyn.webp' in pages['/community/xalphyn/'].links
assert all('/assets/people/xalphyn.jpg' not in p.links for p in pages.values())
assert all('scene-mode' in p.ids for p in pages.values())
for rec in export['recordings']:
    item=next(t for t in queue if t['id']==rec['id'])
    route=item['detail']
    assert urlsplit(rec['url']).path==route
    for source in (item['page'],'/videos/','/wiki/'):
        assert route in pages[source].links,(route,source)
    assert set(rec['videos'].values())<=set(pages[route].links)
    assert '/app/?track='+item['id'] in pages[route].links
    assert item['page']+'#v-'+item['id'] in pages[route].links
    record=json.loads(pages[route].schema)
    assert record['byArtist']['@id']==export['label']['founder']['@id']
    assert record['audio']['contentUrl'].endswith(item['file'])
    assert record['video']['url']==rec['videos']['youtube']
    assert rec['notes'] in (site/'llms-full.txt').read_text()
print('Verified the video archive, recording pages, offline shell and artist links.')
