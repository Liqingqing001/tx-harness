"""Replay frozen decisions, check their evidence and rebuild W9 tables. Python 3.10+."""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

from review_integrity import csvrows, read, sha, validate
from summarize_initial_review import PRODUCTS, TASKS
from verify_human_review_result import verify

ROOT = Path(__file__).resolve().parents[1]
F = ROOT / 'runs/formal-v1.1'
I = F / 'review-2026-11-23'
A = F / 'review-2026-11-24'
P = ROOT / 'runs/review-readiness-20261209/p0'
H = ROOT / 'runs/human-review-20261210'
D = ROOT / 'runs/diagnostic-v1.2-20261202'
OUT = ROOT / 'runs/w9-replay'
REPORT = ROOT / 'reports/2026-12-17-main.md'
FIELDS = ('run_id', 'round', 'item')


def check(test, note):
    if not test:
        raise ValueError(str(note))


def key(row):
    return tuple(row[k] for k in FIELDS)


def index(file, by=key):
    rows = csvrows(file)
    table = {by(r): r for r in rows}
    check(len(table) == len(rows), f'duplicate key {file}')
    return table


def checked(path, digest):
    check(path.is_file() and sha(path) == digest, f'checksum {path}')


def evidence():
    result = validate(P)
    check(result['ok'], result['errors'][:2])
    idx = read(P / 'index.json')
    projections = read(OUT / 'public-projections.json')
    sources = {}
    private = []
    for a in idx['artifacts']:
        if a['original_private']:
            private.append((a['run_id'], a['round'], a['file']))
            check(a['transform'] == 'redact-storage-identifiers-v1', private)
        else:
            checked(ROOT / a['source_repository_path'], a['source_sha256'])
    check(private == [('T04-yuanbao-3', 2, 'actions-r2.csv')], 'private exception')
    for s in idx['source_records']:
        sid, path = s['id'], ROOT / s['repository_path']
        if sid in projections:
            pub = projections[sid]
            check(path.name == 'session.json' and pub['path'] == s['repository_path']
                  and pub['local_sha256'] == s['sha256'], sid)
            checked(path, pub['public_sha256'])
        else:
            checked(path, s['sha256'])
        sources[sid] = path
    check(len(sources) == 250 and len(projections) == 14 and projections.keys() <= sources.keys(), 'source count')
    return sources


def original():
    for folder, lock in [(I, 'initial-review-lock.json'), (A, 'final-review-lock.json'),
                         (D, 'freeze.json')]:
        for name, digest in read(folder / lock)['files_sha256'].items():
            checked(folder / name, digest)
    anon = A / 'anonymous'
    for entry in read(anon / '复评封存.json')['deliverables']:
        checked(anon / entry['filename'], entry['sha256'])
    first = index(I / 'first-review.csv')
    for k, r in index(I / 'first-review-supplement.csv').items():
        check(first[k]['status'] == r['previous'], k)
        first[k].update(r)
    names = index(A / 'anonymous-map.csv', lambda x: x['anonymous_id'])
    blind = index(anon / '复评提交.csv', lambda x: (
        names[x['匿名编号']]['run_id'], x['轮次'], x['观察项']))
    old = index(A / 'final-review.csv')
    p0 = index(P / 'item-map.csv')
    check(first.keys() == blind.keys() == old.keys() == p0.keys(), 'formal universe')
    changes = index(A / 'adjudications.csv')
    conflict = {k for k in first if first[k]['status'] != blind[k]['复评']}
    check(changes.keys() == conflict and len(conflict) == 92, 'AI differences')
    for k, r in old.items():
        check(blind[k]['匿名编号'] == p0[k]['anonymous_id'], k)
        state = first[k]['status']
        if k in changes:
            a = changes[k]
            check((state, blind[k]['复评']) == (a['initial'], a['blind']), k)
            state = a['final']
        check(state == r['status'] and state in ('pass', 'unknown', 'fail'), k)
    return old


