"""Generate realistic, messy insurance claim emails with exact ground truth.

Every email is built from known field values, so the correct answer is never in doubt. The hard parts are deliberate:
  - one field, many formats: '₹1,85,400', 'Rs. 1.85 lakh', 'INR 185400'; '14/11/2026', '14th Nov 2026', 'yesterday'
  - decoy numbers: a deductible, last year's claim or the premium sit next to the real claim amount
  - decoy cities: 'I live in Salem but the accident happened in Coimbatore'
  - optional fields: no claim number yet, no vehicle for a hospital claim -> the answer must be null
All people, companies and ids are FICTIONAL.

    python generate_emails.py      # writes data/emails.jsonl (50 emails)
"""
from datetime import date, timedelta
import json
from pathlib import Path
import random

OUT = Path(__file__).parent / "data" / "emails.jsonl"
FIRST = ["Karthik", "Priya", "Arun", "Divya", "Suresh", "Meena", "Rahul", "Anitha", "Vijay", "Lakshmi", "Ganesh",
         "Kavya", "Ramesh", "Nithya", "Sanjay", "Deepa", "Manoj", "Revathi", "Ashok", "Swathi", "Harish", "Janani"]
LAST = ["Raman", "Iyer", "Natarajan", "Pillai", "Subramanian", "Krishnan", "Rao", "Menon", "Shankar", "Murugan"]
CITIES = ["Salem", "Chennai", "Coimbatore", "Madurai", "Trichy", "Erode", "Vellore", "Tirunelveli", "Bengaluru", "Hosur"]
TYPES = {
    "accident": ["my car was hit by a lorry near the {city} bypass", "I had an accident at a signal in {city}",
                 "another vehicle rear-ended my car in {city}"],
    "theft": ["my two-wheeler was stolen from outside my office in {city}", "my car was stolen from a parking lot in {city}"],
    "fire": ["there was a fire in our kitchen at our house in {city}", "a short circuit caused a fire in my shop in {city}"],
    "flood": ["heavy rain flooded the ground floor of our house in {city}", "flood water entered my house in {city}"],
    "hospitalisation": ["my father was admitted to a hospital in {city} for a heart procedure",
                        "I was hospitalised in {city} for dengue"],
}
MOTOR = {"accident", "theft"}


def fmt_amount(x, rng):
    lakh = x / 100_000
    indian = f"{x:,}"
    if x >= 100_000:          # Indian grouping: 1,85,400
        s = str(x)
        indian = s[:-3]
        indian = ",".join([indian[max(0, i - 2):i] for i in range(len(indian), 0, -2)][::-1]) + "," + s[-3:]
    options = [f"₹{indian}", f"Rs. {indian}", f"INR {x}", f"₹{indian}/-"]
    if x % 1000 == 0 and x >= 100_000:          # only when 'X.YZ lakh' states the amount exactly
        options.append(f"Rs {lakh:.2f} lakh".replace(".00 ", " ").replace("0 lakh", " lakh").replace(". lakh", " lakh"))
    return rng.choice(options)


def fmt_date(d, sent, rng, allow_relative=True):
    if allow_relative and (sent - d).days == 1 and rng.random() < 0.7:
        return "yesterday"
    if allow_relative and 2 <= (sent - d).days <= 6 and rng.random() < 0.4:
        return f"last {d.strftime('%A')}"
    day = d.day
    suf = "th" if 11 <= day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    return rng.choice([d.strftime("%d/%m/%Y"), f"{day}{suf} {d.strftime('%B %Y')}", f"{d.strftime('%b')} {day}, {d.year}",
                       f"{day}-{d.strftime('%b')}-{d.year}", f"{day}.{d.month}.{d.year}"])


def fmt_vehicle(v, rng):
    st, num, ser, last4 = v[:2], v[2:4], v[4:-4], v[-4:]
    return rng.choice([f"{st} {num} {ser} {last4}", f"{st}-{num}-{ser}-{last4}", v.lower(), v, f"{st}{num} {ser}{last4}"])


def fmt_phone(p, rng):
    d = p[3:]
    return rng.choice([f"+91 {d[:5]} {d[5:]}", d, f"0{d[:5]}-{d[5:]}", f"+91-{d}", f"{d[:5]} {d[5:]}"])


def fmt_policy(p, rng):
    y, n = p.split("-")[1], p.split("-")[2]
    return rng.choice([p, f"POL/{y}/{n}", f"pol-{y}-{n}", f"POL {y} {n}"])


