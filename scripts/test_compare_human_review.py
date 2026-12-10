"""Synthetic regressions: reject bad seals before reading the private key."""
import contextlib,io,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
import compare_human_review as compare
from test_human_review_gate import HumanGateRegression
from seal_human_review import sha

class SealedComparisonRegression(unittest.TestCase):
 setUp=HumanGateRegression.setUp
 tearDown=HumanGateRegression.tearDown
 write=HumanGateRegression.write
 attest=HumanGateRegression.attest
 def seal(self,bad=False):
  d=dict(review_sha256='invalid' if bad else sha(self.root/'review.csv'),attestation_sha256=sha(self.root/'attestation.json'),package_lock_sha256=sha(self.root/'package-lock.json'))
  (self.root/'seal.json').write_text(json.dumps(d),encoding='utf-8')
 def argv(self):return ['compare','--packet',str(self.root),'--key',str(self.root/'key.json'),'--review',str(self.root/'review.csv'),'--attestation',str(self.root/'attestation.json'),'--seal',str(self.root/'seal.json'),'--output',str(self.root/'diff.csv')]
 def test_bad_seal_rejected_before_missing_private_key_read(self):
  self.seal(bad=True)
  with patch.object(sys,'argv',self.argv()),self.assertRaises(AssertionError):compare.main()
  self.assertFalse((self.root/'diff.csv').exists())
 def test_valid_synthetic_seal_then_compare(self):
  self.seal();d=dict(packet_lock_sha256=sha(self.root/'package-lock.json'),assignments=[dict(review_id='synthetic-R1',run_id='synthetic-only',round='1',item='fixture',prior_status='unknown')]);(self.root/'key.json').write_text(json.dumps(d),encoding='utf-8')
  with patch.object(sys,'argv',self.argv()),contextlib.redirect_stdout(io.StringIO()):compare.main()
  self.assertTrue((self.root/'diff.csv').exists())
if __name__=='__main__':unittest.main(verbosity=2)
