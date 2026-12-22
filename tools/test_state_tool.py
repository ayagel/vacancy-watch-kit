#!/usr/bin/env python3
"""Регресс-тесты дедупликации Vacancy Watch. Не меняют рабочий state.json."""
import importlib.util, json, os, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("state_tool", os.path.join(HERE, "state_tool.py"))
state_tool = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(state_tool)

class StateToolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_state, self.old_evidence = state_tool.STATE, state_tool.EVIDENCE
        state_tool.STATE = os.path.join(self.tmp.name, "state.json")
        state_tool.EVIDENCE = os.path.join(self.tmp.name, "evidence"); os.mkdir(state_tool.EVIDENCE)

    def tearDown(self):
        state_tool.STATE, state_tool.EVIDENCE = self.old_state, self.old_evidence
        self.tmp.cleanup()

    def write(self, seen=None, hh=None):
        with open(state_tool.STATE, "w", encoding="utf-8") as f:
            json.dump({"seen": seen or {}, "seen_hh_ids": hh or []}, f)

    def test_key_ignores_city_case_punctuation_and_yo(self):
        self.write({"Сбер|Руководитель Ёж-продукта|Москва": {"ids": []}})
        self.assertEqual("key", state_tool.known(
            {"key": "сбер|руководитель еж продукта", "ids": []}, state_tool.load()))

    def test_id_matches_despite_source_prefix(self):
        self.write({"X|Y": {"ids": ["hh:139001"]}})
        self.assertEqual("id", state_tool.known({"key": "другая|вакансия", "ids": ["139001"]}, state_tool.load()))

    def test_legacy_vseti_prefix_matches_full_uuid(self):
        self.write({"X|Y": {"ids": ["vseti:abcd1234"]}})
        self.assertEqual("vseti-prefix", state_tool.known({"key": "другая|вакансия", "ids": ["abcd1234-ffff-0000"]}, state_tool.load()))

    def test_hh_id_matches(self):
        self.write(hh=["12345"])
        self.assertEqual("hh_id", state_tool.known({"key": "X|Y", "ids": [], "hh_ids": [12345]}, state_tool.load()))

    def test_current_run_is_saved_for_evidence_gate(self):
        self.write()
        with open(os.path.join(state_tool.EVIDENCE, "2026-12-16.json"), "w", encoding="utf-8") as f:
            json.dump({"run": {"started_at": "2026-12-16T10:00:00+03:00"}}, f)
        # Используем дату имени журнала, которую вернёт функция только при текущей дате:
        old = state_tool.current_run_started_at
        state_tool.current_run_started_at = lambda: "2026-12-16T10:00:00+03:00"
        try:
            import io, sys
            old_stdin = sys.stdin; sys.stdin = io.StringIO('[{"key":"A|B","ids":["1"],"hh_ids":["1"]}]')
            try: state_tool.cmd_record(type("A", (), {"full": False})())
            finally: sys.stdin = old_stdin
        finally: state_tool.current_run_started_at = old
        entry = state_tool.load()["seen"]["A|B"]
        self.assertEqual("2026-12-16T10:00:00+03:00", entry["run"])
        self.assertEqual(["1"], state_tool.load()["seen_hh_ids"])

if __name__ == "__main__": unittest.main(verbosity=2)
