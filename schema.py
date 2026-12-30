"""The target structure (a Pydantic model), its JSON schema, deterministic normalisers, and the grader.

Lesson from Days 17-18: don't trust the model with formats. The LLM extracts; plain code normalises
('tn 30 ab 1234' -> 'TN30AB1234', '₹1.85 lakh' -> 185000) and validates.
"""
from datetime import date
import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator

IncidentType = Literal["accident", "theft", "fire", "flood", "hospitalisation"]
FIELDS = ["claimant_name", "policy_number", "claim_number", "incident_date", "incident_type", "incident_city",
          "claim_amount", "vehicle_number", "phone"]


# ---------------------------------------------------------------- normalisers (format only, never guessing)
def norm_policy(v):
    if v is None:
        return None
    m = re.search(r"POL\W*(\d{4})\W*(\d{5})", str(v), re.I)
    return f"POL-{m.group(1)}-{m.group(2)}" if m else str(v).strip()


def norm_claim(v):
    if v in (None, "", "null", "None", "N/A"):
        return None
    m = re.search(r"CLM\W*(\d{6})", str(v), re.I)
    return f"CLM-{m.group(1)}" if m else str(v).strip()


def norm_vehicle(v):
    if v in (None, "", "null", "None", "N/A"):
        return None
    return re.sub(r"[^A-Z0-9]", "", str(v).upper())


def norm_phone(v):
    if v is None:
        return None
    d = re.sub(r"\D", "", str(v))
    if len(d) == 12 and d.startswith("91"):
        d = d[2:]
    elif len(d) == 11 and d.startswith("0"):
        d = d[1:]
    return f"+91{d}" if len(d) == 10 else str(v)


def norm_amount(v):
    """185400, '1,85,400', '₹1.85 lakh', 'Rs. 185400/-' -> int rupees."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return int(round(v))
    s = str(v).lower().replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(lakh|lac|crore|cr)\b", s)
    if m:
        return int(round(float(m.group(1)) * (10_000_000 if m.group(2).startswith("cr") else 100_000)))
    m = re.search(r"\d+(?:\.\d+)?", s)
    return int(round(float(m.group(0)))) if m else None


def norm_name(v):
    if v is None:
        return None
    return re.sub(r"^(mr|mrs|ms|dr|shri|smt)\.?\s+", "", str(v).strip(), flags=re.I)


NORMALISERS = {"policy_number": norm_policy, "claim_number": norm_claim, "vehicle_number": norm_vehicle,
               "phone": norm_phone, "claim_amount": norm_amount, "claimant_name": norm_name}


def normalise(record):
    out = {f: record.get(f) for f in FIELDS}
    for f, fn in NORMALISERS.items():
        try:
            out[f] = fn(out[f])
        except Exception:  # noqa: BLE001
            pass
    for f in ("incident_type", "incident_city"):
        if isinstance(out[f], str):
            out[f] = out[f].strip().lower() if f == "incident_type" else out[f].strip()
    if out["incident_type"] == "hospitalization":
        out["incident_type"] = "hospitalisation"
    return out


# ---------------------------------------------------------------- the contract
class Claim(BaseModel):
    claimant_name: str = Field(description="Full name of the person making the claim, as introduced in the email")
    policy_number: str = Field(description="Policy number, format POL-YYYY-NNNNN")
    claim_number: Optional[str] = Field(None, description="Claim reference CLM-NNNNNN, or null if not given")
    incident_date: str = Field(description="Date of the incident (not the email date), YYYY-MM-DD")
    incident_type: IncidentType
    incident_city: str = Field(description="City where the incident happened (not necessarily where they live)")
    claim_amount: int = Field(description="Amount being claimed in rupees (not deductibles, premiums or past claims)")
    vehicle_number: Optional[str] = Field(None, description="Vehicle registration, or null if no vehicle is involved")
    phone: str = Field(description="Contact phone number")

    @field_validator("policy_number")
    @classmethod
    def _policy(cls, v):
        if not re.fullmatch(r"POL-\d{4}-\d{5}", v):
            raise ValueError("must look like POL-2024-12345")
        return v

    @field_validator("claim_number")
    @classmethod
    def _claim(cls, v):
        if v is not None and not re.fullmatch(r"CLM-\d{6}", v):
            raise ValueError("must look like CLM-123456 or be null")
        return v

    @field_validator("vehicle_number")
    @classmethod
    def _vehicle(cls, v):
        if v is not None and not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z]{1,3}\d{4}", v):
            raise ValueError("must look like TN30AB1234 or be null")
        return v

    @field_validator("phone")
    @classmethod
    def _phone(cls, v):
        if not re.fullmatch(r"\+91[6-9]\d{9}", v):
            raise ValueError("must be a 10-digit Indian mobile number")
        return v

    @field_validator("incident_date")
    @classmethod
    def _date(cls, v):
        date.fromisoformat(v)
        return v

    @field_validator("claim_amount")
    @classmethod
    def _amount(cls, v):
        if not 100 <= v <= 50_000_000:
            raise ValueError("must be a rupee amount between 100 and 5 crore")
        return v


def json_schema():
    """Schema handed to Ollama for constrained decoding: every field required (nullable ones may be null)."""
    s = Claim.model_json_schema()
    s["required"] = FIELDS
    return s


def validate(record, email_date=None):
    """Returns (claim or None, list of error strings). Adds one cross-field check: no incident after the email."""
    try:
        c = Claim(**record)
    except ValidationError as e:
        return None, [f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors()]
    if email_date and c.incident_date > email_date:
        return None, [f"incident_date: {c.incident_date} is after the email was sent ({email_date})"]
    return c, []


# ---------------------------------------------------------------- grading
def field_correct(field, pred, truth):
    if truth is None:
        return pred in (None, "", "null")
    if pred is None:
        return False
    if field in ("claimant_name", "incident_city"):
        return str(pred).strip().lower() == str(truth).lower()
    return pred == truth


def grade(pred, truth):
    if not pred:                                  # no JSON at all: nothing is correct, not even the null fields
        return {f: False for f in FIELDS}, False
    pred = normalise(pred)
    per_field = {f: field_correct(f, pred.get(f), truth[f]) for f in FIELDS}
    return per_field, all(per_field.values())
