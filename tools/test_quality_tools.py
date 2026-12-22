#!/usr/bin/env python3
"""Регресс-тесты строгого журнала и quality gate; рабочие журналы не меняют."""
import datetime, importlib.util, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('quality_gate',HERE/'quality_gate.py'); gate=importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)

class QualityToolsTest(unittest.TestCase):
 def test_preflight_checks_only_current_run(self):
  old=gate.records
  gate.records=lambda:[
   {'event':'miss','run':'legacy','object':'?','reason':''},
   {'event':'start','task':'quality-controller','run':'now'},
  ]
  try: self.assertEqual(0,gate.preflight('now'))
  finally: gate.records=old

 def test_preflight_rejects_bad_current_miss(self):
  old=gate.records
  gate.records=lambda:[
   {'event':'start','task':'quality-controller','run':'now'},
   {'event':'miss','task':'quality-controller','run':'now','object':'?','reason':''},
  ]
  try: self.assertEqual(1,gate.preflight('now'))
  finally: gate.records=old

 def test_watchdog_detects_stale_completed_run_even_with_fresh_state(self):
  today = datetime.datetime(2026, 12, 19, 14, tzinfo=gate.MSK)
  old = (today - datetime.timedelta(days=7)).isoformat()
  records = [
   {'event':'start','task':'quality-controller','run':'old','ts':old},
   {'event':'end','task':'quality-controller','run':'old','ts':old,'status':'ok'},
   {'event':'start','task':'quality-controller','run':'current','ts':today.isoformat()},
   {'event':'end','task':'quality-controller','run':'orphan','ts':today.isoformat(),'status':'ok'},
  ]
  with patch.object(gate,'now',return_value=today), patch.object(gate,'records',return_value=records), patch.object(gate,'read_json',return_value={'last_run_date':'2026-12-19'}):
   self.assertEqual(1,gate.watchdog(4))

 def test_watchdog_accepts_fresh_completed_partial_audit(self):
  today = datetime.datetime(2026, 12, 19, 14, tzinfo=gate.MSK)
  yesterday = (today - datetime.timedelta(days=1)).isoformat()
  records = [
   {'event':'start','task':'quality-controller','run':'completed','ts':yesterday},
   {'event':'end','task':'quality-controller','run':'completed','ts':yesterday,'status':'partial'},
  ]
  with patch.object(gate,'now',return_value=today), patch.object(gate,'records',return_value=records), patch.object(gate,'read_json',return_value={'last_run_date':'2026-12-18'}):
   self.assertEqual(0,gate.watchdog(4))

 def test_tasklog_rejects_empty_miss_and_accepts_technical_one(self):
  with tempfile.TemporaryDirectory() as d:
   env={**os.environ,'TASKLOG_DIR':d}; script=str(HERE/'tasklog.py')
   run=subprocess.check_output([sys.executable,script,'start','t','--mode','scheduled'],env=env,text=True).strip()
   bad=subprocess.run([sys.executable,script,'miss','t','--run',run,'--object','?','--reason',''],env=env)
   self.assertNotEqual(0,bad.returncode)
   self.assertEqual(0,subprocess.run([sys.executable,script,'miss','t','--run',run,'--object','API','--reason','403 блокировка'],env=env).returncode)

if __name__=='__main__': unittest.main(verbosity=2)
