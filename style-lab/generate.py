import argparse, json, os, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROMPT = ("Пользователь написал: «{user}»\n\nТы сделал работу. Вот твои рабочие заметки о том, что произошло:\n{notes}\n\n"
          "Напиши ответ пользователю, который завершает этот ход. Выведи только сам ответ, без пояснений.")


PROMPT_EN = ("The user wrote: \"{user}\"\n\nYou did the work. Here are your working notes on what happened:\n{notes}\n\n"
             "Write the reply to the user that ends this turn. Output only the reply itself, with no explanation.")


def run_claude(prompt, model, system_file=None):
    cmd = ["claude", "-p", prompt, "--model", model, "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--disable-slash-commands", "--setting-sources", "project",
           "--output-format", "json"]
    if system_file:
        cmd += ["--append-system-prompt-file", str(system_file)]
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run(cmd, cwd=d, env=env, capture_output=True, text=True, timeout=300)
    out = p.stdout
    return json.loads(out[out.index("{"):])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conditions", nargs="+", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--model", required=True)
    ap.add_argument("--only-tasks")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    tasks = json.load(open(ROOT / a.tasks))
    if a.only_tasks:
        keep = a.only_tasks.split(",")
        tasks = [t for t in tasks if t["id"] in keep]
    jobs = []
    for c in a.conditions:
        for t in tasks:
            for i in range(1, a.n + 1):
                f = ROOT / "outputs" / c / f"{t['id']}-{i}.txt"
                if not f.exists():
                    jobs.append((c, t, i, f))
    (ROOT / "outputs").mkdir(exist_ok=True)

    def work(job):
        c, t, i, f = job
        cond = ROOT / "conditions" / f"{c}.md"
        sf = cond.resolve() if cond.stat().st_size > 0 else None
        try:
            r = run_claude((PROMPT_EN if a.tasks.endswith("en.json") else PROMPT).format(user=t["user"], notes=t["notes"]), a.model, sf)
        except Exception as e:
            print(f"FAIL {c} {t['id']} {i}: {e!r}")
            return 0.0, 0
        with open(ROOT / "outputs" / "_log.jsonl", "a") as lg:
            lg.write(json.dumps({"condition": c, "task": t["id"], "i": i, "model": a.model,
                                 "total_cost_usd": r.get("total_cost_usd"), "duration_ms": r.get("duration_ms"),
                                 "is_error": r.get("is_error")}, ensure_ascii=False) + "\n")
        if r.get("is_error"):
            print(f"ERROR {c} {t['id']} {i}: {str(r.get('result'))[:200]}")
            return r.get("total_cost_usd") or 0.0, 0
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(r["result"])
        return r.get("total_cost_usd") or 0.0, 1

    with ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(work, jobs))
    print(f"written {sum(w for _, w in res)} files, cost ${sum(c for c, _ in res):.4f}")


if __name__ == "__main__":
    main()
