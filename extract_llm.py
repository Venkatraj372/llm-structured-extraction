"""LLM extraction with a local model (Ollama), three ways:

  prompt          "Return JSON with these fields": parse whatever comes back (it may not be JSON at all)
  schema          constrained decoding: Ollama is given the JSON schema and can ONLY produce matching JSON
  validated       schema + code normalisation + Pydantic validation; on failure, retry with the errors (max 2)
"""
import json
import re
import time
import urllib.error
import urllib.request

from schema import FIELDS, json_schema, normalise, validate

SYSTEM = """You extract structured data from insurance claim emails.
Fields:
- claimant_name: full name of the insured person making the claim (not a relative or lawyer writing for them)
- policy_number: like POL-2024-12345
- claim_number: like CLM-123456, or null if the email gives none
- incident_date: date of the incident as YYYY-MM-DD. Resolve 'yesterday', 'last Friday' etc. using the email's Date line
- incident_type: one of accident, theft, fire, flood, hospitalisation
- incident_city: the city where the incident happened (not where the person lives or works)
- claim_amount: the amount being claimed, in rupees, as an integer (1.5 lakh = 150000). Not deductibles, premiums, fees or past claims
- vehicle_number: the insured vehicle's registration (not another party's), or null if no vehicle is involved
- phone: the claimant's contact mobile number
Use null for anything the email does not state. Never invent values."""

PROMPT_ONLY = SYSTEM + "\nReturn ONLY a JSON object with exactly these keys: " + ", ".join(FIELDS) + "."


class Ollama:
    def __init__(self, model="qwen2.5:3b", host="http://localhost:11434"):
        self.model, self.host = model, host.rstrip("/")

    def check(self):
        try:
            with urllib.request.urlopen(f"{self.host}/api/tags", timeout=5) as r:
                names = {m["name"] for m in json.loads(r.read()).get("models", [])}
        except Exception as e:  # noqa: BLE001
            raise RuntimeError("Ollama is not running: start the Ollama app and retry.") from e
        if self.model not in names and f"{self.model}:latest" not in names:
            raise RuntimeError(f"Run: ollama pull {self.model}")

    def chat(self, messages, schema=None):
        payload = {"model": self.model, "messages": messages, "stream": False,
                   "options": {"temperature": 0, "seed": 0, "num_ctx": 4096, "num_predict": 400}}
        if schema is not None:
            payload["format"] = schema
        req = urllib.request.Request(f"{self.host}/api/chat", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())["message"]["content"]


def parse_json(text):
    """Accept raw JSON or JSON inside ``` fences / surrounding chatter. None if there's no valid JSON object."""
    if text is None:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def email_date_iso(email):
    from extract_rules import email_date
    d = email_date(email)
    return d.isoformat() if d else None


def extract(llm, email, mode="validated", max_retries=2):
    """Returns (record or None, info dict)."""
    t0 = time.time()
    info = {"raw": None, "valid_json": False, "schema_valid": False, "retries": 0, "errors": []}
    if mode == "prompt":
        raw = llm.chat([{"role": "system", "content": PROMPT_ONLY}, {"role": "user", "content": email}])
        info["raw"] = raw
        rec = parse_json(raw)
        info["valid_json"] = rec is not None
    else:
        messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": email}]
        rec = None
        for attempt in range(max_retries + 1 if mode == "validated" else 1):
            raw = llm.chat(messages, schema=json_schema())
            info["raw"] = raw
            rec = parse_json(raw)
            info["valid_json"] = rec is not None
            if mode != "validated" or rec is None:
                break
            rec = normalise(rec)
            _, errors = validate(rec, email_date_iso(email))
            if not errors:
                break
            info["errors"].append(errors)
            if attempt < max_retries:
                info["retries"] += 1
                messages += [{"role": "assistant", "content": raw},
                             {"role": "user", "content": "Your JSON failed validation: " + "; ".join(errors) +
                              ". Re-read the email and return corrected JSON."}]
    if rec is not None:
        info["schema_valid"] = not validate(normalise(rec), email_date_iso(email))[1]
    info["seconds"] = round(time.time() - t0, 2)
    return rec, info


FORMAT_FIELDS = ("policy_number", "claim_number", "vehicle_number", "phone")


def hybrid(rules_record, llm_record):
    """Rules for rigidly formatted ids (when they found one), the LLM for everything that needs understanding."""
    out = dict(normalise(llm_record or {}))
    for f in FORMAT_FIELDS:
        if rules_record.get(f) is not None:
            out[f] = rules_record[f]
    return out
