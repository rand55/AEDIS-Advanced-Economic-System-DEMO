# aedis_medical.py
"""
Medical / dental bill transparency + patient verification (illustrative).

The premise, applied to healthcare: when a provider bills public funds for
care, the PATIENT receives an itemized record of every line - each procedure,
what it was, and what it cost - and confirms or disputes each one. The patient
is the inspector. This defeats the two most common billing frauds:

  - phantom billing: charging for visits/procedures that never happened
  - upcoding: billing a more expensive procedure than the one performed

Each sample bill below is illustrative. Costs are representative, not real
fee schedules. At least one bill contains a padded line a patient would
dispute, to show the mechanism catching fraud.

NOTE: This is a demonstration of a verification workflow, NOT a claim that
AEDIS makes care free. Funding ties to the public-needs credit model
(see aedis_reserve.py); this page is about transparency and verification.
"""

# A small library of representative procedures by setting.
# (code, description, typical_cost) - codes are illustrative, CPT/ADA-style.
_MEDICAL_LINES = [
    ("99213", "Office visit, established patient (15 min)", 145),
    ("99214", "Office visit, established patient (25 min)", 215),
    ("80053", "Comprehensive metabolic panel (blood test)", 95),
    ("85025", "Complete blood count (CBC) with differential", 65),
    ("71046", "Chest X-ray, two views", 180),
    ("93000", "Electrocardiogram (ECG) with interpretation", 120),
    ("90471", "Immunization administration", 40),
    ("36415", "Routine blood draw (venipuncture)", 25),
    ("99203", "New patient office visit (30 min)", 230),
    ("70450", "CT scan, head, without contrast", 1150),
    ("99283", "Emergency department visit, moderate severity", 680),
    ("12001", "Simple wound repair (laceration, <2.5cm)", 310),
]

_DENTAL_LINES = [
    ("D0120", "Periodic oral evaluation", 65),
    ("D1110", "Adult dental cleaning (prophylaxis)", 110),
    ("D0274", "Bitewing X-rays (four films)", 75),
    ("D2391", "Resin filling, one surface (posterior)", 195),
    ("D2740", "Crown, porcelain/ceramic", 1250),
    ("D7140", "Tooth extraction, erupted", 220),
    ("D0220", "Periapical X-ray (first film)", 35),
    ("D4341", "Periodontal scaling/root planing (per quadrant)", 280),
]


def _bill(rng, profile):
    """Build one itemized bill from a profile dict."""
    pool = _DENTAL_LINES if profile["setting"] == "dental" else _MEDICAL_LINES
    chosen = rng.sample(pool, profile["num_lines"])
    lines = []
    for i, (code, desc, cost) in enumerate(chosen):
        # small cost variation so bills aren't identical
        amount = cost + rng.choice([0, 0, 0, 5, 10, -5]) 
        lines.append({
            "line_id": f"{profile['id']}-L{i+1}",
            "code": code,
            "description": desc,
            "amount": amount,
            "date": profile["date"],
            # default verification status: patient hasn't acted yet
            "status": "unconfirmed",
            # whether this line is actually legitimate (NOT exposed to the UI as
            # such - the patient judges; this drives the "expected outcome" only
            # for the seeded fraud example)
            "_padded": False,
        })

    # Optionally inject a padded line the patient would dispute.
    if profile.get("padded_line"):
        p = profile["padded_line"]
        lines.append({
            "line_id": f"{profile['id']}-LX",
            "code": p["code"],
            "description": p["description"],
            "amount": p["amount"],
            "date": profile["date"],
            "status": "unconfirmed",
            "_padded": True,
        })

    total = sum(l["amount"] for l in lines)
    return {
        "id": profile["id"],
        "provider": profile["provider"],
        "provider_type": profile["provider_type"],
        "setting": profile["setting"],
        "patient_ref": profile["patient_ref"],
        "date": profile["date"],
        "visit_summary": profile["visit_summary"],
        "lines": lines,
        "total": total,
        "has_padded_line": bool(profile.get("padded_line")),
    }


def sample_bills():
    """A deterministic set of illustrative itemized bills for the demo."""
    import random
    rng = random.Random("aedis-medical")

    profiles = [
        {
            "id": "BILL-1001",
            "provider": "Cedar Valley Family Clinic",
            "provider_type": "Primary care clinic",
            "setting": "medical",
            "patient_ref": "Patient #4471 (you)",
            "date": "2026-05-12",
            "visit_summary": "Annual check-up with routine bloodwork.",
            "num_lines": 4,
            "padded_line": None,
        },
        {
            "id": "BILL-1002",
            "provider": "Riverside Emergency Department",
            "provider_type": "Hospital (ER)",
            "setting": "medical",
            "patient_ref": "Patient #4471 (you)",
            "date": "2026-05-28",
            "visit_summary": "ER visit for a deep cut to the hand; stitches.",
            "num_lines": 3,
            # padded: a CT scan that was never performed
            "padded_line": {
                "code": "70450",
                "description": "CT scan, head, without contrast",
                "amount": 1150,
            },
        },
        {
            "id": "BILL-1003",
            "provider": "Bright Smile Dental",
            "provider_type": "Dental practice",
            "setting": "dental",
            "patient_ref": "Patient #4471 (you)",
            "date": "2026-06-03",
            "visit_summary": "Routine cleaning and one filling.",
            "num_lines": 4,
            "padded_line": None,
        },
    ]
    return [_bill(rng, p) for p in profiles]


def public_bill_view(bill):
    """What the UI receives for the PATIENT'S OWN private view - strips the
    internal _padded marker so the patient judges each line on its own."""
    out = dict(bill)
    out["lines"] = [{k: v for k, v in ln.items() if k != "_padded"}
                    for ln in bill["lines"]]
    return out


def public_ledger_view(bill):
    """What goes on the PUBLIC ledger: de-identified. The money is public; the
    clinical detail is NOT. Patients appear as anonymous references and line
    descriptions collapse to broad categories - never the specific procedure.
    This is the privacy model: transparency of spending without exposing what
    care a specific person received."""
    # collapse each line to a broad category, not the specific procedure
    category = _category_for_setting(bill["setting"])
    return {
        "id": bill["id"],
        "provider": bill["provider"],
        "provider_type": bill["provider_type"],
        "date": bill["date"],
        "patient_ref": "Anonymized patient",   # John/Jane Doe
        "category": category,
        "line_count": len(bill["lines"]),
        "total": bill["total"],
        # aggregate verification state only - how much of this provider's billing
        # has been patient-confirmed vs. disputed, never which procedure
        "verified_note": "Per-line detail is private to the patient; only totals "
                         "and verification status are public.",
    }


def _category_for_setting(setting):
    return "Dental care" if setting == "dental" else "Medical care"


def provider_public_summary():
    """Aggregate, de-identified public figures per provider - the kind of thing
    anyone could audit on the public ledger without seeing any patient's care."""
    bills = sample_bills()
    by_provider = {}
    for b in bills:
        p = by_provider.setdefault(b["provider"], {
            "provider": b["provider"], "provider_type": b["provider_type"],
            "category": _category_for_setting(b["setting"]),
            "patients": 0, "total_billed": 0, "lines": 0,
        })
        p["patients"] += 1
        p["total_billed"] += b["total"]
        p["lines"] += len(b["lines"])
    return list(by_provider.values())


def expected_dispute_line(bill):
    """For the demo: which line_id (if any) is the padded one a patient would
    dispute. Used only to script the 'caught fraud' example, never to pre-judge
    for the user."""
    for ln in bill["lines"]:
        if ln.get("_padded"):
            return ln["line_id"]
    return None
