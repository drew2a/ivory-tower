"""Same instruction text, delivered three ways: does the place it lives in change the result?

  m-claudemd    : the text is the project's CLAUDE.md
  m-outputstyle : the text is a custom output style selected in project settings
(the third way, an appended system prompt, is what generate.py already does)

Usage: mechanism.py --condition c11-pairs-card-letter --model claude-fable-5-2 --n 2
"""
import argparse, json, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from generate import PROMPT, ROOT

ap = argparse.ArgumentParser()
ap.add_argument("--condition", required=True)
ap.add_argument("--model", required=True)
ap.add_argument("--n", type=int, default=2)
a = ap.parse_args()
text = (ROOT / "conditions" / f"{a.condition}.md").read_text()
tasks = json.load(open(ROOT / "tasks/ru.json"))
env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}

def job(args):
    mech, task, i = args
    dst = ROOT / "outputs" / mech / f"{task['id']}-{i}.txt"
    if dst.exists():
        return 0
    dst.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        if mech == "m-claudemd":
            (d / "CLAUDE.md").write_text(text)
        else:
            (d / ".claude/output-styles").mkdir(parents=True)
            (d / ".claude/output-styles/author.md").write_text(
                "---\nname: author\ndescription: author voice\nkeep-coding-instructions: true\n---\n\n" + text)
            (d / ".claude/settings.json").write_text(json.dumps({"outputStyle": "author"}))
        cmd = ["claude", "-p", PROMPT.format(user=task["user"], notes=task["notes"]), "--model", a.model,
               "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands",
               "--setting-sources", "project", "--output-format", "json"]
        out = subprocess.run(cmd, cwd=d, env=env, capture_output=True, text=True, timeout=300).stdout
    r = json.loads(out[out.index("{"):])
    if r.get("is_error"):
        print("error", mech, task["id"], i)
        return 0
    dst.write_text(r["result"])
    return r.get("total_cost_usd", 0)

jobs = [(m, t, i) for m in ("m-claudemd", "m-outputstyle") for t in tasks for i in range(1, a.n + 1)]
with ThreadPoolExecutor(6) as ex:
    print("cost $%.2f" % sum(ex.map(job, jobs)))
