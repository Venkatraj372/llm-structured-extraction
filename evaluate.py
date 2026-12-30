"""Compare five extractors on two test sets.

  generated     50 emails from generate_emails.py (formats the rules were written for)
  handwritten   12 hand-written emails in styles nobody wrote rules for (forwarded thread, bullet list,
                amounts in words, voice-note transcript, a lawyer writing for a client...)

    python evaluate.py                    # qwen2.5:3b via Ollama, ~15 min on an RTX 3050
    python evaluate.py --model llama3.2:3b
    python evaluate.py --rules-only       # no LLM needed
Outputs: results.json, predictions.jsonl, examples.md, plots/*.png
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import time

from extract_llm import Ollama, extract, hybrid
from extract_rules import extract as rules_extract
from schema import FIELDS, grade, normalise

ROOT = Path(__file__).parent
SETUPS = ["rules (regex)", "LLM, prompt only", "LLM + JSON schema", "LLM + schema + validation/retry",
          "hybrid: rules for ids + validated LLM"]


def load(name):
    return [json.loads(l) for l in open(ROOT / "data" / f"{name}.jsonl", encoding="utf-8")]


def summarise(rows):
    n = len(rows)
    by_field = {f: round(sum(r["fields"][f] for r in rows) / n, 3) for f in FIELDS}
    invented = sum(1 for r in rows for f in FIELDS if r["truth"][f] is None and r["pred"] and
                   normalise(r["pred"]).get(f) not in (None, "", "null"))
    nulls = sum(1 for r in rows for f in FIELDS if r["truth"][f] is None)
    return {"n": n, "all_fields_correct": round(sum(r["all"] for r in rows) / n, 3),
            "field_accuracy": round(sum(sum(r["fields"].values()) for r in rows) / (n * len(FIELDS)), 3),
            "by_field": by_field, "valid_json": round(sum(r["valid_json"] for r in rows) / n, 3),
            "passes_validation": round(sum(r["schema_valid"] for r in rows) / n, 3),
            "invented_value_for_missing_field": f"{invented}/{nulls}",
            "retries": sum(r["retries"] for r in rows),
            "avg_seconds": round(sum(r["seconds"] for r in rows) / n, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:3b")
    ap.add_argument("--rules-only", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    sets = {"generated": load("emails"), "handwritten": load("handwritten")}
    if args.limit:
        sets = {k: v[:args.limit] for k, v in sets.items()}
    llm = None
    if not args.rules_only:
        llm = Ollama(args.model)
        llm.check()

    rows = []
    for set_name, emails in sets.items():
        for e in emails:
            t0 = time.time()
            r = rules_extract(e["email"])
            preds = {"rules (regex)": (r, {"valid_json": True, "schema_valid": True, "retries": 0,
                                           "seconds": round(time.time() - t0, 3)})}
            if llm:
                preds["LLM, prompt only"] = extract(llm, e["email"], "prompt")
                preds["LLM + JSON schema"] = extract(llm, e["email"], "schema")
                rec, info = extract(llm, e["email"], "validated")
                preds["LLM + schema + validation/retry"] = (rec, info)
                preds["hybrid: rules for ids + validated LLM"] = (hybrid(r, rec), {**info})
            for setup, (pred, info) in preds.items():
                fields, ok = grade(pred, e["truth"])
                rows.append({"set": set_name, "id": e["id"], "setup": setup, "pred": pred, "truth": e["truth"],
                             "fields": fields, "all": ok, "valid_json": info["valid_json"],
                             "schema_valid": info.get("schema_valid", False), "retries": info.get("retries", 0),
                             "seconds": info.get("seconds", 0.0), "raw": info.get("raw"),
                             "errors": info.get("errors", [])})
            done = [x for x in rows if x["set"] == set_name and x["id"] == e["id"]]
            print(f"[{set_name} {e['id']:3d}] " + "  ".join(f"{x['setup'][:12]}:{sum(x['fields'].values())}/9"
                                                          for x in done), flush=True)

    results = {"model": args.model if llm else None, "sets": {}}
    for set_name in sets:
        results["sets"][set_name] = {}
        for setup in SETUPS:
            sub = [r for r in rows if r["set"] == set_name and r["setup"] == setup]
            if sub:
                results["sets"][set_name][setup] = summarise(sub)
                s = results["sets"][set_name][setup]
                print(f"{set_name:11s} {setup:40s} all-correct {s['all_fields_correct']:.0%}  fields "
                      f"{s['field_accuracy']:.0%}  valid JSON {s['valid_json']:.0%}  {s['avg_seconds']}s")
    (ROOT / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    with open(ROOT / "predictions.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
    write_examples(rows)
    from plots import make_plots
    make_plots(results)
    print("saved results.json, predictions.jsonl, examples.md, plots/")


def write_examples(rows):
    lines = ["# Extraction examples (hand-written emails)", ""]
    hw = defaultdict(dict)
    for r in rows:
        if r["set"] == "handwritten":
            hw[r["id"]][r["setup"]] = r
    for i, by in sorted(hw.items()):
        any_row = next(iter(by.values()))
        lines += [f"## Email {i}", "", "```", open_email(i), "```", "",
                  "| field | truth | " + " | ".join(by) + " |", "|---|---|" + "---|" * len(by)]
        for f in FIELDS:
            cells = []
            for s, r in by.items():
                v = normalise(r["pred"]).get(f) if r["pred"] else "(no JSON)"
                cells.append(f"{'✅' if r['fields'][f] else '❌'} {v}")
            lines.append(f"| {f} | {any_row['truth'][f]} | " + " | ".join(cells) + " |")
        lines.append("")
    (ROOT / "examples.md").write_text("\n".join(lines), encoding="utf-8")


def open_email(i):
    for e in load("handwritten"):
        if e["id"] == i:
            return e["email"]
    return ""


if __name__ == "__main__":
    main()
