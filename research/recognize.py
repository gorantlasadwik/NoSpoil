"""Independent word-synced baseline with preinstalled Vosk and a local model."""
import vosk, json, subprocess, imageio_ffmpeg as ff
from pathlib import Path
here=Path(__file__).resolve().parent
m=vosk.Model(str(Path.home()/'.vosk_models/vosk-model-en-us-0.22'))
results={}
for scene in ('new','known'):
    rec=vosk.KaldiRecognizer(m,16000)
    rec.SetWords(True)
    pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(here/'lab'/(scene+'.wav')),'-ar','16000','-f','s16le','-'])
    words=[]
    for i in range(0,len(pcm),8000):
        if rec.AcceptWaveform(pcm[i:i+8000]):words+=json.loads(rec.Result()).get('result',[])
    words+=json.loads(rec.FinalResult()).get('result',[])
    results[scene]=words
(here/'vosk.json').write_text(json.dumps(results,indent=2))
