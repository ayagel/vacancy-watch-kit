#!/usr/bin/env python3
"""Переносит закрытые находки из рабочего state в архив, не теряя историю."""
import datetime, json, os
from pathlib import Path
HERE=Path(__file__).resolve().parent; STATE=HERE.parent/'state.json'; ARCHIVE=HERE/'closed-findings'
def main():
 s=json.loads(STATE.read_text(encoding='utf-8')); closed={}; active={}
 for k,v in s.get('open_findings',{}).items(): (closed if 'закрыто' in str(v.get('status','')).lower() else active)[k]=v
 if closed:
  ARCHIVE.mkdir(exist_ok=True); p=ARCHIVE/(datetime.date.today().strftime('%Y-%m')+'.jsonl')
  with p.open('a',encoding='utf-8') as f:
   for k,v in closed.items(): f.write(json.dumps({'id':k,'closed_at':datetime.date.today().isoformat(),'finding':v},ensure_ascii=False)+'\n')
 s['open_findings']=active; tmp=STATE.with_suffix('.json.tmp'); tmp.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); os.replace(tmp,STATE)
 print(json.dumps({'archived':len(closed),'active':len(active)},ensure_ascii=False))
if __name__=='__main__': main()
