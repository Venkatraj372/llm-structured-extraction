# Day 21 / 30: Claim Emails → Validated JSON: Rules vs LLM vs Schema-Constrained LLM

Insurance teams receive thousands of free-text claim emails. Someone has to turn each one into structured data (policy number, date, amount…) before anything else can happen. [Day 11](https://github.com/Venkatraj372/ner-document-extraction) did this with rules + NER. Today: **can a small local LLM do it reliably, and what does it take to trust its output?**

Five extractors, nine fields, two test sets:

| Extractor | How |
|---|---|
| **Rules** | Regex + keywords: the classic approach |
| **LLM, prompt only** | "Return JSON with these fields", then parse whatever comes back |
| **LLM + JSON schema** | *Constrained decoding*: Ollama is given the schema and can only produce JSON that matches it |
| **LLM + schema + validation/retry** | Code normalises formats, a Pydantic contract validates every field; on failure the model gets the errors and retries (max 2) |
| **Hybrid** | Rules for rigid ids (policy, claim, vehicle, phone), the validated LLM for everything that needs understanding |

The LLM is `qwen2.5:3b` via Ollama, on a 4 GB laptop GPU.

Part of my **30 Days of AI** series. Previous: [Day 11 NER extraction](https://github.com/Venkatraj372/ner-document-extraction) · [Day 18 agent guardrails](https://github.com/Venkatraj372/agent-guardrails) · [all repos](https://github.com/Venkatraj372?tab=repositories)

## The test data

**Fields:** claimant name, policy number, claim number (or null), incident date, incident type, incident city, claim amount, vehicle number (or null), phone.

1. **Generated (50 emails, [`generate_emails.py`](generate_emails.py)):** built from known values, so the truth is exact. Deliberately messy:
   - amounts as `₹1,85,400` / `Rs. 5.6 lakh` / `INR 76250` / `₹1,18,000/-`
   - dates as `28.11.2026` / `Last Sunday` / `yesterday` (resolved from the email's Date line)
   - **decoy amounts** (deductibles, premiums, last year's claim)
   - **decoy cities** ("I live in Chennai… the accident was in Salem")
   - missing claim or vehicle numbers that must come back as `null`
2. **Hand-written (12 emails, [`data/handwritten.jsonl`](data/handwritten.jsonl)):** styles **no rule was written for**:
   - a forwarded thread and a bullet list
   - Tanglish with an amount in words ("approx forty five thousand"), and "27k"
   - a son writing for his mother, and a lawyer writing for a client
   - a correction ("first estimated 90,000… actual loss is 1,35,000")
   - two vehicles (the bus that hit me, and my car), several amounts whose total is claimed
   - a voice-note transcript ("P O L two zero two four dash…")

All names, ids and companies are fictional.

## Results

`qwen2.5:3b` via Ollama on an RTX 3050 (4 GB), about 4 s per email.

![Overall](plots/overall.png)

| Extractor | Generated (50): all 9 fields right | **Hand-written (12): all 9 fields right** | Hand-written: field accuracy |
|---|---|---|---|
| Rules (regex) | **100%** | **8%** (1/12) | 70% |
| LLM, prompt only | 82% | 58% | 95% |
| LLM + JSON schema | 86% | 67% | 96% |
| **LLM + schema + validation/retry** | 86% | **75%** (9/12) | **97%** |
| Hybrid: rules for ids + validated LLM | 88% | 67% | 96% |

![Per field](plots/per_field_handwritten.png)

### What I learned

**1. Rules are perfect on the formats they were written for, and collapse on anything new.** 100% on generated emails (I wrote both the rules and the generator) vs **8%** on hand-written ones. On the hand-written set the rules got the claim amount right in only 2 of 12 emails ("forty five thousand", "27k", "one lakh twenty thousand"…) and the name in 3 of 12. The LLM got **every claim amount right on both sets, and every name on the hand-written set**, including "approx forty five thousand", the corrected "first 90,000… actually 1,35,000", the total "61,000 + 4,500 = 65,500", and the mother's name when her son wrote the email.

**2. The LLM never invented a missing value.** Claim and vehicle numbers that weren't in the email came back as `null` every time: 0 invented values out of 64 absent fields, across all three LLM modes.

**3. Validation didn't catch anything, because every mistake was well-formed.** The retry loop ran **0 times**: every LLM output already matched the schema. The remaining errors were *plausible but wrong*:
- "day before yesterday" on 11 Dec → **10 Dec** (should be 9 Dec). The rules got this wrong too
- "last Saturday" written on 16 Dec → **11 Dec** (that's a Friday; should be 12 Dec)
- "kitchen fire 30th nov" → **2023**-11-30 with the prompt-only version: it borrowed the year from the policy number *POL-2023-…*
- incident city "Salem-Bengaluru" (a highway) instead of Krishnagiri, and "Velachery, Chennai" instead of "Chennai"

Schema validation checks *shape*; it can't know that 11 Dec was a Friday. That needs a date resolver in code (compute "last Saturday" from the email date deterministically) or a cross-check against other records. The small differences between the schema and validated rows (67% vs 75%) come from separate model calls giving slightly different answers, not from the validator.

**4. Constrained decoding helped accuracy a little, not validity.** `qwen2.5:3b` returned valid JSON 100% of the time even with only a prompt. Giving it the schema still raised the all-fields-correct rate (58% → 67% hand-written, 82% → 86% generated), most visibly on dates.

**5. The hybrid wasn't free: rules can be confidently wrong.** In "a bus (TN 01 N 4471) hit my car (TN 38 BZ 9020)" the rule grabbed the *first* registration, the bus's. The LLM picked the right one. "Rules for ids" breaks as soon as an email holds two ids of the same kind.

### What I'd do in production
- **Rules or code for anything computable:** relative dates, amount maths, id formats. **The LLM for anything that needs reading:** who the claimant is, which vehicle, which amount, which city.
- Check **plausibility**, not just format: incident date vs email date and policy dates; claim amount vs sum insured; vehicle on the policy record.
- Send low-confidence or conflicting extractions (rules ≠ LLM) to a human queue instead of auto-filing.

## Run it

Needs [Ollama](https://ollama.com/download) with `qwen2.5:3b` (`ollama pull qwen2.5:3b`). No PyTorch.

```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt

pytest -q                              # 21 tests, no LLM needed
python evaluate.py                     # 62 emails x 3 LLM modes, ~15 min on an RTX 3050
python extract.py data/sample_email.txt
```

## Files

| File | What it does |
|---|---|
| `schema.py` | The contract: a Pydantic model, its JSON schema, format normalisers (`tn 30 ab 1234` → `TN30AB1234`, `1.18 lakh` → `118000`), the grader |
| `extract_llm.py` | Prompt-only, schema-constrained and validated-with-retry extraction; the hybrid merge |
| `extract_rules.py` | The regex/keyword baseline |
| `generate_emails.py` | 50 messy emails with exact ground truth (seeded, reproducible) |
| `data/handwritten.jsonl` | 12 hand-written emails in unseen styles, with ground truth |
| `evaluate.py` | Runs everything; writes `results.json`, `predictions.jsonl`, `examples.md`, plots |
| `extract.py` | Extract any email you give it, with validation status |
| `fake_llm.py`, `test_extraction.py` | A scripted LLM for tests; 21 tests (normalisers, contract, JSON parsing, the retry loop, nulls) |
| `CONCEPTS.md` | Notes and interview questions |
