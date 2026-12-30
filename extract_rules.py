"""Baseline: regex + keyword rules, no ML (the approach of Day 11's rule layer, extended)."""
from datetime import date, datetime, timedelta
import re

from schema import norm_amount, norm_phone, norm_policy, norm_vehicle

CITIES = ["Salem", "Chennai", "Coimbatore", "Madurai", "Trichy", "Erode", "Vellore", "Tirunelveli", "Bengaluru", "Hosur"]
TYPE_WORDS = {"hospitalisation": ["hospital", "admitted", "dengue"], "theft": ["stolen", "theft"],
              "fire": ["fire", "short circuit"], "flood": ["flood", "rain"],
              "accident": ["accident", "hit", "rear-ended", "collision"]}
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
AMOUNT = r"(?:₹|rs\.?|inr)\s*\d[\d,]*(?:\.\d+)?(?:\s*(?:lakh|lac|crore))?"


def email_date(text):
    m = re.search(r"^Date:\s*(.+)$", text, re.M)
    try:
        return datetime.strptime(m.group(1).strip(), "%d %b %Y").date()
    except (AttributeError, ValueError):
        return None


def parse_date(text, sent):
    if re.search(r"\byesterday\b", text, re.I) and sent:
        return (sent - timedelta(days=1)).isoformat()
    m = re.search(r"\blast (" + "|".join(DAYS) + r")\b", text, re.I)
    if m and sent:
        delta = (sent.weekday() - DAYS.index(m.group(1).lower())) % 7 or 7
        return (sent - timedelta(days=delta)).isoformat()
    body = text.split("\n", 3)[-1]                         # skip the header's Date line
    for pat, fmt in ((r"\b(\d{2}/\d{2}/\d{4})\b", "%d/%m/%Y"), (r"\b(\d{1,2}\.\d{1,2}\.\d{4})\b", "%d.%m.%Y"),
                     (r"\b(\d{1,2}-[A-Z][a-z]{2}-\d{4})\b", "%d-%b-%Y"), (r"\b([A-Z][a-z]{2} \d{1,2}, \d{4})\b", "%b %d, %Y")):
        m = re.search(pat, body)
        if m:
            return datetime.strptime(m.group(1), fmt).date().isoformat()
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th) ([A-Z][a-z]+) (\d{4})\b", body)
    if m:
        return datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%d %B %Y").date().isoformat()
    return None


def extract(text):
    sent = email_date(text)
    low = text.lower()
    name = re.search(r"(?:This is|My name is|I am) ([A-Z][a-z]+ [A-Z][a-z]+)", text)
    policy = re.search(r"POL\W*\d{4}\W*\d{5}", text, re.I)
    claim = re.search(r"CLM-\d{6}", text)
    vehicle = re.search(r"\b(?:TN|KA)[\s-]?\d{2}[\s-]?[A-Z]{1,3}[\s-]?\d{4}\b", text, re.I)
    phone = re.search(r"(?:\+91[\s-]?)?0?[6-9]\d{4}[\s-]?\d{5}\b", text)
    # amount: the one in the same sentence as 'claiming' / 'estimate' / 'bill' / 'loss'
    amount = None
    for sentence in text.split("\n"):
        if re.search(r"claiming|estimate|bill|total loss|the total", sentence, re.I):
            m = re.search(AMOUNT, sentence, re.I)
            if m:
                amount = norm_amount(m.group(0))
                break
    # city: the LAST city on the line describing the incident ("I live in X ... happened in Y"), else the first anywhere
    city = None
    body_lines = [l for l in text.split("\n") if not re.match(r"(From|Date|Subject):", l)]
    inc = next((l for l in body_lines if re.search(r"raise a claim|accident|stolen|fire|flood|hospital", l, re.I)), "")
    for scope, pick in ((inc, max), (text, min)):
        found = [(scope.rfind(c) if pick is max else scope.find(c), c) for c in CITIES if c in scope]
        if found:
            city = pick(found)[1]
            break
    itype = next((t for t, words in TYPE_WORDS.items() if any(w in low for w in words)), None)
    return {"claimant_name": name.group(1) if name else None,
            "policy_number": norm_policy(policy.group(0)) if policy else None,
            "claim_number": claim.group(0) if claim else None,
            "incident_date": parse_date(text, sent), "incident_type": itype, "incident_city": city,
            "claim_amount": amount, "vehicle_number": norm_vehicle(vehicle.group(0)) if vehicle else None,
            "phone": norm_phone(phone.group(0)) if phone else None}