def make_email(i, rng):
    name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
    sent = date(2026, 12, 1) + timedelta(days=rng.randint(0, 14))
    inc_date = sent - timedelta(days=rng.choice([1, 1, 2, 3, 5, 9, 14, 20]))
    itype = rng.choice(list(TYPES))
    home = rng.choice(CITIES)
    city = home if rng.random() < 0.5 else rng.choice([c for c in CITIES if c != home])
    amount = rng.choice([18_500, 42_000, 76_250, 1_18_000, 1_85_400, 2_40_000, 3_75_500, 5_60_000, 64_999, 9_800])
    policy = f"POL-{rng.choice([2022, 2023, 2024, 2025])}-{rng.randint(10000, 99999)}"
    claim = f"CLM-{rng.randint(100000, 999999)}" if rng.random() < 0.5 else None
    vehicle = None
    if itype in MOTOR:
        vehicle = f"{rng.choice(['TN', 'KA'])}{rng.randint(1, 99):02d}{rng.choice(['A', 'AB', 'BX', 'Z', 'CK'])}{rng.randint(1000, 9999)}"
    phone = f"+91{rng.choice('6789')}{rng.randint(100000000, 999999999)}"
    truth = {"claimant_name": name, "policy_number": policy, "claim_number": claim,
             "incident_date": inc_date.isoformat(), "incident_type": itype, "incident_city": city,
             "claim_amount": amount, "vehicle_number": vehicle, "phone": phone}

    what = rng.choice(TYPES[itype]).format(city=city)
    when = fmt_date(inc_date, sent, rng)
    on_when = when[0].upper() + when[1:] if when == "yesterday" or when.startswith("last ") else f"On {when}"
    amt = fmt_amount(amount, rng)
    decoy_amt = fmt_amount(rng.choice([5_000, 10_000, 12_300, 25_000, 40_000]), rng)
    decoy_line = rng.choice([f"My policy has a deductible of {decoy_amt}.",
                             f"Last year I had a separate claim of {decoy_amt} which was settled.",
                             f"I pay an annual premium of {decoy_amt}.",
                             f"The surveyor's visit fee of {decoy_amt} was already paid by me."])
    home_line = f"I live in {home}, " if city != home and rng.random() < 0.8 else ""
    intro = rng.choice([f"This is {name}.", f"My name is {name}.", f"I am {name}, a policyholder with DemoSure."])
    lines = [
        f"From: {name.split()[0].lower()}.{name.split()[1].lower()}@example.com",
        f"Date: {sent.strftime('%d %b %Y')}",
        f"Subject: {rng.choice(['Claim request', 'Urgent - claim', 'Insurance claim for ' + itype, 'Re: my policy'])}",
        "",
        rng.choice(["Dear Claims Team,", "Hello,", "Hi team,", "Respected Sir/Madam,"]),
        "",
        f"{intro} {home_line}and I want to raise a claim. {on_when}, {what}." if home_line else
        f"{intro} I want to raise a claim. {on_when}, {what}.",
        f"My policy number is {fmt_policy(policy, rng)}." if rng.random() < 0.5 else
        f"Policy no: {fmt_policy(policy, rng)}",
    ]
    if vehicle:
        lines.append(rng.choice([f"The vehicle registration is {fmt_vehicle(vehicle, rng)}.",
                                 f"Vehicle no. {fmt_vehicle(vehicle, rng)}"]))
    lines.append(rng.choice([f"The total {('repair estimate' if itype in ('accident', 'fire', 'flood') else 'loss' if itype == 'theft' else 'hospital bill')} is {amt}.",
                             f"I am claiming {amt} for this."]))
    lines.insert(rng.randint(7, len(lines)), decoy_line)
    if claim:
        lines.append(rng.choice([f"I already registered it on the app and got claim number {claim}.",
                                 f"(Reference: {claim})"]))
    lines += ["", f"Please call me on {fmt_phone(phone, rng)} if you need anything.", "",
              rng.choice(["Regards,", "Thanks,", "Thank you,"]), rng.choice([name, name.split()[0], f"{name.split()[0]} {name.split()[1][0]}."])]
    return {"id": i + 1, "email": "\n".join(lines), "truth": truth,
            "hard_cases": {"relative_date": when in ("yesterday",) or when.startswith("last "),
                           "two_cities": bool(home_line), "no_claim_number": claim is None,
                           "no_vehicle": vehicle is None}}


def generate(n=50, seed=21):
    rng = random.Random(seed)
    return [make_email(i, rng) for i in range(n)]


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    emails = generate()
    with open(OUT, "w", encoding="utf-8") as f:
        for e in emails:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"wrote {len(emails)} emails to {OUT}")
    print(emails[0]["email"])
    print(json.dumps(emails[0]["truth"], indent=2))
