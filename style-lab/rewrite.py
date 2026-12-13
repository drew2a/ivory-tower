"""Two-pass condition: take replies written under one condition and rewrite them under another.

Usage: rewrite.py --source c0-none --style c6-indomain-examples --out c9-rewrite-c6 --model claude-fable-5-2
"""
import argparse, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from generate import run_claude, ROOT

PROMPT = ("Пользователь написал: «{user}»\n\nНиже черновик ответа ассистента. Перепиши его в манере, заданной в инструкциях. "
          "Все факты, цифры, имена файлов и нерешённые вопросы сохрани. Выведи только сам ответ, без пояснений.\n\nЧерновик:\n{draft}")

ap = argparse.ArgumentParser()
ap.add_argument("--source", required=True)
ap.add_argument("--style", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--model", required=True)
a = ap.parse_args()
tasks = {t["id"]: t for t in json.load(open(ROOT / "tasks/ru.json"))}
out_dir = ROOT / "outputs" / a.out
out_dir.mkdir(exist_ok=True)

def job(src):
    dst = out_dir / src.name
    if dst.exists():
        return 0
    task = tasks[src.stem.rsplit("-", 1)[0]]
    r = run_claude(PROMPT.format(user=task["user"], draft=src.read_text()), a.model, ROOT / "conditions" / f"{a.style}.md")
    if r.get("is_error"):
        print("error", src.name)
        return 0
    dst.write_text(r["result"])
    return r.get("total_cost_usd", 0)

with ThreadPoolExecutor(6) as ex:
    print("cost $%.2f" % sum(ex.map(job, sorted((ROOT / "outputs" / a.source).glob("*.txt")))))
