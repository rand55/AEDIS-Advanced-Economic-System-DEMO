# aedis_public_world.py
"""
Seeded demonstration world for the AEDIS Public Transparency Portal.

This is a MOCK ledger - made-up jobs and companies presented the way a real
public AEDIS ledger would look. It is NOT a real blockchain and is not wired
to anything live; it exists to let a viewer FEEL what radical transparency
over public works would look like.

Structure mirrors the city -> state -> country tiers the portal navigates:
each job belongs to a city, each city to a state, each state to the country.
The country/state views are roll-ups of the same underlying jobs.

Honesty mix (deliberate):
  - Most jobs are clean: claimed work tracks verified work.
  - A few are openly FLAGGED (already caught).
  - Two are SUBTLE scams: they look normal at a glance and only reveal the
    claim-vs-verified gap if you open them and read carefully. Crucially, some
    HONEST jobs also look 'a little off' for innocent reasons, so 'messy
    numbers' is not itself the tell - you have to actually read.

Each job carries:
  status: active | completed | flagged
  is_scam: ground-truth (the portal does NOT show this directly; it's here so
           the UI can later score whether a player correctly spotted it)
  claimed_pct / verified_pct: the heart of it. A wide gap = claims outrunning
           independently verified delivery. Honest jobs keep these close.
  payments: list of {tick/date label, amount, note}
  materials: list of {item, spec_claimed, spec_delivered, note}
  timeline: list of {label, note}
"""

COUNTRY = "United States"

