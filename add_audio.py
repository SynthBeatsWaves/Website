"""Import named, locally supplied recordings into this archive. Requires ffprobe."""
import json,re,shutil,subprocess,sys,unicodedata
from pathlib import Path
from urllib.parse import urlsplit
root=Path(__file__).resolve().parent
def key(s):
 s=unicodedata.normalize('NFKD',s.casefold()).replace('ø','o')
 return re.sub('[^a-z0-9]','',s)
catalog=json.loads((root/'data/catalog.json').read_text())
by_title={key(e['title']):e for t in catalog for e in t['editions']}
index=root/'data/audio-info.json'
info=json.loads(index.read_text()) if index.exists() else {}
failed=0
for arg in sys.argv[1:]:
 p=Path(arg)
 cleaned=re.sub(r'\s*\(\d+\)$','',p.stem)
 e=by_title.get(key(cleaned))
 if not e:
  print(f'Unmatched: {p.name}');failed+=1;continue
 vid=urlsplit(e['youtube']).path.rsplit('/',1)[-1]
 try:
  output=subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)])
  body=json.loads(output); a=next(v for v in body['streams'] if v.get('codec_type')=='audio')
  codec=a['codec_name']; media=body['format']
  ext={'aac':'m4a','alac':'m4a','mp3':'mp3'}[codec]
  if ext=='m4a' and 'm4a' not in media['format_name']:raise ValueError('AAC container is not M4A')
  q=round(int(a.get('bit_rate') or media['bit_rate'])/1000)
  if any((root/'audio').glob(f'{vid}.*')):print(f'Skipped existing audio: {e["title"]}');continue
  duration=float(media['duration'])
  shutil.copyfile(p,root/'audio'/f'{vid}.{ext}')
  info[vid]={'duration':duration,'quality':f'{ext.upper()} · {q} kbps','ext':ext,'filename':p.name}
  print(f'Added: {e["title"]} ({vid}, {ext.upper()}, {duration:.2f}s)')
 except (OSError,subprocess.CalledProcessError,ValueError,KeyError,StopIteration) as err:
  print(f'Could not import {p.name}: {err}');failed+=1
index.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
wanted=[e['title'] for t in catalog for e in t['editions'] if urlsplit(e['youtube']).path.rsplit('/',1)[-1] not in info]
print(f'{len(info)}/{len(by_title)} audio editions available.')
if wanted:print('Still missing: '+'; '.join(wanted))
sys.exit(bool(failed))
