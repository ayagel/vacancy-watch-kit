#!/usr/bin/env python3
"""tasklog — единый журнал запусков запланированных задач (контролёр, 2026-11-26).

Каждая задача пишет в него СТАТУС и ОШИБКИ; контролёр читает и добивается исправления.
Файл: references/task-log/ГГГГ-ММ.jsonl (по строке на событие). Пишет только этот скрипт.

  start  <задача> --mode scheduled|manual|full|...        начало запуска, печатает run_id
  note   <задача> --run ID --level info|warn|error "текст"
  miss   <задача> --run ID --object "ВкусВилл/счётчик" --reason "причина"     непроверенный объект
  end    <задача> --run ID --status ok|partial|failed --summary "N из M; ..."  конец; без end запуск = оборван
  report [--days 3]                                        для контролёра: что не так по каждой задаче
  open                                                     незакрытые miss/error последнего запуска каждой задачи

Причина пропуска (miss.reason) принимается только техническая: сеть, сертификат, 403/блокировка, пустой ответ
после трёх попыток, устройство недоступно, лимит сессии (с продолжением). «Не успел», «сокращённый», «закрыто
другим источником», «по плейбуку мало» — записываются с флагом non_technical=true и попадают в report как находка.
"""
import json, sys, os, re, datetime, uuid, glob

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.environ.get('TASKLOG_DIR') or os.path.join(HERE, 'task-log')
MSK = datetime.timezone(datetime.timedelta(hours=3))
BAD = re.compile(r'не\s*успе|сокращ|не\s*хватил|времен|по плейбуку|закрыт[оа]?\s+(другим|через|hh)|не\s*открыва|не\s*обходил|пропустил|забыл|лень|мало вакансий', re.I)
GOOD = re.compile(r'сет[ьи]|сертификат|cert|403|40[0-9]|50[0-9]|блокир|captcha|капч|таймаут|timeout|пуст\w* ответ|3 попыт|три попыт|устройств\w* (недоступ|офлайн)|mac спит|спит|лимит (сессии|контекста)|продолжени|api изменил|вход|логин', re.I)

def now(): return datetime.datetime.now(MSK)
def fpath(ts=None): return os.path.join(LOG, (ts or now()).strftime('%Y-%m') + '.jsonl')

def write(rec):
    os.makedirs(LOG, exist_ok=True)
    rec['ts'] = now().isoformat(timespec='seconds')
    with open(fpath(), 'a', encoding='utf-8') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')

def read_all(days=None):
    out = []
    for p in sorted(glob.glob(os.path.join(LOG, '*.jsonl'))):
        for line in open(p, encoding='utf-8'):
            line = line.strip()
            if not line: continue
            try: r = json.loads(line)
            except Exception: out.append({'event': 'corrupt', 'raw': line[:120]}); continue
            out.append(r)
    if days is not None:
        lim = (now() - datetime.timedelta(days=days)).isoformat()
        out = [r for r in out if r.get('ts', '9') >= lim]
    return out

def arg(a, k, d=None): return a[a.index(k) + 1] if k in a else d

def runs(recs):
    R = {}
    for r in recs:
        rid = r.get('run')
        if not rid: continue
        R.setdefault(rid, {'task': r.get('task'), 'run': rid, 'start': None, 'end': None, 'notes': [], 'miss': []})
        e = r.get('event')
        if e == 'start': R[rid]['start'] = r
        elif e == 'end': R[rid]['end'] = r
        elif e == 'note': R[rid]['notes'].append(r)
        elif e == 'miss': R[rid]['miss'].append(r)
    return sorted(R.values(), key=lambda x: (x['start'] or x['end'] or {}).get('ts', ''))

def cmd(a):
    c = a[0]
    if c == 'start':
        rid = now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:4]
        write({'event': 'start', 'task': a[1], 'run': rid, 'mode': arg(a, '--mode', 'manual')}); print(rid)
    elif c == 'note':
        write({'event': 'note', 'task': a[1], 'run': arg(a, '--run'), 'level': arg(a, '--level', 'info'), 'text': a[-1]}); print('OK')
    elif c == 'miss':
        reason = arg(a, '--reason', '')
        obj = arg(a, '--object', '')
        if not obj.strip() or obj.strip() == '?':
            print('FAIL: miss требует конкретный --object (не «?»)'); sys.exit(1)
        if not reason.strip():
            print('FAIL: miss требует непустую --reason'); sys.exit(1)
        bad = bool(BAD.search(reason)) or not GOOD.search(reason)
        write({'event': 'miss', 'task': a[1], 'run': arg(a, '--run'), 'object': obj, 'reason': reason, 'non_technical': bad})
        print('ЗАПИСАНО, причина НЕ техническая — объект надо проверить, а не пропустить' if bad else 'OK')
    elif c == 'end':
        st = arg(a, '--status', 'ok')
        rid = arg(a, '--run')
        rr = [x for x in runs(read_all()) if x['run'] == rid]
        if not rr or not rr[0]['start']:
            print('FAIL: неизвестный run или нет start'); sys.exit(1)
        if rr[0]['end']:
            print('FAIL: у run уже есть end'); sys.exit(1)
        nmiss = len(rr[0]['miss']) if rr else 0
        if st == 'ok' and nmiss: print('FAIL: статус ok, но есть miss (%d) — ставь partial' % nmiss); sys.exit(1)
        if st in ('partial', 'failed') and not nmiss and not (rr and any(n.get('level') == 'error' for n in rr[0]['notes'])):
            print('FAIL: partial/failed без единого miss или error — укажи, что именно не сделано'); sys.exit(1)
        write({'event': 'end', 'task': a[1], 'run': rid, 'status': st, 'summary': arg(a, '--summary', '')}); print('OK')
    elif c in ('report', 'open'):
        days = int(arg(a, '--days', '3')) if c == 'report' else 3
        recs = read_all(days if c == 'report' else None)
        by = {}
        for r in runs(recs): by.setdefault(r['task'], []).append(r)
        n = 0
        for t, rs in sorted(by.items()):
            last = rs[-1]
            lines = []
            for r in (rs if c == 'report' else [last]):
                s = r['start'] or {}; e = r['end']
                st = e['status'] if e else 'ОБОРВАН (нет end)'
                flag = st != 'ok'
                bad = [m for m in r['miss'] if m.get('non_technical')]
                errs = [x for x in r['notes'] if x.get('level') in ('warn', 'error')]
                if c == 'report' or flag or r['miss'] or errs:
                    lines.append(f"  {s.get('ts','?')[:16]} {s.get('mode','?')}: {st}" + (f" — {e.get('summary','')}" if e else ''))
                    for m in r['miss']: lines.append(f"    miss{' [НЕ ТЕХНИЧЕСКАЯ]' if m.get('non_technical') else ''}: {m['object']} — {m['reason']}"); n += 1
                    for x in errs: lines.append(f"    {x['level']}: {x['text']}"); n += 1
                    if not e: n += 1
            if lines: print(t); print('\n'.join(lines))
        if c == 'open': print('открытых пунктов:', n)
    else: print(__doc__); sys.exit(2)

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    cmd(a)
