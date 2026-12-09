"""Mutation regressions for missing evidence; never changes the sealed packet."""
import csv,json,shutil,tempfile,unittest
from pathlib import Path
from review_integrity import validate,read,csvrows

BUNDLE=Path(__file__).resolve().parents[1]/'review-readiness-20261209/p0'
if not BUNDLE.exists():BUNDLE=Path(__file__).resolve().parents[1]/'runs/review-readiness-20261209/p0'

class IntegrityRegression(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory(prefix='harness-review-regression-');cls.root=Path(cls.temp.name)/'packet';shutil.copytree(BUNDLE,cls.root)
 @classmethod
 def tearDownClass(cls):cls.temp.cleanup()
 def mutate(self,rel,change,code,seal=False):
  p=self.root/rel;old=p.read_bytes()
  try:
   change(p);r=validate(self.root,check_seal=seal)
   self.assertFalse(r['ok']);self.assertIn(code,{e['code'] for e in r['errors']})
  finally:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 def test_01_clean_packet_including_known_product_failure(self):
  result=validate(self.root);self.assertTrue(result['ok'],result['errors'])
  errors=[a for a in read(self.root/'index.json')['artifacts'] if a['original_private']]
  self.assertEqual(len(errors),1);self.assertIn(b'AccessDenied',(self.root/errors[0]['anonymous_path']).read_bytes())
 def test_02_historical_89_omissions_all_detected(self):
  rows=csvrows(self.root/'historical-omissions.csv');self.assertEqual(len(rows),89)
  saved={r['delivery_path']:(self.root/r['delivery_path']).read_bytes() for r in rows}
  try:
   for rel in saved:(self.root/rel).unlink()
   result=validate(self.root,check_seal=False)
   detected={e['path'] for e in result['errors'] if e['code']=='MISSING_FILE'}
   self.assertEqual(set(saved),detected)
   type(self).historical_coverage=len(detected)
  finally:
   for rel,raw in saved.items():(self.root/rel).write_bytes(raw)
 def test_03_missing_original_derivative(self):
  a=read(self.root/'index.json')['artifacts'][0]
  self.mutate(a['anonymous_path'],lambda p:p.unlink(),'MISSING_FILE')
 def test_04_corrupted_artifact(self):
  a=read(self.root/'index.json')['artifacts'][0]
  self.mutate(a['anonymous_path'],lambda p:p.write_bytes(p.read_bytes()+b'\nCORRUPTED'),'ARTIFACT_HASH_MISMATCH')
 def test_05_wrong_case_mapping(self):
  def change(p):
   rows=csvrows(p);rows[0]['anonymous_id']='wrong-case'
   with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  self.mutate('item-map.csv',change,'WRONG_ITEM_MAPPING')
 def test_06_duplicate_and_missing_score_item(self):
  def change(p):
   rows=csvrows(p);rows[1]=dict(rows[0])
   with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  self.mutate('item-map.csv',change,'ITEM_UNIVERSE_MISMATCH')
 def test_07_missing_native_entry_even_if_files_readable(self):
  rnd=read(self.root/'index.json')['rounds'][0];rel=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{rnd['round']}/delivery.json"
  def change(p):d=read(p);d['entry_observation']=[];p.write_text(json.dumps(d),encoding='utf-8')
  self.mutate(rel,change,'MISSING_ENTRY_EVIDENCE')
 def test_08_partial_retrieval_evidence(self):
  rnd=read(self.root/'index.json')['rounds'][0];rel=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{rnd['round']}/delivery.json"
  def change(p):d=read(p);d['retrieval']=d['retrieval'][:-1];p.write_text(json.dumps(d),encoding='utf-8')
  self.mutate(rel,change,'DELIVERY_RETRIEVAL_COVERAGE')
 def test_09_delivery_bound_to_wrong_round(self):
  rnd=read(self.root/'index.json')['rounds'][0];rel=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{rnd['round']}/delivery.json"
  def change(p):d=read(p);d['round']=99;p.write_text(json.dumps(d),encoding='utf-8')
  self.mutate(rel,change,'DELIVERY_WRONG_ROUND')
 def test_10_seal_detects_extra_file(self):
  p=self.root/'packet/unregistered.txt'
  try:p.write_text('extra',encoding='utf-8');self.assertIn('UNREGISTERED_FILE',{e['code'] for e in validate(self.root)['errors']})
  finally:p.unlink()
 def test_11_sealed_support_file_tamper(self):
  p=next((self.root/'packet').glob('T02/*/round1/comparison.json'));rel=p.relative_to(self.root).as_posix()
  self.mutate(rel,lambda p:p.write_text('{}',encoding='utf-8'),'SEALED_HASH_MISMATCH',seal=True)
 def test_12_unknown_provenance_reference(self):
  rnd=read(self.root/'index.json')['rounds'][0];rel=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{rnd['round']}/delivery.json"
  def change(p):d=read(p);d['source_refs']=['nonexistent-source'];p.write_text(json.dumps(d),encoding='utf-8')
  self.mutate(rel,change,'UNKNOWN_SOURCE_REFERENCE')
 def test_13_native_card_omits_one_filename(self):
  rnd=read(self.root/'index.json')['rounds'][0];rel=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{rnd['round']}/delivery.json"
  def change(p):
   d=read(p)
   for o in d['entry_observation']:
    if 'files' in o:o['files']=o['files'][:-1]
    if 'covered_files' in o:o['covered_files']=o['covered_files'][:-1]
   p.write_text(json.dumps(d),encoding='utf-8')
  self.mutate(rel,change,'NATIVE_ENTRY_FILE_COVERAGE')

def main():
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IntegrityRegression))
 summary=dict(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),historical_omissions_detected=getattr(IntegrityRegression,'historical_coverage',0),historical_omissions_expected=89,passed=result.wasSuccessful())
 out=BUNDLE.parent/'p0-regression-report.json';out.write_text(json.dumps(summary,indent=2),encoding='utf-8');raise SystemExit(0 if result.wasSuccessful() else 1)
if __name__=='__main__':main()
