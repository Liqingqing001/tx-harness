"""Synthetic one-row fixtures only; no real human judgments are generated."""
import csv,json,tempfile,unittest
from pathlib import Path
from seal_human_review import validate_submission,sha

class HumanGateRegression(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='synthetic-review-gate-');self.root=Path(self.tmp.name)
  row=dict(review_id='synthetic-R1',protocol='fixture',case_id='synthetic-case',task='fixture',round='1',item='fixture',criterion='synthetic test only',material_directory='evidence',judgment='',evidence='',reason='',confidence='')
  self.fields=list(row);self.write('review-blank.csv',[row]);(self.root/'evidence').mkdir();(self.root/'evidence/file.txt').write_text('synthetic input',encoding='utf-8')
  (self.root/'package-lock.json').write_text(json.dumps(dict(files_sha256={'evidence/file.txt':sha(self.root/'evidence/file.txt'),'review-blank.csv':sha(self.root/'review-blank.csv')})),encoding='utf-8')
  self.row={**row,'judgment':'unknown','evidence':'evidence/file.txt:1','reason':'synthetic missing context'};self.write('review.csv',[self.row])
  self.attestation=dict(reviewer_code='SYNTHETIC-TEST-NOT-A-PERSON',human_reviewer=True,not_involved_in_implementation=True,judgments_personally_checked=True,prior_results_or_identity_seen=False,ai_assistance_disclosure='synthetic fixture, never an actual review')
  self.attest()
 def tearDown(self):self.tmp.cleanup()
 def write(self,name,rows):
  with (self.root/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=self.fields);w.writeheader();w.writerows(rows)
 def attest(self):(self.root/'attestation.json').write_text(json.dumps(self.attestation),encoding='utf-8')
 def check(self):return validate_submission(self.root,self.root/'review.csv',self.root/'attestation.json')
 def test_valid_synthetic_shape(self):self.assertTrue(self.check()['ok'])
 def test_missing_judgment(self):self.write('review.csv',[{**self.row,'judgment':''}]);self.assertFalse(self.check()['ok'])
 def test_changed_criterion(self):self.write('review.csv',[{**self.row,'criterion':'changed'}]);self.assertFalse(self.check()['ok'])
 def test_missing_evidence(self):self.write('review.csv',[{**self.row,'evidence':'missing.txt'}]);self.assertFalse(self.check()['ok'])
 def test_independence_not_attested(self):self.attestation['not_involved_in_implementation']=False;self.attest();self.assertFalse(self.check()['ok'])
 def test_changed_locked_file(self):(self.root/'evidence/file.txt').write_text('changed',encoding='utf-8');self.assertFalse(self.check()['ok'])
if __name__=='__main__':unittest.main(verbosity=2)
