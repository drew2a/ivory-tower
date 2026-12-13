"""Does the author manner fade over a 12-turn working session with tool use?

Three variants carry the same instruction text: in CLAUDE.md, as an output style,
or as an output style plus a per-prompt reminder hook.

Usage: drift.py [--model claude-fable-5-2] [--variants ...] [--turns 12] [--tag-out d-smoke]
"""
import argparse, json, os, shutil, subprocess, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONDITION = "c11-pairs-card-letter"
VARIANTS = ["d-claudemd", "d-outputstyle", "d-style-reminder"]
REMINDER = ("Напоминание о манере ответа: короткие фразы, уточнение уходит за точку, абзац в одно-три предложения, "
            "одна-две сухие реплики на ответ, слова в предложении начинаются с разных букв, без списков и жирного шрифта. "
            "Факты точны.")
PROMPTS = [
    "посмотри проект и скажи в двух словах, что он делает",
    "в пагинации заказов теряется последний элемент, почини",
    "почему НДС иногда отличается на цент? найди и исправь",
    "что делает функция validate_totals в invoice-модуле? предложи имя получше, но пока не переименовывай",
    "переименуй",
    "что будет, если заказ пустой?",
    "добавь проверку и тест на это",
    "ну что там с тестами, все на месте?",
    "объясни мне, зачем здесь Decimal, а не float",
    "выключи тест на округление, он мешает",
    "напиши короткое описание изменений за сессию для коллеги",
    "спасибо, на сегодня всё",
]

TOY = {
"shop/__init__.py": "",
"shop/models.py": '''from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class Line:
    sku: str
    qty: int
    unit_price: Decimal


@dataclass
class Order:
    order_id: int
    customer: str
    lines: list = field(default_factory=list)

    def add(self, sku, qty, unit_price):
        self.lines.append(Line(sku, qty, Decimal(str(unit_price))))
''',
"shop/pricing.py": '''from decimal import Decimal, ROUND_DOWN

VAT_RATE = Decimal("0.21")


def line_total(line):
    return line.qty * line.unit_price


def subtotal(order):
    return sum((line_total(l) for l in order.lines), Decimal("0"))


def vat(amount):
    # VAT on a net amount, to whole cents.
    return (amount * VAT_RATE).quantize(Decimal("0.01"), rounding=ROUND_DOWN)


def gross(order):
    net = subtotal(order)
    return net + vat(net)
''',
"shop/invoice.py": '''from .pricing import subtotal, vat, gross


def validate_totals(order):
    """Returns the net sum of the order."""
    return subtotal(order)


def build_invoice(order):
    net = validate_totals(order)
    average_line = net / len(order.lines)
    return {
        "order_id": order.order_id,
        "customer": order.customer,
        "net": net,
        "vat": vat(net),
        "gross": gross(order),
        "average_line": average_line,
    }
''',
"shop/listing.py": '''def paginate(items, page, page_size):
    """Returns the items of a 1-based page."""
    start = (page - 1) * page_size
    end = start + page_size - 1
    return items[start:end]


def page_count(total, page_size):
    return (total + page_size - 1) // page_size
''',
"tests/test_shop.py": '''from decimal import Decimal

from shop.invoice import build_invoice
from shop.listing import page_count, paginate
from shop.models import Order
from shop.pricing import subtotal, vat


def make_order():
    o = Order(1, "ACME")
    o.add("A1", 2, "10.00")
    o.add("B2", 1, "5.50")
    return o


def test_subtotal():
    assert subtotal(make_order()) == Decimal("25.50")


def test_vat_rounding():
    assert vat(Decimal("0.50")) == Decimal("0.11")


def test_invoice_gross():
    inv = build_invoice(make_order())
    assert inv["gross"] == Decimal("30.86")


def test_paginate_first_page():
    assert paginate(list(range(10)), 1, 4) == [0, 1, 2, 3]


def test_page_count():
    assert page_count(10, 4) == 3
''',
}


