"""Extract only this diagnostic's observable WorkBuddy calls and public final answers."""
import json
import re
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'diagnostic-v1.2-20261202'
if not OUT.exists(): OUT=ROOT/'runs/diagnostic-v1.2-20261202'
NAMES={'actions.csv','brief.md','actions-r2.csv','brief-r2.md','meeting-a.txt','meeting-b.txt'}


def text(content):
    if isinstance(content,str):return content
    if isinstance(content,list):return '\n'.join(b.get('text','') for b in content if isinstance(b,dict) and b.get('type') in ['text','output_text'])
    return ''


def main():
    summaries={}
    for f in (Path.home()/'.workbuddy/projects').glob('*/*.jsonl'):
        run=None;turns=[];calls={}
        for line in f.open(encoding='utf-8-sig',errors='replace'):
            try:r=json.loads(line)
            except ValueError:continue
            kind=r.get('type')
            if kind=='message' and r.get('role')=='user':
                content=json.dumps(r.get('content'),ensure_ascii=False)
                ids=set(re.findall(r'D04-workbuddy-[AB][12](?:-attempt[23])?',content))
                if not run and len(ids)==1 and 'diagnostic-inputs-20261202' in content:run=ids.pop()
                if run:turns.append(dict(sent=r.get('timestamp'),calls=[]))
            if not run or not turns:continue
            turn=turns[-1]
            if kind=='function_call':
                p=r.get('arguments',{})
                if isinstance(p,str):
                    try:p=json.loads(p)
                    except ValueError:p={}
                path=str(p.get('file_path',p.get('path','')))
                basename=re.split(r'[\\/]',path)[-1]
                command=str(p.get('command',''))
                c=dict(tool=r.get('name'),time=r.get('timestamp'),call_id=r.get('callId'),file=basename if basename in NAMES else None)
                if path.endswith('SKILL.md'):c['skill']=re.split(r'[\\/]',path)[-2]
                if run in path and basename in NAMES and r.get('name') in ['Write','Edit']:
                    c['declared_output']=True
                    body=p.get('content',p.get('new_string',''))
                    if isinstance(body,str):c['submitted_content']=body
                if r.get('name')=='Bash':
                    c['command_file_mentions']=[n for n in sorted(NAMES) if n in command]
                    c['command_token_mentions']={s:s in command for s in ['小周','小陈','2026-12-02','2026-12-04']}
                    if run in command and c['command_file_mentions'] and not re.search(r'(?i)password|authorization|cookie|api[_-]?key|bearer',command):
                        c['observable_command']=command
                turn['calls'].append(c);calls[r.get('callId')]=c
                turn.pop('completed',None)
            if kind=='function_call_result' and r.get('callId') in calls:
                calls[r['callId']]['result_status']=r.get('status')
                calls[r['callId']]['result_at']=r.get('timestamp')
                c=calls[r['callId']]
                if c.get('observable_command') or (c.get('file') in NAMES and c['tool']=='Read'):
                    result=r.get('content',r.get('output',r.get('result','')))
                    if isinstance(result,dict):result=result.get('text','')
                    elif isinstance(result,list):result=text(result)
                    if isinstance(result,str):c['observable_result']=result[:16000]
            if kind=='message' and r.get('role')=='assistant' and r.get('status')=='completed':
                body=text(r.get('content'))
                if body:turn.update(completed=r.get('timestamp'),visible_final=body)
        if run and turns:
            (OUT/'runs'/run/'native-receipt.json').write_text(json.dumps(turns,ensure_ascii=False,indent=2),'utf-8')
            provenance=dict(source_type='WorkBuddy local JSONL',source_basename=f.name,source_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),selection='Only this diagnostic user turns, observable function calls/results and public final messages; no private reasoning or unrelated chats',not_full_internal_trace=True)
            (OUT/'runs'/run/'native-provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),'utf-8')
            summaries[run]=[dict(sent=t['sent'],completed=t.get('completed'),tools=len(t['calls'])) for t in turns]
    print(json.dumps(summaries,ensure_ascii=True))


if __name__=='__main__':main()
