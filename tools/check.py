"""Release CLI smoke tests and B01 text timing. Standard Python + psutil."""
from pathlib import Path
import tempfile,subprocess as sp,json,time,statistics,psutil,platform,hashlib,os
exe=Path('target/release/nospoil.exe').absolute()
fixtures=Path('fixtures').absolute()
def run(*a,rc=0):
    r=sp.run([exe,*a],capture_output=True)
    assert r.returncode==rc,(a,r.returncode,r.stderr)
    assert b'PRIVATE_61023' not in r.stderr+r.stdout and b'probe.srt' not in r.stderr+r.stdout
    return r.stdout.decode()
def stamp(ms):return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    src=root/'చెల్లి.srt'
    src.write_bytes((fixtures/'witness.srt').read_bytes())
    project=root/'a.json';out=root/'export.srt'
    original=src.read_bytes()
    run('project',src,project,'fixture-v1','en','1:4:15100000')
    run('validate',src,project)
    run('export',src,project,out)
    assert out.read_bytes()==(fixtures/'expected.srt').read_bytes()
    run('export',src,project,out,rc=1)
    run('original',src,src,rc=1)
    assert src.read_bytes()==original
    src.write_bytes(original.replace(b'sister',b'PRIVATE_61023'))
    run('inspect',src)
    run('export',src,project,root/'stale.srt',rc=1)
    run('export',src,project,root/'missing/out.srt',rc=1)
    assert not list(root.glob('*.part'))
    src.write_bytes(original)
    run('original',src,root/'missing/out.srt',rc=1)
    run('batch',root,'plan');run('batch',root,'run')
    assert 'identical' in run('batch',root,'resume')
    (root/'.nospoil-cancel').touch();start=time.perf_counter();run('batch',root,'run',rc=3)
    cancel=(time.perf_counter()-start)*1000
    print('T01 T09 T11 CLI checks passed, PF06 pre-cancel exit ms',cancel)
    f=root/'probe.srt'
    f.write_bytes(''.join(f'{i+1}\n{stamp(i*3000)} --> {stamp(i*3000+2500)}\nThe only witness was my sister.\n\n' for i in range(5000)).encode())
    rows=[]
    for i in range(35):
        start=time.perf_counter()
        p=psutil.Popen([str(exe),'bench',str(f)],stdout=sp.PIPE)
        peak=0
        while p.poll() is None:
            try:peak=max(peak,p.memory_info().rss)
            except psutil.NoSuchProcess:break
            time.sleep(.001)
        row=json.loads(p.stdout.read());row.update(wall_ms=(time.perf_counter()-start)*1000,rss_sampled=peak)
        rows.append(row)
    warm=[r['total_us']/1000 for r in rows[5:]]
    report=dict(binary_bytes=exe.stat().st_size,exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),host=platform.platform(),command='python tools/check.py',precancel_ms=cancel,median_ms=statistics.median(warm),p95_ms=sorted(warm)[28],variance_ms2=statistics.variance(warm),launches=rows[:5],warm_cache=rows[5:])
    Path('evidence/native.json').write_text(json.dumps(report,indent=2))
    print(report['median_ms'],report['p95_ms'])