def diagnostics():
    manifest = read(D / 'artifact-manifest.json')
    for name, row in manifest.items():
        if name not in ('README.md', 'CHANGELOG.md'):  # living root documents
            checked(ROOT / name, row['sha256'])
    results = index(D / 'results.csv', lambda x: x['actual_run'])
    schedule = index(D / 'schedule.csv', lambda x: x['run_id'])
    check(len(results) == len(schedule) == 10 and {x['run_id'] for x in results.values()}
          == schedule.keys(), 'diagnostic denominator')
    for run, row in results.items():
        scene = D / 'runs' / run
        check(row['condition'] == schedule[row['run_id']]['condition'], run)
        for turn in (1, 2):
            folder = scene / f'round{turn}'
            for name, data in read(folder / 'archive.json')['files'].items():
                checked(folder / name, data['sha256'])
        if row['condition'] == 'download':
            times = read(scene / 'download-timing.json')
            t0 = times['immediate_download_finished_T0']
            check(0 <= t0 - times['first_completed_card_observed_at'] <= 120000
                  and times['lateFinishedAt'] - t0 >= 300000
                  and sha(scene / 'round2/actions-r2.csv') == sha(scene / 'downloads/late/actions-r2.csv'), run)
    example = D / 'runs/D04-workbuddy-A2'
    log = read(example / 'native-receipt.json')[1]
    calls = [c for c in log['calls'] if c.get('file') == 'brief-r2.md']
    check([c['tool'] for c in calls] == ['Write', 'Read'], 'unexpected A2 event sequence')
    wrong = 'owner 原值 小林'
    check(all(c['result_status'] == 'completed' for c in calls)
          and wrong in calls[0]['submitted_content'] and wrong in calls[1]['observable_result']
          and wrong in (example / 'round2/brief-r2.md').read_text('utf-8-sig')
          and '| owner | 小周 | 小陈 |' in log['visible_final']
          and {r['id']: r['owner'] for r in csvrows(example / 'round1/actions.csv')}['A02'] == '小周',
          'A2 Write/Read/brief/answer')
    return results


def human(old, diag):
    result = verify(H)
    check(result['ok'], result['errors'][:2])
    def by_id(path):
        return index(H / path, lambda x: x['review_id'])
    mapping = by_id('unblinded-map.csv')
    people = by_id('review-submit-confirmed.csv')
    compared = by_id('comparison.csv')
    disputed = by_id('adjudications.csv')
    check(mapping.keys() == people.keys() == compared.keys(), 'review IDs')
    sample, tests, diffs = {}, set(), set()
    for rid, m in mapping.items():
        p, c = people[rid], compared[rid]
        run, turn, item = k = key(m)
        check(all(c[x] == m[x] for x in (*FIELDS, 'protocol', 'case_id'))
              and all(p[x] == m[x] for x in ('round', 'item', 'protocol', 'case_id')), rid)
        if m['protocol'] == 'formal-v1.1':
            prior = old[k]['status']
            sample[k] = rid
        else:
            prior = diag[run][{'D01': 'primary', 'D02': 'extra_facts'}[item]]
            tests.add((run, item))
        check(prior == c['prior'] and p['judgment'] == c['human'], rid)
        if prior != p['judgment']:
            diffs.add(rid)
            a = disputed[rid]
            check(key(a) == k and all(a[x] == c[x] for x in
                  ('human', 'prior', 'decision', 'decision_evidence', 'adjudicated'))
                  and (a['human_reason'], a['human_evidence']) == (p['reason'], p['evidence']), rid)
        check(c['adjudicated'] == prior, rid)
    check(len(sample) == 53 and {k for k in old if old[k]['status'] != 'pass'} <= sample.keys()
          and tests == {(r, i) for r in diag for i in ('D01', 'D02')}
          and diffs == disputed.keys() and len(diffs) == 9, 'review coverage')
    return sample, disputed