# ---- The seeded jobs --------------------------------------------------------
JOBS = [
    # ---------------- Seattle, WA ----------------
    {
        "id": "WA-SEA-0001",
        "city": "Seattle", "state": "WA",
        "category": "Clinic Construction",
        "title": "Beacon Hill Community Clinic",
        "company": "Puget Healthcare Builders",
        "aedis_id": "AEDIS-WA-1003",
        "budget": 4200000,
        "status": "active",
        "is_scam": False,
        "claimed_pct": 60, "verified_pct": 58,
        "summary": "New 12-room community clinic. On schedule, claims and "
                   "independent inspections track closely.",
        "payments": [
            {"label": "Milestone 1 - foundation", "amount": 1100000, "note": "Verified by site inspector"},
            {"label": "Milestone 2 - framing", "amount": 1400000, "note": "Verified by site inspector"},
        ],
        "materials": [
            {"item": "Structural steel", "spec_claimed": "ASTM A992", "spec_delivered": "ASTM A992", "note": "Mill certs on file"},
            {"item": "Concrete", "spec_claimed": "5000 psi", "spec_delivered": "5000 psi", "note": "Batch tickets match"},
        ],
        "timeline": [
            {"label": "Awarded", "note": "Open bid, 4 bidders"},
            {"label": "Foundation complete", "note": "2 days ahead"},
            {"label": "Framing in progress", "note": ""},
        ],
    },
    {
        "id": "WA-SEA-0002",
        "city": "Seattle", "state": "WA",
        "category": "Road Construction",
        "title": "Rainier Ave S Repaving",
        "company": "Sound Paving & Grading",
        "aedis_id": "AEDIS-WA-1006",
        "budget": 1850000,
        "status": "completed",
        "is_scam": False,
        "claimed_pct": 100, "verified_pct": 100,
        "summary": "2.1 mile repave. Completed slightly under budget - contractor "
                   "hit a good asphalt price. (Looks 'off' but is legitimately efficient.)",
        "payments": [
            {"label": "Completion", "amount": 1720000, "note": "Final spend below budget - surplus returned"},
        ],
        "materials": [
            {"item": "Hot-mix asphalt", "spec_claimed": "HMA Class 1/2in", "spec_delivered": "HMA Class 1/2in", "note": "Tonnage matches survey"},
        ],
        "timeline": [
            {"label": "Awarded", "note": ""},
            {"label": "Completed", "note": "Returned $130k surplus to region pool"},
        ],
    },
    {
        # SUBTLE SCAM #1 - cheap materials substituted, claims look normal
        "id": "WA-SEA-0003",
        "city": "Seattle", "state": "WA",
        "category": "Road Construction",
        "title": "West Seattle Bridge Approach Resurfacing",
        "company": "Cascade Surface Co.",
        "aedis_id": "AEDIS-WA-3107",
        "budget": 2600000,
        "status": "active",
        "is_scam": True,
        "claimed_pct": 75, "verified_pct": 72,  # gap is SMALL - not the tell
        "summary": "Resurfacing project, reportedly on track. Payments and progress "
                   "look ordinary at a glance.",
        "payments": [
            {"label": "Milestone 1", "amount": 900000, "note": "Approved"},
            {"label": "Milestone 2", "amount": 1000000, "note": "Approved"},
        ],
        "materials": [
            # The tell is HERE, buried: claimed premium binder, delivered a cheaper grade.
            {"item": "Asphalt binder", "spec_claimed": "PG 70-22 (polymer-modified)",
             "spec_delivered": "PG 64-22 (standard)",
             "note": "Delivery ticket grade differs from contracted grade"},
            {"item": "Aggregate base", "spec_claimed": "Crushed, 4in", "spec_delivered": "Crushed, 4in", "note": "Matches"},
        ],
        "timeline": [
            {"label": "Awarded", "note": ""},
            {"label": "Milestone 1 paid", "note": ""},
            {"label": "Milestone 2 paid", "note": "Binder delivery logged - grade mismatch not yet reviewed"},
        ],
    },
    # ---------------- Tacoma, WA ----------------
    {
        "id": "WA-TAC-0004",
        "city": "Tacoma", "state": "WA",
        "category": "Medical Research",
        "title": "South Sound Diabetes Outcomes Study",
        "company": "Northwest Medical Labs",
        "aedis_id": "AEDIS-WA-1007",
        "budget": 980000,
        "status": "active",
        "is_scam": False,
        "claimed_pct": 40, "verified_pct": 39,
        "summary": "18-month outcomes study. Enrollment and milestones independently verified.",
        "payments": [
            {"label": "Enrollment milestone", "amount": 300000, "note": "412 participants verified by IRB"},
        ],
        "materials": [
            {"item": "Lab assays", "spec_claimed": "HbA1c panel", "spec_delivered": "HbA1c panel", "note": "Vendor invoices match"},
        ],
        "timeline": [
            {"label": "Awarded", "note": "Research-entity credential verified"},
            {"label": "Enrollment hit", "note": "On plan"},
        ],
    },
    {
        # OPENLY FLAGGED - already caught, shown as what a catch looks like
        "id": "WA-TAC-0005",
        "city": "Tacoma", "state": "WA",
        "category": "Housing",
        "title": "Hilltop Affordable Housing - Phase 2",
        "company": "Evergreen General Contractors",
        "aedis_id": "AEDIS-WA-1005",
        "budget": 7400000,
        "status": "flagged",
        "is_scam": True,
        "flag_severity": "serious",
        "flag_reason": "Claimed 80% complete; site inspection verified 41%. Payments drawn against unverified progress. Payment hold placed pending investigation.",
        "claimed_pct": 80, "verified_pct": 41,  # WIDE gap - this one's already flagged
        "summary": "Contractor claimed 80% complete; site inspection verified 41%. "
                   "Payments drawn against unverified progress. FLAGGED for review.",
        "payments": [
            {"label": "Draw 1", "amount": 2000000, "note": "Verified"},
            {"label": "Draw 2", "amount": 2200000, "note": "Verified"},
            {"label": "Draw 3", "amount": 1800000, "note": "Drawn against 80% claim - inspection found 41%"},
        ],
        "materials": [
            {"item": "Framing lumber", "spec_claimed": "Delivered for 60 units", "spec_delivered": "On site for 31 units", "note": "Shortfall"},
        ],
        "timeline": [
            {"label": "Awarded", "note": ""},
            {"label": "Draw 3 requested", "note": "Triggered inspection"},
            {"label": "FLAGGED", "note": "Claim/verification gap exceeded threshold"},
        ],
    },
    # ---------------- Portland, OR ----------------
    {
        "id": "OR-PDX-0006",
        "city": "Portland", "state": "OR",
        "category": "Power Grid",
        "title": "Eastside Substation Upgrade",
        "company": "Willamette Power Co.",
        "aedis_id": "AEDIS-OR-2001",
        "budget": 5300000,
        "status": "active",
        "is_scam": False,
        "claimed_pct": 55, "verified_pct": 55,
        "summary": "Substation capacity upgrade. Claims and verification in lockstep.",
        "payments": [
            {"label": "Equipment delivery", "amount": 2400000, "note": "Transformers verified on site"},
        ],
        "materials": [
            {"item": "Power transformer", "spec_claimed": "115kV/12.47kV", "spec_delivered": "115kV/12.47kV", "note": "Serial numbers logged"},
        ],
        "timeline": [
            {"label": "Awarded", "note": ""},
            {"label": "Equipment on site", "note": ""},
        ],
    },
    {
        "id": "OR-PDX-0007",
        "city": "Portland", "state": "OR",
        "category": "Medical Research",
        "title": "Pediatric Asthma Care Program",
        "company": "Rosewood Care Network",
        "aedis_id": "AEDIS-OR-4408",
        "budget": 3100000,
        "status": "active",
        "is_scam": False,
        "claimed_pct": 50, "verified_pct": 47,
        "summary": "Community care program. A reporting lag put verified slightly "
                   "behind claimed; reconciled next cycle. (Looks 'off,' is innocent.)",
        "payments": [
            {"label": "Quarter 1", "amount": 800000, "note": "Caseload verified"},
            {"label": "Quarter 2", "amount": 750000, "note": "Verification pending data sync"},
        ],
        "materials": [
            {"item": "Inhaler/spacer kits", "spec_claimed": "1,200 kits", "spec_delivered": "1,180 kits", "note": "20 backordered, reconciled"},
        ],
        "timeline": [
            {"label": "Awarded", "note": ""},
            {"label": "Q2 reporting lag", "note": "Data sync scheduled - not a discrepancy"},
        ],
    },
    {
        # SUBTLE SCAM #2 - the 'ghost beneficiaries' care scam (your example)
        "id": "OR-PDX-0008",
        "city": "Portland", "state": "OR",
        "category": "Medical Research",
        "title": "Youth Wellness & Meals Program",
        "company": "Brightpath Youth Services",
        "aedis_id": "AEDIS-OR-4471",
        "budget": 4900000,
        "status": "active",
        "is_scam": True,
        # Gap is modest, not screaming. The tell is in the beneficiary detail.
        "claimed_pct": 65, "verified_pct": 60,
        "summary": "Meals and after-school care, reportedly serving hundreds of kids. "
                   "Progress looks ordinary; payments on schedule.",
        "payments": [
            {"label": "Month 1-2", "amount": 1300000, "note": "Approved on roster submission"},
            {"label": "Month 3-4", "amount": 1300000, "note": "Approved on roster submission"},
        ],
        "materials": [
            # The tell, buried in 'beneficiaries': claimed enrollment vs independently verified.
            {"item": "Enrolled children (claimed)", "spec_claimed": "640 enrolled",
             "spec_delivered": "108 independently verified",
             "note": "Roster names submitted; third-party headcount far lower"},
            {"item": "Meals served (billed)", "spec_claimed": "38,400 meals",
             "spec_delivered": "Invoiced; delivery receipts cover ~6,500",
             "note": "Receipts on file cover a fraction of billed meals"},
        ],
        "timeline": [
            {"label": "Awarded", "note": "Provider credential on file"},
            {"label": "Rosters submitted", "note": "Self-reported enrollment"},
            {"label": "Payments approved", "note": "Approved against roster, not headcount"},
        ],
    },
    # ---------------- Boise, ID ----------------
    {
        "id": "ID-BOI-0009",
        "city": "Boise", "state": "ID",
        "category": "Road Construction",
        "title": "Front St Bridge Joint Repair",
        "company": "High Desert Civil",
        "aedis_id": "AEDIS-ID-5501",
        "budget": 720000,
        "status": "completed",
        "is_scam": False,
        "claimed_pct": 100, "verified_pct": 100,
        "summary": "Expansion-joint replacement. Completed and verified.",
        "payments": [{"label": "Completion", "amount": 715000, "note": "Verified"}],
        "materials": [
            {"item": "Modular joint", "spec_claimed": "Steel, 4in movement", "spec_delivered": "Steel, 4in movement", "note": "Matches"},
        ],
        "timeline": [{"label": "Awarded", "note": ""}, {"label": "Completed", "note": "Inspection passed"}],
    },
    {
        # OPENLY FLAGGED - regulation bypass on roadwork
        "id": "ID-BOI-0010",
        "city": "Boise", "state": "ID",
        "category": "Road Construction",
        "title": "Cole Rd Widening",
        "company": "Canyon Roadworks LLC",
        "aedis_id": "AEDIS-ID-5522",
        "budget": 3300000,
        "status": "flagged",
        "is_scam": True,
        "flag_severity": "serious",
        "flag_reason": "Base course poured without the required compaction testing on several lifts to save time; caught on inspection. Work order halted for re-testing.",
        "claimed_pct": 70, "verified_pct": 68,
        "summary": "Crew poured base course without the required compaction testing "
                   "to save time. Caught on inspection. FLAGGED.",
        "payments": [{"label": "Milestone 1", "amount": 1500000, "note": "Approved"}],
        "materials": [
            {"item": "Compaction testing", "spec_claimed": "Per spec, every lift",
             "spec_delivered": "Skipped on 3 of 7 lifts", "note": "Regulation bypass"},
        ],
        "timeline": [
            {"label": "Awarded", "note": ""},
            {"label": "FLAGGED", "note": "Missing required compaction tests"},
        ],
    },
    # A few more honest jobs to make the country view feel populated
    {
        "id": "WA-SPO-0011", "city": "Spokane", "state": "WA",
        "category": "Clinic Construction", "title": "North Spokane Urgent Care",
        "company": "Columbia Infrastructure Group", "aedis_id": "AEDIS-WA-1008",
        "budget": 2800000, "status": "active", "is_scam": False,
        "claimed_pct": 30, "verified_pct": 30,
        "summary": "Urgent care build, early stage, tracking clean.",
        "payments": [{"label": "Mobilization", "amount": 400000, "note": "Verified"}],
        "materials": [{"item": "Sitework", "spec_claimed": "Per plan", "spec_delivered": "Per plan", "note": "Matches"}],
        "timeline": [{"label": "Awarded", "note": ""}],
    },
    {
        "id": "OR-EUG-0012", "city": "Eugene", "state": "OR",
        "category": "Power Grid", "title": "Solar Microgrid - Civic Center",
        "company": "Cascade Grid Solutions", "aedis_id": "AEDIS-WA-1001",
        "budget": 1600000, "status": "active", "is_scam": False,
        "claimed_pct": 45, "verified_pct": 44,
        "summary": "Rooftop + storage microgrid. Clean.",
        "payments": [{"label": "Panels delivered", "amount": 600000, "note": "Verified"}],
        "materials": [{"item": "PV modules", "spec_claimed": "450W mono", "spec_delivered": "450W mono", "note": "Matches"}],
        "timeline": [{"label": "Awarded", "note": ""}],
    },
    {
        "id": "ID-IDF-0013", "city": "Idaho Falls", "state": "ID",
        "category": "Housing", "title": "Veterans Transitional Housing",
        "company": "High Desert Civil", "aedis_id": "AEDIS-ID-5501",
        "budget": 5100000, "status": "active", "is_scam": False,
        "claimed_pct": 52, "verified_pct": 51,
        "summary": "24-unit transitional housing. Tracking clean.",
        "payments": [{"label": "Foundation + framing", "amount": 2600000, "note": "Verified"}],
        "materials": [{"item": "Framing", "spec_claimed": "For 24 units", "spec_delivered": "For 24 units", "note": "Matches"}],
        "timeline": [{"label": "Awarded", "note": ""}, {"label": "Framing verified", "note": ""}],
    },
    {
        "id": "WA-SEA-0014", "city": "Seattle", "state": "WA",
        "category": "Medical Research", "title": "Harborview Trauma Data Initiative",
        "company": "Olympia BioResearch Institute", "aedis_id": "AEDIS-WA-1004",
        "budget": 1250000, "status": "completed", "is_scam": False,
        "claimed_pct": 100, "verified_pct": 100,
        "summary": "Completed research initiative, fully verified.",
        "payments": [{"label": "Final", "amount": 1250000, "note": "Verified"}],
        "materials": [{"item": "Data systems", "spec_claimed": "Per scope", "spec_delivered": "Per scope", "note": "Matches"}],
        "timeline": [{"label": "Awarded", "note": ""}, {"label": "Completed", "note": "Peer-reviewed output delivered"}],
    },
]


