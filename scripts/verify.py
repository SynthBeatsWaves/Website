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
