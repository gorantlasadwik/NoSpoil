"""Packet-independent phrase boundaries, timing, cleanup and failure behavior."""
import unittest
from time import monotonic
import numpy as np

from streaming import BufferedDraft, PhraseDraft


class Model:
    def __init__(self):
        self._native = self
        self.decoded = []

    def _languages(self, code):
        assert code in ('en','te')
        return [code], None

    def transcribe(self, blocks, codes, detector):
        assert codes in (['en'],['te']) and detector is None
        data = np.frombuffer(b''.join(blocks), dtype='f4')
        self.decoded.append(data)
        return [('te', [('test', 0, len(data)/16000, False)])]


class TestPhrases(unittest.TestCase):
    def test_continuous_audio(self):
        pcm = np.random.default_rng(19).integers(-32768, 32768, 16000*20+17, dtype='<i2')
        pcm[0] = -32768
        raw = pcm.tobytes()
        expected = None
        for step in (3200, 31994, 574):
            model = Model()
            words = []
            with PhraseDraft(model, 'en') as decoder:
                for i in range(0, len(raw), step):
                    words.extend(decoder.push(raw[i:i+step]))
                    self.assertLess(decoder.size, decoder.limit*320)
                words.extend(decoder.finish())
                self.assertEqual(decoder.finish(), [])
                self.assertGreater(decoder.forced, 5)
                self.assertEqual(decoder.base, len(pcm))
                self.assertAlmostEqual(words[-1].end, len(pcm)/16000)
                for left, right in zip(words,words[1:]):
                    self.assertAlmostEqual(left.end, right.start)
                self.assertFalse(decoder.pending)
                self.assertEqual(words, expected or words)
                expected = words
                np.testing.assert_array_equal(np.concatenate(model.decoded)*32768, pcm)

    def test_telugu_window_keeps_context(self):
        model = Model()
        with PhraseDraft(model, 'te') as decoder:
            raw = bytes([255,127])*16000
            for i in range(5):
                self.assertFalse(decoder.push(raw))
            self.assertEqual(len(decoder.push(raw)), 1)
            self.assertEqual(decoder.forced, 1)
            self.assertEqual(len(decoder.finish()), 1)
            self.assertEqual(sum(map(len,model.decoded)), 96000)

    def test_silence_and_final_sample(self):
        model = Model()
        with PhraseDraft(model, 'te') as decoder:
            self.assertEqual(decoder.push(bytes(32000)), [])
            self.assertFalse(model.decoded)
            voice = bytes([0, 128])*8000
            self.assertEqual((decoder.limit,decoder.pause), (280, 8))
            self.assertEqual(PhraseDraft.policy("en"),(150,8))
            words = decoder.push(voice+bytes(640*8))
            self.assertEqual(len(words), 1)
            self.assertAlmostEqual(words[0].start, 1)
            self.assertAlmostEqual(words[0].end, (1.5+8*.02))
            self.assertEqual(decoder.forced, 0)
            decoder.push(bytes([1,0]))
            self.assertAlmostEqual(decoder.finish()[0].end, (1.5+8*.02)+1/16000)
            with self.assertRaises(RuntimeError):
                decoder.push(voice)

    def test_refusal_and_cancel(self):
        model = Model()
        with PhraseDraft(model, 'te') as decoder:
            for block in (None, b'', b'a', bytes(32002)):
                with self.assertRaises(ValueError):
                    decoder.push(block)
            decoder.push(bytes([1, 0])*60)
        self.assertFalse(decoder.pending)
        self.assertFalse(decoder.finish())
        self.assertFalse(model.decoded)

    def test_decoder_failure(self):
        def fault(*args):
            raise ValueError('decode_error')
        model = Model()
        model.transcribe = fault
        with BufferedDraft(model, 'te', lambda *args: None, phrases=True) as stream:
            stream.submit(bytes([0, 128])*1600, monotonic())
            with self.assertRaisesRegex(ValueError, 'decode_error'):
                stream.finish()
        self.assertFalse(stream.worker.is_alive())
        self.assertFalse(stream.decoder.pending)

    def test_stale_capture_stops(self):
        with BufferedDraft(Model(), 'te', lambda *args: self.fail('late'), phrases=True) as stream:
            stream.submit(bytes(3200), monotonic()-3)
            with self.assertRaisesRegex(TimeoutError, 'decoder_overrun'):
                stream.finish()


if __name__ == '__main__':
    unittest.main(verbosity=2)
