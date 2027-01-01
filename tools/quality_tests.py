"""Offline Python integration tests. No human study output is manufactured."""
import sys,unittest,collections,tempfile,json,hashlib,subprocess,zipfile
from pathlib import Path
sys.path[:0]=['research','adapters','tools']
import evaluation,library,draft,correct,corpus
class Speech(unittest.TestCase):
 def test_second_decoder_boundaries(self):
    import indic
    from multilingual import Token
    word=lambda text,a,b:Token(text,a,b,False)
    first=[word('నా',.1,.35),word('పుస్తకంలో',.4,1)]
    other=[word('నా',.1,.35),word('పుస్తకం',.4,.78),word('లో',.8,1)]
    self.assertEqual(indic.stable(first,other),first)
    self.assertIs(indic.merge(first,[word('name',.5,.7)]),first)
    self.assertIs(indic.merge(first,[word('పేరు',.5,.5)]),first)
    self.assertEqual(indic.merge(first,[]),first)
 def test_telugu_omission_guard(self):
    import indic
    from multilingual import Token
    word=lambda text,a,b:Token(text,a,b,False)
    first=[word('నా',.1,.35),word('సోదరి',.4,1)]
    self.assertIs(indic.merge(first,[word('సోదర',.4,1)]),first)
    self.assertIs(indic.merge(first,[word('సోదరి',.4,1)]),first)
    second=[word('చిన్న',.4,.63),word('సోదరి',.65,1)]
    self.assertEqual(indic.merge(first,second),[first[0],*second])
 def test_short_gap_recovery(self):
    from unittest.mock import patch
    import multilingual as m
    te=m.Token('నా',0,.1,False)
    tel=m.Token('అక్క',.1,.2,False)
    en=m.Token('my',.2,.3,False)
    eng=m.Token('sister',.3,.4,False)
    def probe(output,length=16000):
        def fake_windows(x,width):
            return [(0,1)] if width>4 else [(0,1),(1,2)]
        def fake_decoder(model,x,minimum):
            return output if minimum==4 else ([te,tel],[])
        with patch.object(m,'windows',fake_windows),patch.object(m,'isolate',fake_decoder):
            return m.mixed_regions(None,bytes(length))
    good=[te,tel,en,eng]
    self.assertEqual(probe((good,[])),(good,2,4))
    for doubtful in [([te,tel,en],[]),(good,[[1,2]]),([te,tel,eng,en],[])]:
        self.assertEqual(probe(doubtful),([],2,None))
    self.assertEqual(probe((good,[]),480001),([],1,None))
 def test_joined_regions_recover_unconfirmed_audio_only(self):
    from unittest.mock import patch
    import multilingual as m
    words=[m.Token(t,i,i+.8,False) for i,t in enumerate(['my','sister','నా','అక్క'])]
    def probe(candidate):
        def fake_decoder(model,x,minimum=12,regions=None):
            if regions is None:return words,[[2000000,2200000]]
            if regions[0][1]!=32000:return [],[[0,2000000]]
            return candidate,[]
        with patch.object(m,'windows',return_value=[(0,32000),(32000,48000),(48000,64000)]),patch.object(m,'isolate',fake_decoder):
            return m.mixed_regions(None,bytes(64000))
    self.assertEqual(probe(words),(words,2,'joined'))
    self.assertFalse(probe([m.Token('his',0,.8,False)]+words[1:])[0])
 def test_unconfirmed_ctc(self):
    from types import SimpleNamespace
    import indic
    make=lambda times:SimpleNamespace(tokens=[' ఒక','టి',' ','రెండు'],timestamps=times,text='ఒకటి రెండు')
    self.assertFalse(indic.group(make([.3,.5]),1))
    self.assertFalse(indic.group(make([.3,.5,.6,float('nan')]),1))
    self.assertEqual([w.text for w in indic.group(make([.3,.5,.6,.7]),1)],['ఒకటి','రెండు'])
 def test_pinned_ctc_install(self):
    import pack_manager as pm
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        self.assertFalse(pm.inspect(p,'te-ctc')['installed'])
        with self.assertRaisesRegex(ValueError,'missing_model'):pm.install(p,'te-ctc',p)
        self.assertEqual(pm.remove(p,'te-ctc'),'absent')
        self.assertNotEqual(pm.destination(p,'te'),pm.destination(p,'te-ctc'))

 def test_phrases(self):
    from phrase_tests import exercise
    self.assertEqual(len(exercise()),16)
 def test_scripts(self):
    from multilingual import script
    self.assertEqual([script(w) for w in ['నాకు','film','నేనుYou','1!']],['te','latin','mixed','other'])
 def test_shared_pack(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        src=p/'mixed.draft.srt'
        src.write_bytes('1\n00:00:00,000 --> 00:00:01,000\nఇది one.\n\n'.encode())
        sha=correct.digest(src.read_bytes())
        plan=p/'review.json'
        plan.write_text(json.dumps(dict(version=1,digest=sha,changes={'1':dict(text='ఇది two.')})))
        out=p/'revised.draft.srt'
        def run(lang):
            meta=dict(version=1,draft=True,language='mixed',pack=draft.PACKS[lang][1],original_digest=sha,words=[],corrections=[])
            src.with_suffix('.words.json').write_text(json.dumps(meta))
            return correct.revise(src,plan,out)
        with self.assertRaisesRegex(ValueError,'stale_draft'):run('en')
        self.assertEqual(run('te')['revision'],1)
        self.assertIn('ఇది two.',out.read_text('utf8'))
class Correction(unittest.TestCase):
 def test_revision(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        src=p/'first.draft.srt'
        src.write_bytes(b'1\n00:00:01,000 --> 00:00:03,000\nHello.\n\n2\n00:00:03,000 --> 00:00:05,000\nWorld.\n\n')
        sha=correct.digest(src.read_bytes())
        meta=dict(version=1,draft=True,language='en',pack=draft.PACKS['en'][1],original_digest=sha,words=[],corrections=[])
        src.with_suffix('.words.json').write_text(json.dumps(meta))
        plan=p/'review.json'
        out=p/'second.draft.srt'
        def attempt(change):
            plan.write_text(json.dumps(dict(version=1,digest=sha,changes={'2':change})))
            return correct.revise(src,plan,out)
        with self.assertRaisesRegex(ValueError,'timing_conflict'):attempt({'start':2000000})
        with self.assertRaisesRegex(ValueError,'unsafe_text'):attempt({'text':'a\nb'})
        self.assertFalse(out.exists())
        self.assertEqual(attempt({'text':'World!','start':3200000})['revision'],1)
        self.assertIn(b'00:00:03,200',out.read_bytes())
        self.assertIn(b'World!',out.read_bytes())
        self.assertEqual(correct.digest(src.read_bytes()),sha)
        revised=json.loads(out.with_suffix('.words.json').read_bytes())
        self.assertFalse(revised['word_times_current'])
        self.assertEqual(revised['corrections'][0]['before'],sha)
        with self.assertRaisesRegex(ValueError,'collision'):attempt({'text':'World?'})
        with self.assertRaisesRegex(ValueError,'stale_draft'):correct.revise(out,plan,p/'third.draft.srt')
class Study(unittest.TestCase):
 def test_math_only(self):
    # Test vectors for code paths. Never save or score these as participant outcomes.
    rows=[dict(participant=i,scene=j,mode=['original','edited'][(i+j)%2],comprehension=1) for i in range(4) for j in range(4)]
    result=evaluation.interval(rows,rounds=100)
    self.assertEqual((result['lower'],result['upper']),(0,0))
    self.assertFalse(result['promotion'])
    with self.assertRaisesRegex(ValueError,'repeated exposure'):evaluation.interval(rows+[rows[0]])
    with tempfile.TemporaryDirectory() as d:
        a,b=Path(d)/'a.jsonl',Path(d)/'b.jsonl'
        vectors=[dict(id=i,text='test',label='ordinary' if i%2 else 'comic',onset_ms=[0,10]) for i in range(30)]
        def save(f):f.write_text(''.join(json.dumps(v)+'\n' for v in vectors))
        save(a)
        with self.assertRaises(ValueError):corpus.agreement([a,a])
        for v in vectors:v['onset_ms']=[200,210]
        save(b)
        result=corpus.agreement([a,b])
        self.assertEqual((result['kappa'],result['median_ms'],len(result['adjudicate'])),(1,200,30))
        self.assertFalse(result['independence_verified'])
        vectors[0]['label']='ordinary';save(b)
        self.assertAlmostEqual(corpus.agreement([a,b])['kappa'],14/15)
        vectors.append(vectors[0]);save(b)
        with self.assertRaisesRegex(ValueError,'duplicate'):corpus.agreement([a,b])
 def test_classification(self):
    a=dict(id=1,label='dramatic',prediction='dramatic',word=4,predicted_word=5,probabilities=dict(dramatic=1,comic=0,ordinary=0))
    b=dict(id=2,label='ordinary',prediction=None)
    c=dict(id=3,label='comic',prediction=None,word=2,predicted_word=None)
    r=evaluation.classification([a,b,c])
    self.assertEqual(r['macro_f1'],1/3)
    self.assertEqual(r['boundary_within_one'],0.5)
    self.assertEqual(r['abstained'],2)
    self.assertEqual(r['ece'],0)
    self.assertEqual(r['calibration_n'],1)
    self.assertIsNone(evaluation.classification([b])['macro_f1'])
    with self.assertRaises(ValueError):evaluation.classification([a,a])
    leak=evaluation.check_split([dict(partition=g,work='same') for g in ['train','test']])
    self.assertEqual(leak['cross_partition']['work'],1)
    self.assertFalse(leak['ready'])
 def test_counterbalance(self):
    rows=list(evaluation.schedule(16,list('ABCDEFGHIJKL')))
    self.assertEqual(len(set((a,c) for a,b,c,d in rows)),192)
    for scene in 'ABCDEFGHIJKL':
        self.assertEqual(sum(d=='edited' for a,b,c,d in rows if c==scene),8)
 def test_missing(self):
    self.assertIsNone(evaluation.interval([]))
    self.assertIsNone(evaluation.metrics([])['coverage'])
    r=dict(reveal=True,eligible=True,visible_ms=None,edited=False,onset_ms=100,integrity=False)
    self.assertEqual(evaluation.metrics([r])['integrity_failures'],1)
    self.assertIsNone(evaluation.metrics([r])['exposure_ms'])
 def test_queue(self):
    load=lambda n:[json.loads(l) for l in Path('research/'+n+'.jsonl').read_text('utf8').splitlines()]
    scenes=load('scenes');queue=load('queue')
    self.assertEqual(len(set(s['scene'] for s in scenes)),60)
    self.assertEqual(len({r['id'] for r in queue}),600)
    self.assertTrue(all(r['label'] is None for r in queue))
    self.assertEqual(collections.Counter(x['partition'] for x in scenes),{'train':42,'validation':9,'test':9})
    self.assertEqual(collections.Counter(r['intent'] for r in load('intent')),{'ordinary':300,'dramatic':150,'comic':150})
class Adapters(unittest.TestCase):
 def test_names(self):
    for host in ('plex','jellyfin'):
        dest={library.plan(Path('Movie - '+edition+'.mkv'),lang,host) for lang in ['en','te'] for edition in ['first','second']}
        self.assertEqual(len(dest),4)
        self.assertFalse(any('.forced.' in p.name or '.default.' in p.name for p in dest))
        with self.assertRaises(ValueError):library.plan(Path('Movie.forced.mp4'),'en',host)
 def test_pack(self):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        with self.assertRaisesRegex(ValueError,'missing_model'):draft.pack(p,'en')
        (p/draft.PACKS['en'][0]).write_bytes(b'invalid')
        with self.assertRaisesRegex(ValueError,'invalid_pack'):draft.pack(p,'en')
 def test_bundle(self):
    for name in ['extension','desktop']:
        with zipfile.ZipFile(f'build/NoSpoil-{name}-0.7.0.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertTrue({'index.html','NOTICE.md','sbom.json','LICENSE','local.js'}.issubset(z.namelist()))
            self.assertFalse(any(s.endswith(('.wav','.mp4','.gz','.pyd','.part','.srt')) for s in z.namelist()))
            if name=='extension':
                m=json.loads(z.read('manifest.json'))
                self.assertFalse(set(m)&{'permissions','host_permissions','content_scripts','background'})
class CLI(unittest.TestCase):
 def test_golden(self):
    import os
    cli='target/release/nospoil'+('.exe' if os.name=='nt' else '')
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/'copy.srt'
        subprocess.run([cli,'export','fixtures/witness.srt','fixtures/golden.json',out],check=True,capture_output=True)
        self.assertEqual(out.read_bytes(),Path('fixtures/expected.srt').read_bytes())
if __name__=='__main__':unittest.main(verbosity=2)
