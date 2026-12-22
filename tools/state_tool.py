#!/usr/bin/env python3
"""Тонкий доступ к state.json для Vacancy Watch.

summary                 — метаданные запуска без выгрузки реестра seen;
classify < candidates   — отметить новые записи, не читая state.json в контекст;
record < candidates     — атомарно записать новые после сверки с журналом;
finish --mode MODE      — сохранить успешный запуск.

Ввод classify/record: JSON-массив объектов {key, ids, url, level, hh_ids?}.
key уже нормализованный ключ «компания|название»; ids — все ID этой вакансии.
"""
import argparse, datetime, json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(os.path.dirname(HERE), "state.json")
EVIDENCE = os.path.join(HERE, "evidence")
MSK = datetime.timezone(datetime.timedelta(hours=3))

def load():
    with open(STATE, encoding="utf-8") as f: return json.load(f)

def save(value):
    fd, tmp = tempfile.mkstemp(prefix="state-", suffix=".json", dir=os.path.dirname(STATE))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, STATE)
    except Exception:
        os.unlink(tmp); raise

def norm_id(value):
    value = str(value).strip()
    return re.sub(r"^[a-z]+:", "", value, flags=re.I)

def norm_key(value):
    # Старые записи имеют вид «компания|название|город», а новые —
    # «компания|название». Город не является частью идентичности.
    value = "|".join(str(value).split("|")[:2]).lower().replace("ё", "е")
    return re.sub(r"[^a-zа-я0-9|]+", "", value)

def known(item, state):
    if norm_key(item.get("key", "")) in {norm_key(x) for x in state.get("seen", {})}:
        return "key"
    wanted = {norm_id(x) for x in item.get("ids", [])}
    for old in state.get("seen", {}).values():
        have = {norm_id(x) for x in old.get("ids", [])}
        if wanted & have: return "id"
        # Совместимость со старыми усечёнными ID ВСЕТИ.
        if any(a.startswith("vseti:") and b.startswith(a.split(":", 1)[1]) for a in old.get("ids", []) for b in item.get("ids", [])):
            return "vseti-prefix"
    hh = {str(x) for x in state.get("seen_hh_ids", [])}
    if hh & {str(x) for x in item.get("hh_ids", [])}: return "hh_id"
    return None

def candidates():
    data = json.load(sys.stdin)
    if not isinstance(data, list): raise ValueError("ожидается JSON-массив кандидатов")
    return data

def current_run_started_at():
    """Берёт run.started_at из последнего сегодняшнего журнала evidence_tool."""
    day = datetime.datetime.now(MSK).strftime("%Y-%m-%d")
    names = sorted(x for x in os.listdir(EVIDENCE) if re.fullmatch(day + r"(?:-\d+)?\.json", x))
    if not names: return None
    with open(os.path.join(EVIDENCE, names[-1]), encoding="utf-8") as f:
        return json.load(f).get("run", {}).get("started_at")

def cmd_summary(_):
    s = load()
    print(json.dumps({"last_run_date": s.get("last_run_date"), "last_run_mode": s.get("last_run_mode"),
                      "seen_count": len(s.get("seen", {})), "seen_hh_ids_count": len(s.get("seen_hh_ids", [])),
                      "run_progress": s.get("run_progress")}, ensure_ascii=False))

def cmd_classify(args):
    s = load(); out = []
    for i, item in enumerate(candidates()):
        hit = None if args.full else known(item, s)
        out.append({"index": i, "is_new": hit is None, "matched_by": hit})
    print(json.dumps(out, ensure_ascii=False))

def cmd_record(args):
    s = load(); added = []; run = current_run_started_at()
    for item in candidates():
        if not args.full and known(item, s): continue
        key = item.get("key")
        if not key: raise ValueError("у кандидата нет key")
        s.setdefault("seen", {})[key] = {"first_seen": datetime.datetime.now(MSK).strftime("%Y-%m-%d"),
            "url": item.get("url", ""), "level": item.get("level", "main"), "ids": item.get("ids", [])}
        if run: s["seen"][key]["run"] = run
        for hh_id in item.get("hh_ids", []):
            if str(hh_id) not in s.setdefault("seen_hh_ids", []): s["seen_hh_ids"].append(str(hh_id))
        added.append(key)
    save(s); print(json.dumps({"recorded": len(added), "keys": added}, ensure_ascii=False))

def cmd_finish(args):
    s = load(); s["last_run_date"] = datetime.datetime.now(MSK).strftime("%Y-%m-%d"); s["last_run_mode"] = args.mode
    s.pop("run_progress", None); save(s); print("OK")

def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(required=True)
    sub.add_parser("summary").set_defaults(func=cmd_summary)
    q = sub.add_parser("classify"); q.add_argument("--full", action="store_true"); q.set_defaults(func=cmd_classify)
    q = sub.add_parser("record"); q.add_argument("--full", action="store_true"); q.set_defaults(func=cmd_record)
    q = sub.add_parser("finish"); q.add_argument("--mode", required=True, choices=("scheduled", "manual", "full")); q.set_defaults(func=cmd_finish)
    try:
        args = p.parse_args(); args.func(args)
    except (ValueError, json.JSONDecodeError) as exc:
        print("FAIL:", exc, file=sys.stderr); sys.exit(2)

if __name__ == "__main__": main()
