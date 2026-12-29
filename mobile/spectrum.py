"""Generate compact, time-aligned spectrum frames from the local master files."""
import json,subprocess,base64,numpy as np
from pathlib import Path
for f in Path('audio').glob('*'):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-'])
    signal=np.frombuffer(raw,dtype='<f4')
    frames=np.lib.stride_tricks.sliding_window_view(signal,1024)[::1000]
    spec=np.abs(np.fft.rfft(frames*np.hanning(1024),axis=1))
    cut=np.unique(np.geomspace(2,509,35).round().astype(int))
    bands=np.stack([spec[:,a:b].max(axis=1) for a,b in zip(cut,cut[1:])],axis=1)
    out=np.clip(255+82*np.log10(1e-6+bands/np.maximum(.05,np.percentile(bands,99,axis=0))),0,255).astype('uint8')
    Path('mobile/ui/'+f.stem+'.js').write_text("spectrum('"+f.stem+"',"+str(out.shape[1])+",'"+base64.b64encode(out.tobytes()).decode()+"')\n")
