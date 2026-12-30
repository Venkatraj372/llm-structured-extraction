"""Extract a claim from any email text (a file or stdin) and print validated JSON.

    python extract.py data/sample_email.txt
    python extract.py my_email.txt --model llama3.2:3b
"""
import argparse
import json
import sys

from extract_llm import Ollama, extract, hybrid
from extract_rules import extract as rules_extract
from schema import normalise, validate
from extract_llm import email_date_iso


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--model", default="qwen2.5:3b")
    args = ap.parse_args()
    text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
    llm = Ollama(args.model)
    llm.check()
    rec, info = extract(llm, text, "validated")
    out = hybrid(rules_extract(text), rec)
    _, errors = validate(normalise(out), email_date_iso(text))
    print(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"\n{'✅ passes validation' if not errors else '⚠️  needs human review: ' + '; '.join(errors)}"
          f"  ({info['retries']} retries, {info['seconds']}s)")


if __name__ == "__main__":
    main()
