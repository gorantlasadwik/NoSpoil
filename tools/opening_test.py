"""Test early-boundary acceptance and refusal independently of the model packs."""
import unittest
from unittest.mock import patch
import numpy as np
import multilingual as m

def word(text, start, end):
    return m.Token(text, start, end, False)

class Opening(unittest.TestCase):
    def setUp(self):
        self.x = np.zeros(32000, dtype='<i2')
        self.x[5600:12000] = 2000
        self.primary = [word('తెలుగు',.6,.92), word('123',.92,1.4)]
        self.tail = [word('తెలుగు',.31,.49), word('123',.49,.97)]
        self.first = [word('Two',0,.12),word('words',.15,.4)]
        self.second = [word('Two',0,.12),word('words.',.15,.4)]
        self.cuts = [(0,12480),(12480,len(self.x))]

    def attempt(self):
        with patch.object(m,'windows',return_value=self.cuts), patch.object(
                m,'isolate',side_effect=[(p,[]) for p in (self.tail,self.first,self.second)]):
            return m.recover_early_boundary(self.x,self.primary,object(),object())

    def test_preserve_source_tokens(self):
        result=self.attempt()
        self.assertEqual([w.text for w in result],['Two','words','తెలుగు','123'])
        self.assertEqual(result[2].start,.78)
        self.assertEqual(result[3],self.primary[1])
        self.assertTrue(all(l.end<=r.start for l,r in zip(result,result[1:])))

    def test_digit_disagreement(self):
        self.tail[-1]=word('124',.49,.97)
        self.assertEqual(self.attempt(),[])

    def test_english_disagreement(self):
        self.second[-1]=word('birds',.15,.4)
        self.assertEqual(self.attempt(),[])

    def test_ambiguous_pause(self):
        self.cuts.insert(1,(11000,12480))
        self.assertEqual(self.attempt(),[])

    def test_no_voiced_samples(self):
        self.x[7300:12000]=0
        self.assertEqual(self.attempt(),[])

    def test_overlapping_english(self):
        self.first[0]=word('Two',0,.18)
        self.assertEqual(self.attempt(),[])

    def test_late_english(self):
        self.second[1]=word('words',.30,.4)
        self.assertEqual(self.attempt(),[])

    def test_single_loan(self):
        self.first.pop()
        self.second.pop()
        self.assertEqual(self.attempt(),[])

if __name__ == '__main__':
    unittest.main(verbosity=2)
