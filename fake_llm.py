"""A scripted stand-in for the LLM (tests and pipeline checks without Ollama).

It knows the true answer for each email and then makes the kinds of mistakes small models make:
messy formats, a decoy amount, chatter around the JSON in prompt-only mode. On a retry it fixes the error it was told about.
"""
import json
import re
from pathlib import Path


def _truths():
    out = {}
    for name in ("emails", "handwritten"):
        for line in open(Path(__file__).parent / "data" / f"{name}.jsonl", encoding="utf-8"):
            e = json.loads(line)
            out[e["email"]] = e["truth"]
    return out


class FakeLLM:
    model = "fake"

    def __init__(self):
        self.truth = _truths()

    def check(self):
        pass

    def chat(self, messages, schema=None):
        email = next(m["content"] for m in messages if m["role"] == "user")
        t = dict(self.truth[email])
        retry = any(m["role"] == "user" and m["content"].startswith("Your JSON failed") for m in messages)
        n = int(re.search(r"\d+", t["policy_number"].split("-")[2]).group(0))
        t["phone"] = t["phone"][3:]                                 # format variant: normalisation must fix it
        if n % 3 == 0 and not retry:
            t["policy_number"] = t["policy_number"].replace("-", "/") + "X"   # invalid -> validator catches it
        if n % 5 == 0:
            t["claim_amount"] = 5000                                # picked a decoy (validation can't catch this)
        text = json.dumps(t)
        if schema is None and n % 4 == 0:
            return "Sure! Here is the data:\n{" + text[1:-1]          # broken JSON (missing closing brace)
        if schema is None:
            return "```json\n" + text + "\n```"
        return text