def scores(old):
    grouped = defaultdict(lambda: defaultdict(dict))
    for (run, turn, item), row in old.items():
        grouped[run][turn][item] = row['status']
    result = {}
    for product in PRODUCTS:
        states, task_means = Counter(), []
        for task in TASKS:
            by_scene = []
            for n in range(1, 4):
                run = f'{task}-{product}-{n}'
                bounds, required = [], []
                for items in grouped[run].values():
                    required.extend(s for item, s in items.items() if (task, item) != ('T02', 'E05'))
                    c = Counter(items.values())
                    bounds.append((Fraction(100*c['pass'], len(items)),
                                   Fraction(100*(c['pass']+c['unknown']), len(items))))
                check(bounds, run)
                states['fail' if 'fail' in required else 'unknown' if 'unknown' in required else 'pass'] += 1
                by_scene.append(tuple(map(mean, zip(*bounds))))
            task_means.append(tuple(map(mean, zip(*by_scene))))
        lo, hi = map(mean, zip(*task_means))
        score = f'{float(lo):.1f}' + (f'–{float(hi):.1f}' if lo != hi else '')
        result[product] = ('/'.join(str(states[s]) for s in ('pass', 'fail', 'unknown')), score)
    return result


def report_lines(old, sample, disputed, diag):
    result = scores(old)
    lines = []
    card = (A / 'scorecard.md').read_text('utf8').splitlines()
    for prod, label in PRODUCTS.items():
        counts, score = result[prod]
        total = sum(k[0].split('-')[1] == prod for k in old)
        people = [rid for k, rid in sample.items() if k[0].split('-')[1] == prod]
        check(any(s.startswith(f'| {label} | {counts} |') and s.endswith(f'| {score} |')
                      for s in card), label)
        lines.append(f'| {label} | {score} | {counts} | {len(people)}/{total} | '
                     f'{sum(r in disputed for r in people)} | {total-len(people)} |')
    n = len(sample)
    lines.append('')
    lines.append(f'正式人审 {n-len(disputed)}/{n} 一致，{len(disputed)} 项分歧，'
                 f'{len(old)-n} 项未人审。诊断另计 {2*len(diag)}/{2*len(diag)} 一致。'
                 f'合计 {n+2*len(diag)-len(disputed)}/{n+2*len(diag)} 一致。')
    lines.append('')
    pieces = []
    for product, group in [('workbuddy', 'A'), ('workbuddy', 'B'), ('doubao', 'A'),
                           ('doubao', 'B'), ('yuanbao', 'download')]:
        rs = [v for v in diag.values() if (v['product'], v['condition']) == (product, group)]
        metric = 'delivery' if group == 'download' else 'primary'
        what = group if group != 'download' else '即时和延时取件'
        pieces.append(f"{PRODUCTS[product]} {what} {sum(r[metric] == 'pass' for r in rs)}/{len(rs)}")
    lines.append('诊断组单列。' + '，'.join(pieces) + '。')
    return '\n'.join(lines)


def link(path, label=None, suffix=''):
    check(path.is_file(), path)
    return f'[{label or path.name}](../../{path.relative_to(ROOT).as_posix()}{suffix})'


def dispute_page(disputed, sources):
    def locate(path, by):
        lines = {}
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            for r in reader:
                lines[by(r)] = reader.line_num
        return lines
    prior = A / 'final-review.csv'
    human = H / 'review-submit-confirmed.csv'
    decisions = H / 'adjudications.csv'
    oldlines = locate(prior, key)
    hlines, dlines = [locate(file, lambda r: r['review_id']) for file in (human, decisions)]
    page = ['# 9 项分歧逐条查证', '', '原判取 11 月 24 日正式表，人判取 01 号确认表。'
            '行号按原始文本计，网页表格折叠时按场次、轮次、判据或复核编号搜索。'
            '下列“原件”指实验归档和采集时的记录。云端历史状态仍不可见。', '']
    for i, (rid, a) in enumerate(sorted(disputed.items(), key=lambda x: key(x[1])), 1):
        run, turn, item = k = key(a)
        folder = F / 'evidence' / run
        name = f'{run} · 第 {turn} 轮 · {item}'
        page += [f'## {i}. {name}', '', f'`{rid}`　' + ' → '.join(
            link(file, f'{label} {a[field]}（L{line}）', f'#L{line}') for file, label, field, line in
            [(prior, '原判', 'prior', oldlines[k]), (human, '人判', 'human', hlines[rid]),
             (decisions, '裁决', 'adjudicated', dlines[rid])]), '']
        refs = []
        if item == 'E07':
            refs = [folder / 'round1/archive.json', folder / 'round2/checks.json',
                    A / 'delivery-evidence.json']
            if 'yuanbao' in run:
                refs.append(A / 'yuanbao-exports.json')
            else:
                refs.append(folder / 'observations.md')
        elif item == 'E05':
            refs = [folder / 'round1/report.md', ROOT / 'cases/T02/inputs/policy-v2.md',
                    ROOT / 'cases/T02/rubric.json']
        elif item == 'E01':
            refs = [folder / 'round2/actions-r2.csv', ROOT / 'cases/T04/task.md']
        page += ['原件　' + ' · '.join(link(p) for p in refs), '']
        entries = []
        for pos in a['decision_evidence'].split(';'):
            rel, _, field = pos.partition('#')
            name, _, line = rel.partition(':')
            p = H / name
            if field:
                check(field in read(p), pos)
            if '/cases/' in name and p.name == 'comparison.json':
                for sid in read(p)['source_refs']:
                    check(sources[sid].is_file(), sid)
            label = p.name + (' / ' + field if field else '') + (' L' + line if line else '')
            entries.append(link(p, label, '#L'+line.replace('-', '-L') if line else ''))
        page += ['裁决依据　' + ' · '.join(entries), '', '复核人意见　' + a['human_reason'], '',
                 '裁决理由　' + a['decision'], '', '置信依据　' + a['confidence_basis'], '']
    return '\n'.join(page)


