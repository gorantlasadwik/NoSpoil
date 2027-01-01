"""Exercise bounded recognition sessions with deterministic event and failure injection."""
import unittest,sys,types
from unittest.mock import patch
from collections import namedtuple
from streaming import DraftStream
Word=namedtuple('Word',['text','start','end','join'])
Commit=namedtuple('Commit',['words'])
class Decoder:
    def __init__(self):
        self.frames=0
        self.finished=False
        self.closed=False
    def push(self,block):
        assert not self.closed and not self.finished
        if block==b'xx':raise ValueError('fixture failure')
        self.frames+=len(block)//2
        assert self.frames<=285*16000
        return [object()] # provisional output
    def finish(self):
        assert not self.closed and not self.finished
        self.finished=True
        return [Commit([Word('draft',0,self.frames/16000,False)])]
    def close(self):self.closed=True

class StreamTest(unittest.TestCase):
    def setUp(self):
        self.sessions=[]
        self.stub=patch.dict(sys.modules,{'tinyasr':types.SimpleNamespace(Commit=Commit)})
        self.stub.start()
        self.addCleanup(self.stub.stop)
    def stream(self,language):
        self.assertEqual(language,'te')
        self.sessions.append(Decoder())
        return self.sessions[-1]
    def test_persistent_noise(self):
        with DraftStream(self,'te') as stream:
            result=[]
            for _ in range(7200):result.extend(stream.push(b'\x80\x00'*16000))
            result.extend(stream.finish())
            self.assertEqual(stream.forced,25)
            self.assertEqual(stream.rotations,stream.forced)
            self.assertEqual(len(self.sessions),26)
            self.assertTrue(all(d.closed and d.finished for d in self.sessions))
            self.assertEqual(result[-1].end,7200)
            self.assertTrue(all(a.end==b.start for a,b in zip(result,result[1:])))
            self.assertEqual(stream.finish(),[])
            with self.assertRaisesRegex(RuntimeError,'closed'):stream.push(bytes(2))
    def test_quiet_boundary_and_final_sample(self):
        with DraftStream(self,'te') as stream:
            for _ in range(225):self.assertEqual(stream.push(bytes(32000)),[])
            self.assertEqual(stream.push(bytes(2))[0].end,225)
            self.assertEqual(stream.finish()[0].end,225+1/16000)
            self.assertEqual(stream.forced,0)
    def test_cancel(self):
        with DraftStream(self,'te') as stream:
            stream.push(bytes(16000))
        self.assertTrue(self.sessions[0].closed)
        self.assertFalse(self.sessions[0].finished)
        self.assertEqual(stream.finish(),[])
    def test_bad_input_and_failure(self):
        with DraftStream(self,'te') as stream:
            for invalid in (None,b'',b'a',bytes(32002)):
                with self.assertRaises(ValueError):stream.push(invalid)
            self.assertEqual(self.sessions,[])
            with self.assertRaisesRegex(ValueError,'fixture failure'):stream.push(b'xx')
            self.assertTrue(self.sessions[0].closed)
            with self.assertRaises(RuntimeError):stream.push(bytes(2))
    def test_adaptive_packet_batch_and_offset(self):
        from time import monotonic
        from streaming import BufferedDraft
        events=[]
        with BufferedDraft(self,'te',lambda *row:events.append(row)) as b:
            for _ in range(20):b.submit(bytes(3200),monotonic())
            b.finish()
            self.assertEqual(b.submitted,b.processed)
            self.assertEqual(b.processed,20)
            self.assertEqual(events[-1][0][0].end,2)
            self.assertLessEqual(b.peak,20)
            with self.assertRaisesRegex(RuntimeError,'closed'):b.submit(bytes(3200),monotonic())
    def test_overload_is_reported_without_blocking_capture(self):
        from threading import Event
        from time import monotonic
        from streaming import BufferedDraft
        seen,release=Event(),Event()
        def slow(*args):
            seen.set()
            release.wait(2)
        with BufferedDraft(self,'te',slow) as b:
            try:
                b.submit(bytes(3200),monotonic())
                self.assertTrue(seen.wait(2))
                for _ in range(20):b.submit(bytes(3200),monotonic())
                with self.assertRaisesRegex(BufferError,'capture_overrun'):
                    b.submit(bytes(3200),monotonic())
            finally:
                release.set()
            with self.assertRaisesRegex(BufferError,'incomplete_input'):b.finish()
        self.assertFalse(b.worker.is_alive())
    def test_decoder_timeout_and_bad_input(self):
        from time import monotonic
        from streaming import BufferedDraft
        with BufferedDraft(self,'te',lambda *args:self.fail('stale result')) as b:
            with self.assertRaises(ValueError):b.submit(b'a',monotonic())
            with self.assertRaises(ValueError):b.submit(bytes(3200),float('nan'))
            b.submit(bytes(3200),monotonic()-3)
            with self.assertRaisesRegex(TimeoutError,'decoder_overrun'):b.finish()
    def test_preview_never_commits(self):
        from types import SimpleNamespace
        w=Word('draft',0,.5,False)
        with DraftStream(self,'te') as d:
            self.assertEqual(d._words([SimpleNamespace(open=(w,),tail=())]),[])
            self.assertEqual(d.preview[0].text,'draft')
            self.assertEqual(d._words([Commit([w])])[0].text,'draft')
            self.assertFalse(d.preview)
if __name__=='__main__':unittest.main(verbosity=2)
