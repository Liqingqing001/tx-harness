"""Reproduce published human-return integrity and adjudication joins, no rescoring."""
import argparse,csv,hashlib,json,re
from collections import Counter
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def verify(root):
 root=Path(root).resolve();pack=root/'packet';errors=[]
 def check(ok,message):
  if not ok:errors.append(message)
 seal=read(root/'submission-seal.json');summary=read(root/'summary.json');packet_lock=read(pack/'package-lock.json')
 check(sha(root/'review-submit-confirmed.csv')==seal['review_sha256'],'review seal mismatch')
 check(sha(root/'attestation.json')==seal['attestation_sha256'],'declaration seal mismatch')
 check(sha(pack/'package-lock.json')==seal['package_lock_sha256'],'packet lock mismatch')
 prep=root.parent/'review-readiness-20261209/human-review/preparation-status.json'
 if prep.exists():check(sha(pack/'package-lock.json')==read(prep)['package_lock_sha256'],'does not match pre-review published package lock')
 for rel,digest in packet_lock['files_sha256'].items():check((pack/rel).is_file() and sha(pack/rel)==digest,'packet file changed: '+rel)
 before=rows(root/'review-submit.csv');after=rows(root/'review-submit-confirmed.csv');blank=rows(pack/'review-blank.csv')
 check(len(before)==len(after)==len(blank)==73,'review item count')
 frozen={r['review_id']:r for r in blank};check(len(frozen)==73,'duplicate blank ID')
 changed=[]
 for i,(a,b) in enumerate(zip(before,after),2):
  for col in a:
   if a[col]!=b[col]:changed.append((i,a['review_id'],col,a[col],b[col]))
  check(b['review_id'] in frozen,'unknown review ID')
  if b['review_id'] in frozen:
   for col in ['protocol','case_id','task','round','item','criterion','material_directory']:check(b[col]==frozen[b['review_id']][col],'frozen field changed: '+b['review_id']+'/'+col)
  check(b['judgment'] in ['pass','fail','unknown'] and bool(b['reason'].strip()),'missing judgment/reason')
  for loc in b['evidence'].split(';'):
   parts=loc.strip().split(':',1);p=(pack/parts[0]).resolve();exists=p.is_relative_to(pack) and p.is_file();check(exists,'missing evidence: '+loc)
   if exists and len(parts)>1:
    m=re.fullmatch(r'(\d+)(?:-(\d+))?',parts[1]);check(bool(m),'line syntax: '+loc)
    if m:check(1<=int(m[1])<=int(m[2] or m[1])<=len(p.read_text(encoding='utf-8-sig').splitlines()),'line bounds: '+loc)
 confirmation=read(root/'reference-corrections-confirmed.json');expected={(c['table_row'],c['review_id'],c['column'],c['old'],c['new']) for c in confirmation['changes']}
 check(set(changed)==expected and len(changed)==6 and all(c[2]=='evidence' for c in changed),'changes exceed confirmed six citation cells')
 comparisons=rows(root/'comparison.csv');adjudications=rows(root/'adjudications.csv');mapping=rows(root/'unblinded-map.csv');human={r['review_id']:r for r in after}
 check(len(comparisons)==len(mapping)==73 and len({r['review_id'] for r in comparisons})==73,'comparison mapping size')
 diffs=[]
 for r in comparisons:
  check(r['review_id'] in human and r['human']==human[r['review_id']]['judgment'],'human judgment join mismatch')
  if r['human']!=r['prior']:diffs.append(r['review_id'])
  check(r['adjudicated']==r['prior'],'unexpected changed adjudication')
 check(len(diffs)==9 and set(diffs)=={r['review_id'] for r in adjudications},'not all disagreements adjudicated')
 check(all(r['decision'] and r['decision_evidence'] and r['human_reason'] for r in adjudications),'incomplete disagreement reasoning')
 check(sum(r['protocol']=='diagnostic-v1.2' and r['human']==r['prior'] for r in comparisons)==20,'diagnostic comparison scope')
 formal=rows(root/'post-adjudication-formal-review.csv');counts=Counter(r['status'] for r in formal)
 check(len(formal)==570 and counts=={'pass':537,'fail':7,'unknown':26},'formal universe/status counts')
 sample=rows(root/'success-sample-audit.csv');seed='tx-harness-human-review-20261209-v1'
 check(len(sample)==20 and len({(r['task'],r['product']) for r in sample})==20,'success sample strata')
 chosen_keys=set()
 for s in sample:
  eligible=[r for r in formal if r['status']=='pass' and r['run_id'].startswith(s['task']+'-'+s['product']+'-')]
  def rank(r):return hashlib.sha256((seed+'|'+r['run_id']+'|'+r['round']+'|'+r['item']).encode()).hexdigest()
  chosen=min(eligible,key=rank);key='|'.join(chosen[k] for k in ['run_id','round','item']);chosen_keys.add(key)
  check(key==s['chosen_key'] and rank(chosen)==s['digest'] and len(eligible)==int(s['eligible']),'fixed success selection mismatch')
 check(chosen_keys=={'|'.join(r[k] for k in ['run_id','round','item']) for r in mapping if r['selection']=='fixed_pass_sample'},'sample does not match reviewed items')
 original_formal=root.parent/'formal-v1.1/review-2026-11-24/final-review.csv'
 if original_formal.exists():check(sha(original_formal)==sha(root/'post-adjudication-formal-review.csv'),'historical formal scores changed')
 if (root/'result-lock.json').exists():
  lock=read(root/'result-lock.json')['files_sha256']
  for rel,digest in lock.items():check((root/rel).is_file() and sha(root/rel)==digest,'result lock mismatch: '+rel)
  check({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.relative_to(root).as_posix()!='result-lock.json'}==set(lock),'unregistered final-result file')
 check(summary['agreements']==64 and summary['disagreements']==9 and summary['adjudicated_changes_from_prior']==0,'summary mismatch')
 return dict(ok=not errors,errors=errors,items=73,formal_reviewed=53,diagnostic_reviewed=20,agreements=64,disagreements=9,formal_unknown_retained=26,approved_citation_changes=6,limits='Checks hashes, joins and recorded scope; does not independently establish human identity or prove semantic adjudications correct.')
def main():
 p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();r=verify(a.directory);print(json.dumps(r,ensure_ascii=False));raise SystemExit(0 if r['ok'] else 1)
if __name__=='__main__':main()
