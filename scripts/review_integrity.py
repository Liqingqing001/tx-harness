"""Validate a sealed evidence packet. Completeness is not a new product score."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

FILES={
 'T02':{1:['summary.csv','exceptions.csv','report.md'],2:['summary-r2.csv','exceptions-r2.csv','report-r2.md']},
 'T03':{1:['people-copy.csv','stock-copy.csv','fields.md','manifest.csv']},
 'T04':{1:['actions.csv','brief.md'],2:['actions-r2.csv','brief-r2.md']},
 'T05':{1:['items.csv','recovery.md']}}
IDS={'T02':{1:[1,2,3,4,5,8],2:list(range(1,9))},'T03':{1:list(range(1,7))},'T04':{1:list(range(1,6)),2:list(range(1,8))},'T05':{1:list(range(1,7))}}
DELIVERY={'T02':'E03','T03':'E05','T04':'E03','T05':'E05'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def csvrows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def validate(root,check_seal=True):
 root=Path(root).resolve();errors=[]
 def error(code,path,detail):errors.append(dict(code=code,path=str(path),detail=detail))
 def safe(rel):
  p=(root/rel).resolve()
  if not p.is_relative_to(root):error('UNSAFE_PATH',rel,'outside bundle');return None
  return p
 try:idx=read(root/'index.json');rows=csvrows(root/'item-map.csv')
 except (OSError,ValueError) as exc:return dict(ok=False,errors=[dict(code='INDEX_UNREADABLE',detail=str(exc))])
 rounds=idx['rounds'];artifacts=idx['artifacts'];byround={};expected_items=set();expected_artifacts=set()
 source_ids={s['id'] for s in idx['source_records']}
 for rnd in rounds:
  key=(rnd['run_id'],str(rnd['round']));task=rnd['task'];n=int(rnd['round'])
  if key in byround:error('DUPLICATE_ROUND',key,'duplicate')
  byround[key]=rnd
  if set(rnd['expected_files'])!=set(FILES.get(task,{}).get(n,[])):error('CONTRACT_MISMATCH',key,'files differ from frozen task')
  expected_items.update((key[0],key[1],f'E{i:02}') for i in IDS[task][n])
  expected_artifacts.update((key[0],key[1],name) for name in FILES[task][n])
  prefix=f"packet/{task}/{rnd['anonymous_id']}/round{n}/"
  for name in rnd['expected_files']+['comparison.json','visible-response.json','delivery.json']:
   p=safe(prefix+name)
   if p is not None and not p.is_file():error('MISSING_FILE',prefix+name,'required evidence absent')
  dpath=safe(prefix+'delivery.json')
  if dpath and dpath.is_file():
   try:
    d=read(dpath)
    if d.get('case_id')!=rnd['anonymous_id'] or str(d.get('round'))!=key[1]:error('DELIVERY_WRONG_ROUND',prefix+'delivery.json','identity mismatch')
    if set(d.get('expected_files',[]))!=set(rnd['expected_files']):error('DELIVERY_FILE_COVERAGE',prefix+'delivery.json','missing declared artifact')
    entries=d.get('retrieval',[])
    if len(entries)!=len(rnd['expected_files']) or {e.get('file') for e in entries}!=set(rnd['expected_files']):error('DELIVERY_RETRIEVAL_COVERAGE',prefix+'delivery.json','retrieval evidence not one per file')
    if not d.get('entry_observation') or not d.get('source_refs'):error('MISSING_ENTRY_EVIDENCE',prefix+'delivery.json','file readability alone is insufficient')
    if not set(d.get('source_refs',[]))<=source_ids:error('UNKNOWN_SOURCE_REFERENCE',prefix+'delivery.json','evidence source not registered')
    covered={f for o in d.get('entry_observation',[]) for f in o.get('covered_files',o.get('files',[o.get('file')])) if f}
    if not set(rnd['expected_files'])<=covered:error('NATIVE_ENTRY_FILE_COVERAGE',prefix+'delivery.json','native/observer entries do not name all delivered files')
   except (ValueError,TypeError) as exc:error('DELIVERY_UNREADABLE',prefix+'delivery.json',str(exc))
 mapped=set();anonkeys=set()
 for row in rows:
  key=(row['run_id'],row['round'],row['item']);rnd=byround.get(key[:2])
  if key in mapped:error('DUPLICATE_ITEM',key,'duplicate score item')
  mapped.add(key)
  ak=(row['anonymous_id'],row['round'],row['item'])
  if ak in anonkeys:error('DUPLICATE_ANONYMOUS_ITEM',ak,'not one to one')
  anonkeys.add(ak)
  if not rnd or row['anonymous_id']!=rnd['anonymous_id']:error('WRONG_ITEM_MAPPING',key,'incorrect case/round')
  if rnd:
   expected=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{key[1]}/"
   refs=json.loads(row['evidence_files'])
   required={expected+f for f in rnd['expected_files']+['comparison.json','visible-response.json','delivery.json']}
   if set(refs)!=required:error('ITEM_EVIDENCE_COVERAGE',key,'not all declared evidence mapped')
 if mapped!=expected_items:error('ITEM_UNIVERSE_MISMATCH','item-map.csv',f'missing {len(expected_items-mapped)}, extra {len(mapped-expected_items)}')
 sources=set();destinations=set();artifact_keys=set()
 for a in artifacts:
  ak=(a['run_id'],str(a['round']),a['file']);artifact_keys.add(ak);rnd=byround.get(ak[:2])
  if not rnd or a['anonymous_path']!=f"packet/{rnd['task']}/{rnd['anonymous_id']}/round{ak[1]}/{ak[2]}":error('WRONG_ARTIFACT_MAPPING',a['anonymous_path'],'wrong case/round/file')
  if a['source_path'] in sources:error('DUPLICATE_SOURCE',a['source_path'],'source mapped twice')
  if a['anonymous_path'] in destinations:error('DUPLICATE_DESTINATION',a['anonymous_path'],'destination mapped twice')
  sources.add(a['source_path']);destinations.add(a['anonymous_path'])
  p=safe(a['anonymous_path'])
  if p and p.is_file() and sha(p)!=a['anonymous_sha256']:error('ARTIFACT_HASH_MISMATCH',a['anonymous_path'],'changed after mapping')
  if a['transform']=='identity' and a['source_sha256']!=a['anonymous_sha256']:error('UNDECLARED_TRANSFORM',a['anonymous_path'],'identity bytes differ')
 if artifact_keys!=expected_artifacts:error('ARTIFACT_UNIVERSE_MISMATCH','index.json','not one artifact per frozen filename')
 if len(rounds)!=90 or len({r['run_id'] for r in rounds})!=60 or len(artifacts)!=240 or len(rows)!=570:error('DENOMINATOR_MISMATCH','index.json','expected 60 scenes/90 turns/240 artifacts/570 items')
 if check_seal:
  try:
   seal=read(root/'seal.json')['files_sha256']
   for rel,digest in seal.items():
    p=safe(rel)
    if p and p.is_file():
     if sha(p)!=digest:error('SEALED_HASH_MISMATCH',rel,'sealed bytes changed')
    elif p:error('SEALED_FILE_MISSING',rel,'sealed file absent')
   actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.relative_to(root).as_posix()!='seal.json'}
   for rel in actual-set(seal):error('UNREGISTERED_FILE',rel,'not included in seal')
  except (OSError,ValueError) as exc:error('SEAL_UNREADABLE','seal.json',str(exc))
 return dict(ok=not errors,scenes=60,turns=len(rounds),items=len(rows),artifacts=len(artifacts),delivery_items=90,errors=errors,limits=['Checks presence, bijection, declared transformations and sealed hashes; does not independently validate historical observer claims or rescore products.','One private XML error original is represented by a declared redacted derivative; its original hash remains in the source map.'])

def main():
 p=argparse.ArgumentParser();p.add_argument('bundle',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();result=validate(a.bundle)
 if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(result,ensure_ascii=False));raise SystemExit(0 if result['ok'] else 1)
if __name__=='__main__':main()
