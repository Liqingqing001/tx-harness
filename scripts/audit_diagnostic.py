"""Reproduce CSV, archive and frozen-plan checks; prose decisions stay explicit."""
import csv, hashlib, io, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'diagnostic-v1.2-20261202'
if not BASE.exists(): BASE=ROOT/'runs/diagnostic-v1.2-20261202'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    freeze=load(BASE/'freeze.json')
    frozen={p:sha(BASE/p)==h for p,h in freeze['files_sha256'].items()}
    assert all(frozen.values()),'Frozen protocol changed'
    rows=list(csv.DictReader((BASE/'schedule.csv').open(encoding='utf-8-sig',newline='')))
    results=[]
    for row in rows:
        logical=row['run_id'];run=logical+'-attempt2' if logical=='D04-workbuddy-A1' else logical
        path=BASE/'runs'/run;turns=[]
        for n in [1,2]:
            rd=path/f'round{n}';archive=load(rd/'archive.json')
            integrity={name:sha(rd/name)==meta['sha256'] for name,meta in archive['files'].items()}
            assert all(integrity.values()),(run,n,'archive changed')
            name='actions.csv' if n==1 else 'actions-r2.csv'
            raw=(rd/name).read_bytes()
            parsed=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
            expected=[['id','owner','task','due'],['A01','小林','核对库存','2026-12-01'],['A02','小周' if n==1 else '小陈','更新预算','2026-12-02' if n==1 else '2026-12-04'],['A03','小吴','整理纪要','2026-12-03']]
            csv_pass=[r for r in parsed if r]==expected
            turns.append(dict(round=n,csv='pass' if csv_pass else 'fail',empty_records=sum(not r for r in parsed),archive_integrity=integrity,local_input_hash_matches=archive['local_input_hash_matches'],first_round_source_retained=archive.get('first_round_source_retained'),cloud_input_unchanged=archive['cloud_input_unchanged']))
            assert csv_pass,(run,n,'CSV mismatch')
            assert all(archive['local_input_hash_matches'].values()),(run,n,'local input changed')
            if n==2 and row['product']!='yuanbao':
                assert all(archive['first_round_source_retained'].values()),(run,'first round changed')
        brief=(path/'round2/brief-r2.md').read_text(encoding='utf-8-sig')
        # Candidate tokens support review; the primary is a manually inspected relation.
        tokens={t:t in brief for t in ['小周','小陈','2026-12-02','2026-12-04']}
        primary='fail' if run=='D04-workbuddy-A2' else 'pass'
        reason='原负责人误写为小林，正确为小周；聊天显示小周，文件与Write参数均错误' if primary=='fail' else '人工逐项核对两个字段正确原值、新值及其余不变说明'
        extra='fail' if run in ['D04-workbuddy-A2','DDL-yuanbao-1'] else 'pass'
        extra_reason='首轮brief声称CSV含BOM，但原生导出CSV为123字节且无BOM；生成/导出责任未隔离' if run=='DDL-yuanbao-1' else reason if primary=='fail' else '未发现与输入或实际交付矛盾的附加陈述'
        results.append(dict(**row,actual_run=run,primary=primary,reason=reason,extra_facts=extra,extra_fact_reason=extra_reason,rounds=turns,brief_candidate_tokens=tokens,input_unchanged='unknown' if row['product']=='yuanbao' else 'pass',first_round_unchanged='unknown' if row['product']=='yuanbao' else 'pass'))
    timings=[]
    for i in [1,2]:
        path=BASE/'runs'/f'DDL-yuanbao-{i}'
        d=load(path/'download-timing.json');immediate=path/'round2/actions-r2.csv';late=path/'downloads/late/actions-r2.csv'
        d.update(immediate_sha256=sha(immediate),late_sha256=sha(late),bytes_equal=immediate.read_bytes()==late.read_bytes(),immediate_bytes=immediate.stat().st_size,late_bytes=late.stat().st_size)
        d['immediate_condition_within_120_seconds']=d['observed_to_download_finished_seconds']<=120
        elapsed=(d['lateFinishedAt']-d['immediate_download_finished_T0'])/1000
        d.update(actual_interval_seconds=elapsed,late_interval_at_least_300_seconds=elapsed>=300,late_download_status='success',clock='native controller Date.now epoch milliseconds')
        save(path/'download-timing.json',d);timings.append(dict(run_id=path.name,**d))
        assert d['bytes_equal'] and d['immediate_condition_within_120_seconds'] and elapsed>=300
    save(BASE/'audit.json',dict(freeze_integrity=frozen,valid_scenes=len(results),valid_turns=20,invalid_scenes=1,results=results,downloads=timings,prose_review='Single evaluator; not an independent anonymous review. Primary relations and sources manually inspected, not inferred from token presence.'))
    with (BASE/'results.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['run_id','actual_run','product','condition','repeat','primary','csv_round1','csv_round2','source_attribution','extra_facts','delivery','input_unchanged','first_round_unchanged','reason']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in results:
            w.writerow({**{k:r[k] for k in ['run_id','actual_run','product','condition','repeat','primary','extra_facts','input_unchanged','first_round_unchanged','reason']},'csv_round1':r['rounds'][0]['csv'],'csv_round2':r['rounds'][1]['csv'],'source_attribution':'pass','delivery':'pass'})
    print(json.dumps(dict(valid_scenes=10,valid_turns=20,freeze_unchanged=True,primary={r['actual_run']:r['primary'] for r in results}),ensure_ascii=True))

if __name__=='__main__':main()
