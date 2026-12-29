"""Optional, offline regeneration of the seek bar data. Requires ffmpeg and NumPy."""
import json
import subprocess
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
data = {}
for f in sorted((root/'audio').glob('*')):
    samples = subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','8000','-f','f32le','-'])
    x = np.frombuffer(samples,dtype='<f4')
    assert np.isfinite(x).all() and np.abs(x).max() > 0.001
    energy = np.array([np.sqrt((group**2).mean()) for group in np.array_split(x,180)])
    scale = np.percentile(energy,99)
    data[f.stem] = np.clip(np.rint(energy/scale*98),1,99).astype(int).tolist()
(root/'data'/'waveforms.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
print(f'Checked and measured {len(data)} files.')
