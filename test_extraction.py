"""Tests: normalisers, the schema contract, JSON parsing, rules, the retry loop and the grader (no LLM needed)."""
import json
from pathlib import Path

import pytest

from extract_llm import extract, hybrid, parse_json
from extract_rules import extract as rules_extract
from generate_emails import generate
from schema import FIELDS, grade, json_schema, norm_amount, norm_phone, norm_policy, norm_vehicle, normalise, validate

DATA = Path(__file__).parent / "data"
ALL = [json.loads(l) for f in ("emails", "handwritten") for l in open(DATA / f"{f}.jsonl", encoding="utf-8")]


@pytest.mark.parametrize("raw,expected", [("₹1,85,400", 185400), ("Rs. 5,60,000/-", 560000), ("INR 76250", 76250),
                                          ("Rs 1.18 lakh", 118000), ("2 crore", 20_000_000), (64999, 64999)])
def test_norm_amount(raw, expected):
    assert norm_amount(raw) == expected


def test_norm_ids_and_phone():
    assert norm_policy("POL/2023/76202") == norm_policy("pol 2023 76202") == "POL-2023-76202"
    assert norm_vehicle("tn-30 ab 1234") == "TN30AB1234" and norm_vehicle("null") is None
    for p in ("+91 98431 22567", "9843122567", "098431-22567", "+91-9843122567", "919843122567"):
        assert norm_phone(p) == "+919843122567"


def test_every_ground_truth_passes_the_contract():
    for e in ALL:
        assert validate(e["truth"])[1] == [], e["id"]


def test_contract_rejects_bad_values():
    t = dict(ALL[0]["truth"])
    for field, bad in (("policy_number", "POL-24-1"), ("phone", "+911234"), ("incident_type", "earthquake"),
                       ("incident_date", "14/11/2026"), ("claim_amount", 3), ("vehicle_number", "TN-3")):
        assert validate({**t, field: bad})[1], field
    assert validate({**t, "incident_date": "2027-01-01"}, email_date="2026-12-10")[1]   # can't happen after the email


def test_json_schema_requires_every_field():
    s = json_schema()
    assert set(s["required"]) == set(FIELDS) and s["properties"]["incident_type"]["enum"]


@pytest.mark.parametrize("text,ok", [('{"a": 1}', True), ('```json\n{"a": 1}\n```', True),
                                     ('Sure! Here it is: {"a": 1} Hope that helps', True),
                                     ('{"a": 1', False), ("no json here", False), ("[1, 2]", False)])
def test_parse_json(text, ok):
    assert (parse_json(text) is not None) == ok


def test_generator_is_deterministic_and_amount_text_matches_truth():
    a, b = generate(10), generate(10)
    assert [x["email"] for x in a] == [x["email"] for x in b]
    for e in generate(50):                       # the written claim amount always parses back to the truth
        assert rules_extract(e["email"])["claim_amount"] == e["truth"]["claim_amount"]


def test_rules_on_a_generated_email():
    e = ALL[0]
    assert grade(rules_extract(e["email"]), e["truth"])[1]


def test_grader_null_handling():
    t = next(e["truth"] for e in ALL if e["truth"]["claim_number"] is None)
    per_field, _ = grade({**t, "claim_number": "CLM-123456"}, t)
    assert not per_field["claim_number"]                      # inventing a value for a missing field is wrong
    per_field, ok = grade(None, t)
    assert not any(per_field.values()) and not ok


class FlakyLLM:
    """First answer has a bad date format; after the validation feedback it returns the right one."""
    def __init__(self, truth):
        self.truth, self.calls = truth, 0

    def chat(self, messages, schema=None):
        self.calls += 1
        t = dict(self.truth)
        if not any(m["content"].startswith("Your JSON failed") for m in messages if m["role"] == "user"):
            t["incident_date"] = "28/11/2026"
        return json.dumps(t)


def test_validation_retry_fixes_the_error():
    e = ALL[1]
    llm = FlakyLLM(e["truth"])
    rec, info = extract(llm, e["email"], "validated")
    assert info["retries"] == 1 and llm.calls == 2 and grade(rec, e["truth"])[1]
    llm = FlakyLLM(e["truth"])
    rec, info = extract(llm, e["email"], "schema")              # without validation the bad date stays
    assert llm.calls == 1 and not grade(rec, e["truth"])[0]["incident_date"]


def test_hybrid_takes_ids_from_rules_and_meaning_from_the_llm():
    rules = {"policy_number": "POL-2024-11111", "claim_number": None, "vehicle_number": None, "phone": "+919999999999",
             "claimant_name": "WRONG", "incident_city": "WRONG"}
    llm = {"policy_number": "POL-2024-22222", "claimant_name": "Asha Rao", "incident_city": "Salem", "phone": None}
    h = hybrid(rules, llm)
    assert h["policy_number"] == "POL-2024-11111" and h["claimant_name"] == "Asha Rao" and h["phone"] == "+919999999999"
