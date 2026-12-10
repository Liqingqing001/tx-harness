"""Coordinator-only: verify a sealed human return and produce pending disagreements."""
import argparse,csv,json,hashlib
from pathlib import Path
from seal_human_review import validate_submission,sha,read,rows

def main():
 p=argparse.ArgumentParser();p.add_argument('--packet',type=Path,required=True);p.add_argument('--key',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--attestation',type=Path,required=True);p.add_argument('--seal',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 r=validate_submission(a.packet,a.review,a.attestation)
 if not r['ok']:raise ValueError(r['errors'])
 sealed=read(a.seal)
 assert sha(a.review)==sealed['review_sha256'] and sha(a.attestation)==sealed['attestation_sha256']
 assert sha(a.packet/'package-lock.json')==sealed['package_lock_sha256']
 key=read(a.key)
 assert sealed['package_lock_sha256']==key['packet_lock_sha256']
 prior={r['review_id']:r for r in key['assignments']};diffs=[]
 for row in rows(a.review):
  old=prior[row['review_id']]
  if row['judgment']!=old['prior_status']:diffs.append(dict(review_id=row['review_id'],run_id=old['run_id'],round=old['round'],item=old['item'],prior=old['prior_status'],human=row['judgment'],human_evidence=row['evidence'],human_reason=row['reason'],adjudicated_status='',decision_reason='',decision_evidence=''))
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('x',encoding='utf-8-sig',newline='') as f:
  fields=['review_id','run_id','round','item','prior','human','human_evidence','human_reason','adjudicated_status','decision_reason','decision_evidence'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(diffs)
 print(json.dumps(dict(status='sealed_return_verified_differences_pending_adjudication',items=len(prior),differences=len(diffs),scores_modified=False),ensure_ascii=False))
if __name__=='__main__':main()
