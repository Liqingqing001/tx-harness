"""Capture diagnostic observations and immutable artifact rounds."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'diagnostic-v1.2-20261202'
if not OUT.exists(): OUT=ROOT/'runs/diagnostic-v1.2-20261202'


def stamp():return datetime.now().astimezone().isoformat(timespec='seconds')


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def event(run,kind,detail):
    with (OUT/'runs'/run/'events.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps(dict(at=stamp(),kind=kind,detail=detail),ensure_ascii=False)+'\n')


def archive(run,n,source):
    dest=OUT/'runs'/run/f'round{n}'
    if dest.exists():raise FileExistsError(dest)
    dest.mkdir()
    names=['actions.csv','brief.md'] if n==1 else ['actions-r2.csv','brief-r2.md']
    manifest={}
    for name in names:
        p=source/name
        if p.is_file():
            shutil.copyfile(p,dest/name)
            manifest[name]=dict(bytes=(dest/name).stat().st_size,sha256=digest(dest/name),source_mtime=p.stat().st_mtime)
        else:manifest[name]=dict(status='missing')
    local=ROOT/'diagnostic-inputs-20261202'/run/'inputs'
    original=json.loads((OUT/'runs'/run/'input-manifest.json').read_text('utf-8'))
    original_now={name:digest(local/name)==sha for name,sha in original.items()}
    info=dict(captured_at=stamp(),files=manifest,local_input_hash_matches=original_now,cloud_input_unchanged='unknown' if 'yuanbao' in run else 'not_cloud')
    if n==2:
        old=json.loads((dest.parent/'round1/archive.json').read_text('utf-8'))['files']
        info['first_round_source_retained']={name:meta.get('sha256')==digest(source/name) for name,meta in old.items()}
        info['cloud_first_round_unchanged']='unknown' if 'yuanbao' in run else 'not_cloud'
    (dest/'archive.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf-8')
    event(run,'round_archived',dict(round=n,files={name:meta.get('sha256',meta.get('status')) for name,meta in manifest.items()}))
    print(json.dumps(dict(run=run,round=n,files=list(manifest)),ensure_ascii=False))


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['event','archive']);p.add_argument('run');p.add_argument('value');p.add_argument('detail');a=p.parse_args()
    if a.action=='event':event(a.run,a.value,a.detail)
    else:archive(a.run,int(a.value),Path(a.detail))


if __name__=='__main__':main()