# ---- Roll-up helpers --------------------------------------------------------

def all_states():
    return sorted({j["state"] for j in JOBS})


def cities_in(state):
    return sorted({j["city"] for j in JOBS if j["state"] == state})


def jobs_for(scope, value):
    """scope in {'country','state','city'}; value is the state/city name (ignored for country)."""
    if scope == "country":
        return list(JOBS)
    if scope == "state":
        return [j for j in JOBS if j["state"] == value]
    if scope == "city":
        return [j for j in JOBS if j["city"] == value]
    return []


def summarize(jobs):
    """Aggregate stats for a tier view."""
    total_budget = sum(j["budget"] for j in jobs)
    by_status = {}
    for j in jobs:
        by_status[j["status"]] = by_status.get(j["status"], 0) + 1
    flagged = by_status.get("flagged", 0)
    return {
        "job_count": len(jobs),
        "total_budget": total_budget,
        "active": by_status.get("active", 0),
        "completed": by_status.get("completed", 0),
        "flagged": flagged,
    }


def public_job_view(job):
    """What the portal exposes for a job. Note: is_scam is deliberately NOT
    included - the portal shows the evidence (claimed vs verified, materials,
    payments) and lets the viewer judge, exactly like the real premise."""
    return {
        "id": job["id"],
        "city": job["city"], "state": job["state"],
        "category": job["category"], "title": job["title"],
        "company": job["company"], "aedis_id": job["aedis_id"],
        "budget": job["budget"], "status": job["status"],
        "claimed_pct": job["claimed_pct"], "verified_pct": job["verified_pct"],
        "flag_reason": job.get("flag_reason"),
        "flag_severity": job.get("flag_severity"),
        "summary": job["summary"],
        "payments": job["payments"], "materials": job["materials"],
        "timeline": job["timeline"],
    }
