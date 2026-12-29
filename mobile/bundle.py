"""Assemble a private, network-independent UI and audio bundle for both native targets."""
from pathlib import Path
import shutil,json,sys
out=Path(sys.argv[1])
shutil.copytree("mobile/ui",out,dirs_exist_ok=True)
for name in ["sbw-original.webp","night-drive.webp","visualizer.js","player-192.png"]:
    shutil.copyfile("assets/"+name,out/name)
for name in ["people","squares","fonts"]:
    shutil.copytree("assets/"+name,out/name,dirs_exist_ok=True)
shutil.copytree('audio',out/'audio',dirs_exist_ok=True)
q=json.loads(Path("dist/assets/queue.js").read_text().strip()[len('window.SBW_TRACKS='):-1])
cat=json.loads(Path('data/catalog.json').read_text())
docs=json.loads(Path("data/editorial.json").read_text())
notes=json.loads(Path('data/notes.json').read_text())
for t in q:
    t["note"]=notes[t["id"]]
    e=next(e for a in cat for e in a["editions"] if e['youtube'].endswith(t['id']))
    for name in ['youtube','threads','instagram','archiveDate']: t[name]=e[name]
    t['file']=t['file'].lstrip('/')
    t['cover']=t['cover'].removeprefix('/assets/')
    assert (out/t['file']).stat().st_size==t['size']
    assert (out/t['cover']).is_file() and (out/(t['id']+'.js')).is_file()
assert len(q)==27
(out/'tracks.json').write_text(json.dumps(q))
(out/'index-data.js').write_text('const tracks='+json.dumps(q)+';const docs='+json.dumps(docs)+';')
