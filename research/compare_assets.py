from packs import *
import zipfile,io
def wheel(spec):
    name,ver=spec.split('==')
    meta=requests.get(f'https://pypi.org/pypi/{name}/{ver}/json',timeout=30).json()
    for entry in meta['urls']:
        f=entry['filename']
        if f.endswith('py3-none-any.whl') or ('win_amd64' in f and ('cp313-cp313-' in f or 'abi3' in f or 'py3-none' in f)):
            r=requests.get(entry['url'],timeout=240)
            assert hashlib.sha256(r.content).hexdigest()==entry['digests']['sha256']
            zipfile.ZipFile(io.BytesIO(r.content)).extractall(lab/'wheels')
            print(f,entry['digests']['sha256'],flush=True);return
    print('missing',spec,flush=True)
def vad():
    m=json.loads((lab/'asr/tinyasr/models.json').read_text())['silero_vad']
    data=requests.get(m['url'],timeout=60).content
    assert hashlib.sha256(data).hexdigest()=='4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'
    (lab/'vad.gz').write_bytes(data)
def faster():
    name='Systran/faster-whisper-tiny'
    rev='d90ca5fe260221311c53c58e660288d3deb8d356'
    for file,oid in [('config.json','3baa18e2b321a2f489614607852a729fcd516480'),('tokenizer.json','7818adb6de9fa3064d3ff81226fdd675be1f6344'),('vocabulary.txt','c9074644d9d1205686f16d411564729461324b75')]:
        b=requests.get(f'https://huggingface.co/{name}/resolve/{rev}/{file}',timeout=120).content
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==oid
        (lab/file).write_bytes(b)
    fetch((name,rev,'model.bin','dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1'))
with cf.ThreadPoolExecutor(5) as pool:
    jobs=[pool.submit(vad),pool.submit(faster),pool.submit(fetch,('ggerganov/whisper.cpp','5359861c739e955e79d9a303bcbc70fb988958b1','ggml-tiny.bin','be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21'))]
    jobs.extend(pool.submit(wheel,x) for x in ['espeakng-loader==0.2.4','faster-whisper==1.2.1','ctranslate2==4.6.2','pywhispercpp==1.4.1'])
    for j in cf.as_completed(jobs):
        if j.exception():print(type(j.exception()),str(j.exception())[:120],flush=True)
