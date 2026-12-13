import os
import argparse, itertools, json, random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build(a):
    rng = random.Random(a.seed)
    tasks = json.load(open(ROOT / "tasks" / os.environ.get("STYLE_TASKS", "ru.json")))
    items = []
    for t in tasks:
        for ca, cb in itertools.combinations(a.conditions, 2):
            for i in range(1, a.per_task + 1):
                fa = ROOT / "outputs" / ca / f"{t['id']}-{i}.txt"
                fb = ROOT / "outputs" / cb / f"{t['id']}-{i}.txt"
                if not (fa.exists() and fb.exists()):
                    continue
                pair = [(ca, fa.read_text()), (cb, fb.read_text())]
                rng.shuffle(pair)
                items.append({"pair_id": f"{t['id']}-{i}-{ca}-{cb}", "task": t["id"], "user": t["user"],
                              "notes": t["notes"], "text_1": pair[0][1], "text_2": pair[1][1],
                              "key": {"1": pair[0][0], "2": pair[1][0]}})
    Path(a.out).write_text(json.dumps(items, ensure_ascii=False, indent=1))
    print(f"{len(items)} pairs -> {a.out}")


def judge(a):
    from generate import run_claude
    items = json.load(open(a.pairs))
    name = Path(a.pairs).stem.removeprefix("pairs-")
    out = ROOT / "results" / f"judged-{name}.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(l)["pair_id"] for l in out.read_text().splitlines() if l.strip()}
    rubric = Path(a.rubric).read_text()
    todo = [it for it in items if it["pair_id"] not in done]

    def work(it):
        prompt = (rubric + f"\n\nСитуация. Пользователь написал: «{it['user']}». Факты: {it['notes']}\n\n"
                  f"ОТВЕТ 1:\n{it['text_1']}\n\nОТВЕТ 2:\n{it['text_2']}\n\n"
                  'Верни только JSON: {"winner": 1 или 2, "confidence": от 1 до 3, "reason": "одна фраза", '
                  '"facts_lost_1": true/false, "facts_lost_2": true/false}')
        try:
            r = run_claude(prompt, a.model)
            res = r["result"]
            v = json.loads(res[res.index("{"):res.rindex("}") + 1])
        except Exception as e:
            print(f"FAIL {it['pair_id']}: {e!r}")
            return
        rec = {"pair_id": it["pair_id"], "task": it["task"], "key": it["key"], "winner": v["winner"],
               "confidence": v["confidence"], "reason": v["reason"],
               "facts_lost_1": v["facts_lost_1"], "facts_lost_2": v["facts_lost_2"]}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        with open(ROOT / "results" / "judge-log.jsonl", "a") as lg:
            lg.write(json.dumps({"pair_id": it["pair_id"], "model": a.model,
                                 "total_cost_usd": r.get("total_cost_usd"), "duration_ms": r.get("duration_ms"),
                                 "is_error": r.get("is_error")}) + "\n")

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(work, todo))
    print(f"judged {len(todo)} items -> {out}")


def score(a):
    recs = [json.loads(l) for l in open(a.judged) if l.strip()]
    conds = sorted({c for r in recs for c in r["key"].values()})
    st = {c: {"n": 0, "w": 0, "lost": 0} for c in conds}
    h2h = {c: {d: 0 for d in conds} for c in conds}
    for r in recs:
        win = r["key"][str(r["winner"])]
        lose = r["key"]["2" if r["winner"] == 1 else "1"]
        h2h[win][lose] += 1
        for p in "12":
            c = r["key"][p]
            st[c]["n"] += 1
            st[c]["lost"] += bool(r[f"facts_lost_{p}"])
        st[win]["w"] += 1
    order = sorted(conds, key=lambda c: -st[c]["w"] / max(st[c]["n"], 1))
    print(f"{'condition':<24}{'comparisons':>12}{'wins':>6}{'win_rate':>10}{'facts_lost':>12}")
    for c in order:
        s = st[c]
        print(f"{c:<24}{s['n']:>12}{s['w']:>6}{s['w'] / max(s['n'], 1):>10.2f}{s['lost'] / max(s['n'], 1):>12.2f}")
    print("\nrow beats column")
    print(" " * 24 + "".join(f"{c[:10]:>12}" for c in order))
    for c in order:
        print(f"{c:<24}" + "".join(f"{h2h[c][d]:>12}" for d in order))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--conditions", nargs="+", required=True)
    b.add_argument("--per-task", type=int, default=1)
    b.add_argument("--seed", type=int, default=1)
    b.add_argument("--out", required=True)
    j = sub.add_parser("judge")
    j.add_argument("--pairs", required=True)
    j.add_argument("--rubric", required=True)
    j.add_argument("--model", required=True)
    j.add_argument("--workers", type=int, default=4)
    s = sub.add_parser("score")
    s.add_argument("--judged", required=True)
    a = ap.parse_args()
    {"build": build, "judge": judge, "score": score}[a.cmd](a)


if __name__ == "__main__":
    main()