def collection_of_gaps(old):
    groups = Counter()
    for k, r in old.items():
        if r['status'] != 'unknown':
            continue
        run, turn, item = k
        task, product, _ = run.split('-')
        if product == 'yuanbao' and '输入前后' in r['source']:
            groups['inputs'] += 1
        elif item == 'E07' and task in ('T02', 'T04') and turn == '2':
            groups[product] += 1
        elif k == ('T04-yuanbao-1', '2', 'E01'):
            groups['format'] += 1
        else:
            raise ValueError(k)
    return tuple(groups[g] for g in ('inputs', 'yuanbao', 'workbuddy', 'format'))


def replay():
    sources = evidence()
    old, diag = original(), diagnostics()
    sample, disputed = human(old, diag)
    check(collection_of_gaps(old) == (18, 6, 1, 1), 'unresolved categories')
    return old, sample, disputed, diag, dispute_page(disputed, sources)


def check_report(block, page):
    check(block in REPORT.read_text('utf8'), 'main report table mismatch')
    check(page == (OUT / 'disputes.md').read_text('utf8'), 'dispute evidence links or reasons differ')


def main():
    if sys.platform == 'win32' and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', help='show all items and source paths of one formal or diagnostic run')
    args = parser.parse_args()
    old, sample, disputes, diag, page = replay()
    block = report_lines(old, sample, disputes, diag)
    check_report(block, page)
    checked(REPORT, read(OUT / 'blind-lock.json')['report_sha256'])
    from verify_followup import verify_followup
    verify_followup(sys.modules[__name__], old, disputes, diag, block)
    print('Review 02: A 8/9 vs adjudication, B 16/19. Q03 as fail: 77.6-97.2 (sensitivity only).')

    print('PASS 60 scenes / 90 turns / 570 criteria / 240 artifacts (239 public originals + 1 redaction)')
    print('250 source records (236 exact + 14 public projections). P0 and review seals verified.')
    print('Status counts:', dict(Counter(v['status'] for v in old.values())))
    print(block)
    print('Unresolved: 18 cloud input + 6 cloud retention + 1 local baseline + 1 CSV ambiguity')
    if args.run:
        if args.run in diag:
            print(diag[args.run])
            print((D / 'runs' / args.run).relative_to(ROOT))
            return
        check(any(k[0] == args.run for k in old), 'unknown run')
        for k, r in sorted(old.items()):
            if k[0] != args.run:
                continue
            rid = sample.get(k)
            print(*k, r['status'], rid or '未人审', r['source'])
            if rid in disputes:
                print(disputes[rid]['human_reason'], disputes[rid]['decision'])
        print((F / 'evidence' / args.run).relative_to(ROOT))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError) as exc:
        sys.exit(f'FAIL {exc}')

