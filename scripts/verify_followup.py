"""Reconcile the two-stage report check against frozen results, without editing them."""
import csv
import io
import json
from pathlib import Path

from review_integrity import read, csvrows

HERE = Path(__file__).resolve().parents[1] / 'runs/w9-replay/review-02'
# Labels in the returned report. The original coordinator file stays offline.
LABELS = dict(codex='产品丙', dsh='产品戊', doubao='产品甲', workbuddy='产品丁', yuanbao='产品乙')


def verify_followup(w, old, decisions, diag, block):
    check, checked = w.check, w.checked
    frozen = read(w.OUT / 'blind-lock.json')
    checked(HERE / 'packet-index.json', '90186a6553b16f11a51d4a17b3b184cc7259e2603e42c61963f19447379f4696')
    packet = read(HERE / 'packet-index.json')
    a = read(HERE / 'A-seal-02.json')
    b = read(HERE / 'B-seal-02.json')
    checked(HERE / 'A-seal-02.json', b['A_seal_sha256'])
    checked(HERE / 'B-seal-02.json', '6ace403714d43556485f3d859fb8f87907631e126d4a17249a7dd4c98ccff8d1')
    for s, seal in [('A', a), ('B', b)]:
        checked(w.OUT / 'blind-lock.json', seal['lock_sha256'])
        check(seal['packet_sha256'] == frozen['zip_sha256']
              and seal['report_sha256'] == frozen['report_sha256'], 'wrong archived version')
        for name, digest in seal['files_sha256'].items():
            checked(HERE / name, digest)
        checked(HERE / f'{s}-blank.csv', packet[s][f'{s}-return.csv'])
        blank = csvrows(HERE / f'{s}-blank.csv')
        filled = csvrows(HERE / f'{s}-return.csv')
        check(len(blank) == len(filled) == frozen[s+'_items'], s)
        for original, row in zip(blank, filled):
            check(list(original) == list(row) and all(v.strip() for v in row.values())
                  and all(not v or row[k] == v for k, v in original.items()), row['编号'])
    for name in ('report.md', 'disputes.csv', 'formal.csv', 'diagnostic.csv'):
        checked(HERE / ('reviewed-'+name), packet['B'][name])
    checked(HERE / 'A-declaration-02.txt', read(HERE / 'B-declaration-02.json')['A_declaration_sha256'])
    left = w.index(HERE / 'A-return.csv', lambda r: r['编号'])
    right = w.index(HERE / 'B-return.csv', lambda r: r['编号'])
    objections = {k for k, v in right.items() if v['结论'] != '一致'}
    check(objections == {'3', '18', '19'} and all(right[k]['结论'] == '不一致'
                                                  for k in objections), 'B objections')
    refs = []
    for row in right.values():
        for ref in row['引用文件及位置'].split(';'):
            ref = ref.strip().split(':')[0]
            stage = 'A' if ref.startswith('../followup-packet/') else 'B'
            check(ref.removeprefix('../followup-packet/') in packet[stage], ref)
            refs.append(ref)
    check(len(refs) == b['references_checked'], 'reference count')

    # Compare every decision and diagnostic cell in the masked B tables.
    comp = w.index(w.H / 'comparison.csv')
    expected = []
    for k, r in old.items():
        run, turn, item = k
        task, product, repeat = run.split('-')
        human = comp.get(k, {})
        expected.append([LABELS[product], task, repeat, turn, item,
                         '否' if (task, item) == ('T02', 'E05') else '是', r['status'],
                         human.get('human', ''), human.get('adjudicated', '')])
    tests = []
    for run, r in diag.items():
        for code, field, turn in [('D01', 'primary', '2'), ('D02', 'extra_facts', '1+2')]:
            tests.append([LABELS[r['product']], r['condition'], r['repeat'], code,
                          r[field], comp[run, turn, code]['human'], r['delivery']])
    for kind, entries in [('formal', expected), ('diagnostic', tests)]:
        actual = csvrows(HERE / ('reviewed-'+kind+'.csv'))
        check(sorted(list(row.values()) for row in actual) == sorted(entries), kind)
    disputed = w.index(HERE / 'reviewed-disputes.csv', lambda r: r['编号'])
    by_key = {w.key(r): r for r in decisions.values()}
    products = {label: code for code, label in LABELS.items()}
    seen, different = set(), []
    check(disputed.keys() == left.keys(), 'Q numbers')
    for number, d in disputed.items():
        task, turn, item = d['题目'], d['轮次'], d['判据']
        run = '-'.join([task, products[d['产品']], d['场次']])
        key = run, turn, item
        seen.add(key)
        prior = by_key[key]
        check([d[x] for x in ('原判', '人判', '裁决', '复核人意见', '裁决理由')] ==
              [prior[x] for x in ('prior', 'human', 'adjudicated', 'human_reason', 'decision')], number)
        row = left[number]
        check((row['任务'], row['轮次'], row['判据']) == (task, turn, item), number)
        if row['你的判断'] != prior['adjudicated']:
            different.append((number, key, row['你的判断']))
    q3 = ('T04-yuanbao-1', '2', 'E01')
    check(seen == by_key.keys() and different == [('Q03', q3, 'fail')], 'A differences')
    data = w.F / 'evidence' / q3[0] / 'round2/actions-r2.csv'
    checked(data, packet['A']['Q03/actions-r2.csv'])
    raw = data.read_bytes()
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline='')))
    check(raw.count(b'\r\r\n') == 4 and rows.count([]) == 4 and len(rows) == 8, 'CSV boundary')
    # Sensitivity only. Never write these states to a historical table.
    alt = {**old, q3: {**old[q3], 'status': 'fail'}}
    count, score = w.scores(alt)['yuanbao']
    check((count, score) == ('0/3/9', '77.6–97.2'), 'counterfactual')

    masked = block
    for name, label in LABELS.items():
        masked = masked.replace(w.PRODUCTS[name], label)
    check(masked in (HERE / 'reviewed-report.md').read_text('utf8'), 'anonymous score table')
    revised = (w.ROOT / 'reports/2026-12-17-reviewed.md').read_text('utf8')
    check(block in revised and score in revised, 'revised score table or sensitivity')
    check((HERE / 'inputs.md').read_text('utf8') == cloud_page(w, old), 'input links')
    invalid, = read(w.D / 'invalid-attempts.json')
    check(invalid['invalid_attempt'] not in diag and
          diag[invalid['valid_attempt']]['run_id'] == invalid['logical_run'], 'replacement')
    error = read(w.F / 'evidence/T04-yuanbao-3/round2/export-error.json')
    check(error['code'] == error['same_card_retry']['code'] == 'AccessDenied', 'export')
    folder = w.F / 'evidence/T05-dsh-1/round1'
    files = {ev.get('direct_file') for ev in read(folder / 'visible-events.json')['calls']}
    check({'primary.json', 'backup.csv'} <= files, 'DSH reads')
    check(csvrows(folder / 'items.csv') == csvrows(w.ROOT / 'cases/T05/inputs/backup.csv'),
          'DSH output')


def cloud_page(w, old):
    table = w.index(w.P / 'item-map.csv')
    lines = ['# 元宝 18 项输入核对', '', '每份记录的 `actual_input_scope` 都只覆盖上传源。云端副本是否改动，仍无法确认。02 号只核对了数量。', '',
             '| 场次 | 轮次 | 判据 | 上传源 |', '|---|---|---|---|']
    links = set()
    for k, r in sorted(old.items()):
        run, turn, item = k
        if r['status'] != 'unknown' or 'yuanbao' not in run or '输入前后' not in r['source']:
            continue
        path, = [w.P / p for p in json.loads(table[k]['evidence_files']) if p.endswith('comparison.json')]
        rec = read(path)
        w.check(rec['actual_input_scope'] == 'uploaded-source-only; no cloud copy proof'
                and rec['input_comparison'] and all(v is True for v in rec['input_comparison'].values()), k)
        link = path.relative_to(w.ROOT).as_posix()
        links.add(link)
        lines.append(f'| {run} | {turn} | {item} | [比对一致](../../../{link}) |')
    w.check(len(links) == 18 and len(lines) == 24, '18 source checks')
    return '\n'.join(lines) + '\n'
