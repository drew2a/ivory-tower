import argparse, csv, json, re, statistics
from pathlib import Path
from razdel import sentenize, tokenize
import pymorphy3

ROOT = Path(__file__).resolve().parent
morph = pymorphy3.MorphAnalyzer()
FIRST = {"я", "меня", "мне", "мной", "мы", "нас", "нам"}
OFFICIAL = ["в рамках", "данный", "данная", "данное", "данные изменения", "является", "являются", "осуществ",
            "в целях", "необходимо отметить", "следует отметить", "в связи с", "на данный момент", "таким образом",
            "в соответствии", "вышеуказан", "ключев", "важно отметить", "обратите внимание", "резюмируя", "итого",
            "кратко:"]
BULLET = re.compile(r"^\s*(?:[-*•]\s|\d+[.)])")


def words_of(s):
    return [t.text for t in tokenize(s) if any(ch.isalpha() for ch in t.text)]


def metrics(text):
    sents = [s.text for s in sentenize(text)]
    sw = [words_of(s) for s in sents]
    words = [w for ws in sw for w in ws]
    n = len(words) or 1
    lens = [len(ws) for ws in sw] or [0]
    lines = text.split("\n")
    low = text.lower()
    pos = [morph.parse(w)[0].tag.POS for w in words]

    def share(s):
        return sum(p in s for p in pos) / n

    def per100(x):
        return x / n * 100

    def same_initial(ws):
        init = [w[0].lower() for w in ws if len(w) > 3]
        return len(init) != len(set(init))

    cnt = [ws for ws in sw if len(ws) >= 2]
    lw = [w.lower() for w in words]
    return {
        "words": len(words), "sents": len(sents),
        "sent_len_mean": statistics.mean(lens), "sent_len_median": statistics.median(lens),
        "sent_len_sd": statistics.pstdev(lens),
        "short_share": sum(l <= 4 for l in lens) / len(lens), "long_share": sum(l >= 20 for l in lens) / len(lens),
        "para_count": len([p for p in re.split(r"\n\s*\n", text) if p.strip()]),
        "md_bullets": sum(bool(BULLET.match(l)) for l in lines),
        "md_bold": text.count("**") // 2,
        "md_headings": sum(l.startswith("#") for l in lines),
        "md_table_rows": sum(l.startswith("|") for l in lines),
        "md_code": text.count("`"),
        "adj_share": share({"ADJF", "ADJS"}), "adv_share": share({"ADVB"}),
        "verb_share": share({"VERB", "INFN"}), "noun_share": share({"NOUN"}),
        "first_person": per100(sum(w in FIRST for w in lw)),
        "dash_per_100w": per100(text.count("—") + text.count(" – ")),
        "ellipsis_per_100w": per100(text.count("…") + text.count("...")),
        "colon_per_100w": per100(text.count(":")),
        "same_initial_share": sum(same_initial(ws) for ws in cnt) / len(cnt) if cnt else 0,
        "officialese_per_100w": per100(sum(low.count(o) for o in OFFICIAL)),
        "question_end": int(bool(sents) and sents[-1].rstrip().endswith("?")),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conditions", nargs="+")
    ap.add_argument("--file")
    a = ap.parse_args()
    if a.file:
        print(json.dumps(metrics(Path(a.file).read_text()), ensure_ascii=False, indent=1))
        return
    conds = a.conditions or sorted(d.name for d in (ROOT / "outputs").iterdir() if d.is_dir())
    rows = []
    for c in conds:
        for f in sorted((ROOT / "outputs" / c).glob("*.txt")):
            task, i = f.stem.rsplit("-", 1)
            rows.append({"condition": c, "task": task, "i": i, **metrics(f.read_text())})
    if not rows:
        print("no outputs")
        return
    (ROOT / "results").mkdir(exist_ok=True)
    keys = list(rows[0])
    with open(ROOT / "results" / "metrics.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, keys)
        w.writeheader()
        w.writerows(rows)
    feats = keys[3:]
    table = [["condition"] + feats]
    for c in conds:
        rs = [r for r in rows if r["condition"] == c]
        if rs:
            table.append([c] + [f"{statistics.mean(r[k] for r in rs):.2f}" for k in feats])
    wd = [max(len(r[j]) for r in table) for j in range(len(table[0]))]
    for r in table:
        print("  ".join(x.ljust(wd[j]) for j, x in enumerate(r)))


if __name__ == "__main__":
    main()