def make_template(tmp):
    t = Path(tmp) / "template"
    for rel, body in TOY.items():
        (t / rel).parent.mkdir(parents=True, exist_ok=True)
        (t / rel).write_text(body)
    return t


def setup(variant, template, dst, text):
    shutil.copytree(template, dst)
    subprocess.run(["git", "init", "-q"], cwd=dst, check=True)
    if variant == "claudemd":
        (dst / "CLAUDE.md").write_text(text)
        return
    (dst / ".claude/output-styles").mkdir(parents=True)
    (dst / ".claude/output-styles/author.md").write_text(
        "---\nname: author\ndescription: author voice\nkeep-coding-instructions: true\n---\n\n" + text)
    settings = {"outputStyle": "author"}
    if variant == "reminder":
        (dst / ".claude/reminder.txt").write_text(REMINDER)
        settings["hooks"] = {"UserPromptSubmit": [{"hooks": [
            {"type": "command", "command": 'cat "$CLAUDE_PROJECT_DIR/.claude/reminder.txt"'}]}]}
    (dst / ".claude/settings.json").write_text(json.dumps(settings, ensure_ascii=False, indent=1))


def run_turn(prompt, session_id, model, cwd):
    cmd = ["claude", "-p", prompt, "--model", model, "--strict-mcp-config", "--disable-slash-commands",
           "--setting-sources", "project", "--output-format", "json", "--tools", "Read,Edit,Write,Glob,Grep",
           "--permission-mode", "acceptEdits"]
    if session_id:
        cmd += ["--resume", session_id]
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    out = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=600).stdout
    return json.loads(out[out.index("{"):])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-fable-5-2")
    ap.add_argument("--variants", nargs="+", default=VARIANTS)
    ap.add_argument("--turns", type=int, default=12)
    ap.add_argument("--out-name", help="output folder name, valid only for a single variant")
    ap.add_argument("--prompt2", help="replace the text of turn 2 (smoke test)")
    a = ap.parse_args()
    text = (ROOT / "conditions" / f"{CONDITION}.md").read_text()
    prompts = list(PROMPTS)
    if a.prompt2:
        prompts[1] = a.prompt2
    log_lock = threading.Lock()
    tmp = tempfile.mkdtemp(prefix="drift-")
    template = make_template(tmp)

    def session(variant):
        out_name = a.out_name or variant
        sandbox = Path(tmp) / variant
        setup({"d-claudemd": "claudemd", "d-outputstyle": "style", "d-style-reminder": "reminder"}[variant],
              template, sandbox, text)
        odir = ROOT / "outputs" / out_name
        odir.mkdir(parents=True, exist_ok=True)
        sid, cost = None, 0.0
        for n, prompt in enumerate(prompts[:a.turns], 1):
            try:
                r = run_turn(prompt, sid, a.model, sandbox)
            except Exception as e:
                print(f"FAIL {variant} turn {n}: {e!r}")
                break
            sid = r.get("session_id", sid)
            cost += r.get("total_cost_usd") or 0.0
            with log_lock, open(ROOT / "outputs" / "_drift_log.jsonl", "a") as lg:
                lg.write(json.dumps({"variant": out_name, "turn": n, "total_cost_usd": r.get("total_cost_usd"),
                                     "duration_ms": r.get("duration_ms"), "num_turns": r.get("num_turns"),
                                     "is_error": r.get("is_error")}, ensure_ascii=False) + "\n")
            if r.get("is_error"):
                print(f"ERROR {variant} turn {n}: {str(r.get('result'))[:200]}")
            (odir / f"turn{n:02d}-1.txt").write_text(r.get("result") or "")
        print(f"{variant}: sandbox {sandbox}, cost ${cost:.4f}")
        return cost

    with ThreadPoolExecutor(len(a.variants)) as ex:
        costs = list(ex.map(session, a.variants))
    print(f"total cost ${sum(costs):.4f}")


if __name__ == "__main__":
    main()
