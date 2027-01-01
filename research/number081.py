"""Compare two extracted Jobs releases on the same numeric switch. No media in logs."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import subprocess
import sys
import wave
import zipfile

import numpy as np
from indic_validation07 import evaluate, validation
from dual_eval import audio, lab

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def check(root):
    pool = list(evaluate(validation))
    native = pool[11*len(pool)//30][0]
    setup = lab/'review30'/'11-setup.wav'
    pad = np.zeros(5600, dtype='<i2')
    pcm = np.concatenate((pad, audio(setup), np.zeros(640, dtype='<i2'), audio(native), pad))
    clip = root/'case.wav'
    with wave.open(str(clip), 'wb') as w:
        w.setparams((1,2,16000,0,'NONE',''))
        w.writeframes(pcm.tobytes())
    sha = digest(clip)
    assert sha == '5428d14602f548598afb5503ce342f8b49bd2d383b01cc587593cedc4959a20d'
    outputs = {}
    current = '0.8.2' if '--jobs-082' in sys.argv else '0.8.1'
    for number, version in enumerate(('0.8.0', current, '0.8.0')):
        folder = root/str(number)
        path = Path(f'build/NoSpoil-jobs-{version}.zip')
        if version == '0.8.0':
            assert digest(path) == json.loads(Path('evidence/release-08.json').read_bytes())['packages'][path.name]
        with zipfile.ZipFile(path) as z:
            z.extractall(folder)
        for worker in ('draft', 'film_draft'):
            out = folder/(worker+'.draft.srt')
            side = out.with_suffix('.words.json')
            command = [sys.executable,folder/(worker+'.py'),clip,out,'--lang','mixed',
                       '--packs',lab,'--indic-packs',lab/'indic06']
            result = subprocess.run(command, capture_output=True, timeout=90)
            row = dict(version=version, worker=worker, package=digest(path), fixture=sha)
            if version == '0.8.0':
                assert result.returncode and not out.exists() and not side.exists()
                assert json.loads(result.stderr)['error'] == 'language_unconfirmed'
                row.update(refused=True)
            else:
                assert result.returncode == 0, result.stderr[-200:]
                meta = json.loads(side.read_bytes())
                detail = meta.get('recognition',meta)
                assert meta['draft'] and detail['review_required']
                assert 'rechecked_opening' in json.dumps(detail)
                assert meta['original_digest'] == digest(out)
                words = meta['words']
                assert [t['token'].lower().strip('.,') for t in words[:2]] == ['he','ordered']
                assert ''.join(c for t in words for c in t['token'] if c.isdigit()) == '523331'
                assert all(a['end'] <= b['start'] for a,b in zip(words,words[1:]))
                for word in words[:2]:
                    a,b = (round(word[k]*.016) for k in ('start','end'))
                    assert max(abs(pcm[a:b].astype('i4'))) > 128
                subprocess.run([folder/'nospoil.exe','inspect',out],check=True,capture_output=True)
                outputs[out] = digest(out)
                outputs[side] = digest(side)
                again = subprocess.run(command, capture_output=True, timeout=30)
                assert again.returncode
                row.update(refused=False, review=True, collision_refused=True, digits_intact=True,
                           opening_us=[[w['start'],w['end']] for w in words[:2]], parsed=True)
            assert digest(clip)==sha and all(digest(p)==d for p,d in outputs.items())
            print(json.dumps(row),flush=True)

if __name__ == '__main__':
    with TemporaryDirectory() as d:
        check(Path(d))
