import unittest
from sample_readiness import reviewed_sample_readiness as score
class SampleReadinessTests(unittest.TestCase):
 def test_single_class_uses_volume_without_coverage_penalty(self):
  r=score({'person':500});self.assertEqual(r['score'],100);self.assertIsNone(r['class_balance'])
  self.assertEqual(score({'person':20})['level'],'Developing')
 def test_balance_and_empty_collection(self):
  r=score({'person':400,'car':100});self.assertEqual(r['score'],100);self.assertEqual(r['class_balance'],.25)
  self.assertLess(score({'person':499,'car':1})['score'],100)
  self.assertEqual(score({})['score'],0);self.assertEqual(score({})['level'],'Foundation')
