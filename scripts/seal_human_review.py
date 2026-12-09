"""Offline submission gate. It cannot create a human reviewer or decide scores."""
import argparse,csv,hashlib,json
from datetime import datetime,timezone,timedelta
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def validate_submission(root,review,attestation):
 root=Path(root).resolve();lock=read(root/'package-lock.json');errors=[]
 for rel,digest in lock['files_sha256'].items():
  p=root/rel
  if not p.is_file() or sha(p)!=digest:errors.append('immutable evidence changed: '+rel)
 expected=rows(root/'review-blank.csv');submitted=rows(review);wanted={r['review_id'] for r in expected}
 keys=[r.get('review_id') for r in submitted]
 if len(keys)!=len(wanted) or len(set(keys))!=len(keys) or set(keys)!=wanted:errors.append('review item IDs incomplete or duplicated')
 lookup={r['review_id']:r for r in expected}
 for r in submitted:
  old=lookup.get(r.get('review_id'))
  if old:
   for col in ['protocol','case_id','task','round','item','criterion','material_directory']:
    if r.get(col)!=old[col]:errors.append('frozen review field changed: '+r['review_id']+'/'+col)
  if r.get('judgment') not in ['pass','fail','unknown']:errors.append('invalid/empty judgment: '+str(r.get('review_id')))
  if not r.get('reason','').strip() or not r.get('evidence','').strip():errors.append('evidence and reason required: '+str(r.get('review_id')))
  if r.get('evidence'):
   for location in r['evidence'].split(';'):
    rel=location.strip().split(':',1)[0];p=(root/rel).resolve()
    if not p.is_relative_to(root) or not p.is_file():errors.append('evidence path unavailable: '+rel)
 a=read(attestation)
 if not a.get('reviewer_code'):errors.append('reviewer_code required')
 for k in ['human_reviewer','not_involved_in_implementation','judgments_personally_checked']:
  if a.get(k) is not True:errors.append('independent human attestation required: '+k)
 if a.get('prior_results_or_identity_seen') not in [True,False] or not isinstance(a.get('ai_assistance_disclosure'),str):errors.append('disclose prior exposure and AI assistance')
 return dict(ok=not errors,errors=errors,items=len(wanted),independence_disclosure=a)
def main():
 p=argparse.ArgumentParser();p.add_argument('--review',type=Path,required=True);p.add_argument('--attestation',type=Path,required=True);p.add_argument('--output',type=Path,default=Path('submission-seal.json'));a=p.parse_args();root=Path(__file__).resolve().parent
 r=validate_submission(root,a.review,a.attestation)
 if not r['ok']:print(json.dumps(r,ensure_ascii=False));raise SystemExit(1)
 record=dict(sealed_at=datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),package_lock_sha256=sha(root/'package-lock.json'),review_sha256=sha(a.review),attestation_sha256=sha(a.attestation),items=r['items'],status='human_submission_sealed_pending_coordinator_adjudication')
 with a.output.open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
 print(json.dumps(record,ensure_ascii=False))
if __name__=='__main__':main()
