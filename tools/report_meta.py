#!/usr/bin/env python3
"""Создаёт проверяемый след отчёта перед отправкой в чат."""
import argparse, datetime, hashlib, json, os, re
from pathlib import Path
MSK=datetime.timezone(datetime.timedelta(hours=3)); HERE=Path(__file__).resolve().parent

def report_details(text):
 blocks=re.findall(r'^ {0,3}##[ \t]+(.+?)\s*$', text, re.MULTILINE)
 links=re.findall(r'(?<!!)\]\((?:[^()\n]|\([^()\n]*\))+\)', text)
 return blocks, len(links)

def main():
 p=argparse.ArgumentParser(); p.add_argument('--task',required=True); p.add_argument('--file',required=True); p.add_argument('--gate',required=True); p.add_argument('--summary',required=True)
 p.add_argument('--blocks',help='совместимость со старыми вызовами; блоки берутся из файла'); p.add_argument('--links',type=int,help='совместимость со старыми вызовами; ссылки считаются по файлу'); a=p.parse_args()
 src=Path(a.file).resolve()
 if not src.is_file(): raise SystemExit('FAIL: файл отчёта не найден')
 content=src.read_bytes(); blocks,links=report_details(content.decode('utf-8'))
 if not blocks: raise SystemExit('FAIL: в отчёте нет блоков с заголовками второго уровня')
 d=HERE/'report-meta'; d.mkdir(exist_ok=True); day=datetime.datetime.now(MSK).strftime('%Y-%m-%d')
 out={'task':a.task,'date':day,'gate':a.gate,'summary':a.summary,'blocks':blocks,'links':links,'file':str(src),'sha256':hashlib.sha256(content).hexdigest()}
 target=d/f'{a.task}-{day}.json'; tmp=target.with_suffix('.tmp'); tmp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); os.replace(tmp,target); print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
