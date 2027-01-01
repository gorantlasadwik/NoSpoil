"""Preservation checks, not a judgement of linguistic correctness."""
import subprocess,sys,tempfile,json
from pathlib import Path
cli=Path('target/release/nospoil.exe').absolute()
def invoke(*args,expect=0):
    p=subprocess.run([cli,*args],capture_output=True)
    if p.returncode!=expect:raise RuntimeError(args,p.stderr)
    return p
for pair in json.loads(Path('fixtures/language-pairs.json').read_text('utf8')):
    with tempfile.TemporaryDirectory() as folder:
        src=Path(folder)/'సాక్షి.srt'
        original=f"1\n00:00:00,000 --> 00:00:04,000\n{pair['prior']}\n\n2\n00:00:04,000 --> 00:00:12,000\n{pair['line']}\n".encode()
        src.write_bytes(original)
        copy=src.with_name('copy.srt')
        invoke('original',src,copy)
        assert copy.read_bytes()==original
        project=src.with_suffix('.json')
        invoke('project',src,project,'test-cut',pair['text'])
        data=json.loads(project.read_bytes())
        data['spoken']=pair['audio']
        protected=pair['protected_phrase']
        start=pair['line'].find(protected)
        assert start>=0
        for i in range(1,len(pair['line'].split())):
            inside=start<len(' '.join(pair['line'].split()[:i]))<start+len(protected)
            if pair['audio']=='en' and not inside:continue
            data['marks']=[dict(id=2,word=i,at=8000000)]
            project.write_text(json.dumps(data))
            invoke('validate',src,project,expect=1)
        print('PASS preservation and unsafe split rejection',pair['id'],pair['audio'],pair['text'])
