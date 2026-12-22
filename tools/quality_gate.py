#!/usr/bin/env python3
"""Машинная приёмка quality-controller.

preflight --run ID  проверяет, что текущий аудит корректно начат, и выявляет
                    испорченные записи tasklog;
watchdog             проверяет, что контролёр не устарел больше четырёх суток;
snapshot             компактный ввод для модели вместо полного state/run-log.
"""
import argparse, datetime, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
MSK = datetime.timezone(datetime.timedelta(hours=3))

def now(): return datetime.datetime.now(MSK)
def read_json(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def records():
    out=[]
    for path in sorted((HERE/'task-log').glob('*.jsonl')):
        for line in path.read_text(encoding='utf-8').splitlines():
            try: out.append(json.loads(line))
            except json.JSONDecodeError: out.append({'event':'corrupt','raw':line[:80]})
    return out
def runs(rs):
    out={}
    for r in rs:
        rid=r.get('run')
        if not rid: continue
        q=out.setdefault(rid, {'start':None,'end':None,'miss':[],'task':r.get('task')})
        if r.get('event')=='start': q['start']=r
        elif r.get('event')=='end': q['end']=r
        elif r.get('event')=='miss': q['miss'].append(r)
    return out
def issues(rs):
    bad=[]
    for r in rs:
        if r.get('event')=='corrupt': bad.append('повреждённая JSONL-строка')
        if r.get('event')=='miss' and (not str(r.get('object','')).strip() or r.get('object')=='?' or not str(r.get('reason','')).strip()):
            bad.append('некорректный miss: object/reason обязательны')
    for rid,r in runs(rs).items():
        if r['end'] and not r['start']: bad.append(f'{rid}: end без start')
        if r['end'] and r['end'].get('status')=='ok' and r['miss']: bad.append(f'{rid}: ok при наличии miss')
    return bad
def output(ok, problems, extra=None):
    value={'ok':ok,'problems':problems,**(extra or {})}; print(json.dumps(value,ensure_ascii=False))
    return 0 if ok else 1
def preflight(run):
    rs=records(); rr=runs(rs).get(run)
    # Старые записи могут быть испорчены до введения строгой схемы. Они остаются
    # находкой в snapshot, но не должны блокировать новый аудит, который сможет
    # их разобрать и закрыть.
    problems=issues([r for r in rs if r.get('run')==run])
    if not rr or not rr['start'] or rr['task']!='quality-controller': problems.append('нет start текущего quality-controller')
    return output(not problems,problems,{'run':run})
def watchdog(max_age):
    current_time = now()
    today = current_time.date()
    problems = []
    try:
        state = read_json(SKILL/'state.json')
        state_date = datetime.date.fromisoformat(state['last_run_date'])
        if state_date > today:
            raise ValueError('future date')
    except (KeyError, OSError, TypeError, ValueError):
        state_date = None
        problems.append('state.last_run_date отсутствует или неверен')

    completed = []
    controller_records = [r for r in records() if r.get('task') == 'quality-controller']
    for run in runs(controller_records).values():
        start, end = run['start'], run['end']
        if not start or not end or end.get('status') not in ('ok', 'partial'):
            continue
        try:
            started_at = datetime.datetime.fromisoformat(start['ts'])
            ended_at = datetime.datetime.fromisoformat(end['ts'])
            if started_at.tzinfo and ended_at.tzinfo and started_at <= ended_at <= current_time:
                completed.append(ended_at.astimezone(MSK).date())
        except (KeyError, TypeError, ValueError):
            continue

    last_completed_date = max(completed, default=None)
    if last_completed_date is None:
        problems.append('нет корректной пары start/end завершённого аудита в tasklog')
    elif state_date is not None and last_completed_date > state_date:
        problems.append('последний завершённый аудит новее отметки в state')

    age = (today - last_completed_date).days if last_completed_date else 999
    if last_completed_date and age > max_age:
        problems.append(f'нет завершённого аудита {age} дн. (порог {max_age})')
    return output(not problems, problems, {
        'last_run_date': last_completed_date.isoformat() if last_completed_date else None,
        'state_date': state_date.isoformat() if state_date else None,
        'age_days': age,
    })
def snapshot():
    state=read_json(SKILL/'state.json'); active=[]
    for key,v in state.get('open_findings',{}).items():
        if 'закрыто' not in str(v.get('status','')).lower(): active.append({'id':key,'count':v.get('count'),'status':v.get('status')})
    output(True,[],{'last_run_date':state.get('last_run_date'),'active_findings':active,'tasklog_problems':issues(records())})
if __name__=='__main__':
    p=argparse.ArgumentParser(); s=p.add_subparsers(required=True, dest='cmd')
    x=s.add_parser('preflight'); x.add_argument('--run',required=True)
    x=s.add_parser('watchdog'); x.add_argument('--max-age-days',type=int,default=4)
    s.add_parser('snapshot'); a=p.parse_args()
    code=preflight(a.run) if a.__dict__.get('run') else watchdog(a.max_age_days) if a.cmd=='watchdog' else snapshot()
    sys.exit(code)
