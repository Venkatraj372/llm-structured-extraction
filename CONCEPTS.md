# Day 21: Core concepts

## 1. Structured extraction
Turning unstructured text (emails, PDFs, chats) into typed records. It's one of the most common LLM uses in business: claims intake, invoices, KYC, support tickets, CVs.

## 2. Ways to get JSON from an LLM
- **Prompt only:** "return JSON". The model may add chatter, code fences, trailing commas, missing keys, or invented keys.
- **JSON mode:** guarantees *some* valid JSON, but not your keys or types.
- **Structured outputs / constrained decoding:** the decoder is only allowed tokens that keep the output valid under a JSON schema (grammar-based sampling: Ollama `format`, llama.cpp GBNF, OpenAI structured outputs, Outlines, `instructor`). Valid shape is guaranteed; correct *values* are not.
- **Function/tool calling:** the same idea, with the schema given as a tool's parameters.

## 3. Validate, then retry
- A **contract** (Pydantic, JSON Schema, Zod): types, formats (regex), enums, ranges, required vs optional (nullable).
- **Cross-field checks:** the incident can't be after the email; a motor claim should have a vehicle.
- **Normalise in code first** (phone and id formats, "1.5 lakh" → 150000, date formats), *then* validate. Don't ask the model to do what a regex does perfectly.
- **On failure:** send the specific errors back and retry (bounded), then route to a **human-review queue** rather than guessing.

## 4. What validation can and can't catch
- **Catches:** wrong formats, impossible values, missing required fields, invalid enums.
- **Can't catch:** a *plausible but wrong* value. A decoy amount (₹10,000 deductible instead of the ₹5,60,000 claim) passes every format check. That needs better extraction (prompting with field definitions, examples), cross-checks against other systems (the policy database), or human review.

## 5. Rules vs LLMs vs hybrid
- **Rules:** fast, free, explainable, perfect on the formats they were written for, brittle on anything new.
- **LLMs:** handle paraphrase, context ("my mother's policy", "the bus vs my car"), words for numbers, and relative dates. They're slower, cost compute, and can hallucinate.
- **Hybrid:** rules or validators for rigid, high-precision fields; the LLM for semantic ones. Common in production.

## 6. Evaluating extraction
- **Field-level** accuracy (per field) and **record-level** exact match: one wrong field can block automation.
- **Null handling:** does it invent values for absent fields?
- **Test on data the system wasn't built from**, otherwise you're measuring how well you memorised your own formats.
- Track latency and cost per document, and the share routed to human review.

## 7. Interview questions
1. JSON mode vs structured outputs vs tool calling: what does each guarantee?
2. How does constrained decoding work?
3. What can schema validation not catch? How would you catch it?
4. When would you use rules instead of an LLM for extraction?
5. How do you evaluate an extraction system? Why test on data from a different source?
6. How do you handle documents where the model is unsure?
