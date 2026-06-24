# aedis_registry.py
"""
The AEDIS company registry for the US (Washington State) slice.

Design notes (per the game design discussion):
- Every company here is ALREADY registered with AEDIS and has a valid AEDIS
  ID. Unregistered companies never reach the bid screen at all - registration
  is a wall, not a flag. So the player only ever sees legitimate businesses.
- What the player DOES catch is an ELIGIBILITY MISMATCH: a real registered
  company bidding on a job they aren't licensed for - wrong job type, wrong
  state, or an expired credential.

Each job type maps to the real-world credential category a contractor would
need. These are simplified but grounded in how US licensing actually works.
"""
from datetime import date

# --- Job types and the license category each one requires -------------------
# Keyed by the project_type string used elsewhere in the app.
JOB_TYPES = {
    "power_grid": {
        "label": "Energy / Power Grid",
        "required_license": "electrical_highvoltage",
        "blurb": "Grid-scale electrical work. Requires a high-voltage / utility "
                 "electrical contractor credential.",
    },
    "road": {
        "label": "Road Construction",
        "required_license": "heavy_highway",
        "blurb": "Civil heavy-highway construction. Requires a DOT-prequalified "
                 "heavy/highway contractor license.",
    },
    "clinic": {
        "label": "Clinic Construction",
        "required_license": "healthcare_facility",
        "blurb": "Healthcare facility construction. Requires a general building "
                 "license with a healthcare-facility certification.",
    },
    "medical_research": {
        "label": "Medical Research",
        "required_license": "research_entity",
        "blurb": "Medical research program. Requires a registered research "
                 "entity credential (IRB + biosafety), NOT a construction license.",
    },
}

# --- The registered company roster ------------------------------------------
# Each company is a real registered AEDIS business. Their `licenses` list is
# what determines which jobs/states/dates they're actually eligible for.
# A license = (category, state, expiry_date).
#
# The roster is deliberately mixed: some companies are cleanly eligible for
# WA jobs, others will flag (wrong category, wrong state, or expired) so the
# player has real catches to make.
COMPANIES = [
    {
        "aedis_id": "AEDIS-WA-1001",
        "name": "Cascade Grid Solutions",
        "home_state": "WA",
        "licenses": [
            {"category": "electrical_highvoltage", "state": "WA", "expiry": "2027-12-31"},
        ],
    },
    {
        "aedis_id": "AEDIS-WA-1002",
        "name": "Rainier Heavy Civil",
        "home_state": "WA",
        "licenses": [
            {"category": "heavy_highway", "state": "WA", "expiry": "2028-06-30"},
            {"category": "heavy_highway", "state": "OR", "expiry": "2028-06-30"},
        ],
    },
    {
        "aedis_id": "AEDIS-WA-1003",
        "name": "Puget Healthcare Builders",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2027-03-31"},
        ],
    },
    {
        "aedis_id": "AEDIS-WA-1004",
        "name": "Olympia BioResearch Institute",
        "home_state": "WA",
        "licenses": [
            {"category": "research_entity", "state": "WA", "expiry": "2029-01-15"},
        ],
    },
    {
        # Legit electrical company, but ONLY licensed in Oregon -> wrong state
        "aedis_id": "AEDIS-OR-2001",
        "name": "Willamette Power Co.",
        "home_state": "OR",
        "licenses": [
            {"category": "electrical_highvoltage", "state": "OR", "expiry": "2027-09-30"},
        ],
    },
    {
        # Real WA building company, but their healthcare cert EXPIRED
        "aedis_id": "AEDIS-WA-1005",
        "name": "Evergreen General Contractors",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2024-05-31"},
        ],
    },
    {
        # Heavy-highway company that sometimes bids on clinics -> wrong job type
        "aedis_id": "AEDIS-WA-1006",
        "name": "Sound Paving & Grading",
        "home_state": "WA",
        "licenses": [
            {"category": "heavy_highway", "state": "WA", "expiry": "2028-11-30"},
        ],
    },
    {
        "aedis_id": "AEDIS-WA-1007",
        "name": "Northwest Medical Labs",
        "home_state": "WA",
        "licenses": [
            {"category": "research_entity", "state": "WA", "expiry": "2027-07-31"},
        ],
    },
    {
        # Multi-credential, fully legit WA shop (clean for power grid + roads)
        "aedis_id": "AEDIS-WA-1008",
        "name": "Columbia Infrastructure Group",
        "home_state": "WA",
        "licenses": [
            {"category": "electrical_highvoltage", "state": "WA", "expiry": "2029-02-28"},
            {"category": "heavy_highway", "state": "WA", "expiry": "2029-02-28"},
        ],
    },
    {
        # Construction outfit that occasionally bids on medical RESEARCH
        # -> wrong job type entirely (a builder can't run a research program)
        "aedis_id": "AEDIS-WA-1009",
        "name": "Tacoma Build Partners",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2028-04-30"},
        ],
    },
]


def get_company(aedis_id):
    for c in COMPANIES:
        if c["aedis_id"] == aedis_id:
            return c
    return None


def check_eligibility(company, project_type, region_state, today=None):
    """Return a dict describing whether `company` may legally take a
    `project_type` job in `region_state`.

    Returns:
      {
        "eligible": bool,
        "flags": [ {code, detail}, ... ],   # empty if eligible
        "required_license": "<category>",
      }
    """
    if today is None:
        today = date.today()

    job = JOB_TYPES.get(project_type)
    if not job:
        return {"eligible": False,
                "flags": [{"code": "unknown_job_type",
                           "detail": f"'{project_type}' is not a known job type."}],
                "required_license": None}

    required = job["required_license"]
    flags = []

    # Find any license the company holds in the required category
    matching = [lic for lic in company["licenses"] if lic["category"] == required]

    if not matching:
        flags.append({
            "code": "wrong_job_type",
            "detail": f"{company['name']} holds no {_human(required)} credential. "
                      f"This job ({job['label']}) requires one."
        })
        return {"eligible": False, "flags": flags, "required_license": required}

    # Of those, any valid in this state?
    in_state = [lic for lic in matching if lic["state"] == region_state]
    if not in_state:
        held_states = ", ".join(sorted({lic["state"] for lic in matching}))
        flags.append({
            "code": "wrong_state",
            "detail": f"{company['name']} is licensed for {_human(required)} in "
                      f"{held_states}, not {region_state}."
        })
        return {"eligible": False, "flags": flags, "required_license": required}

    # Of those, any not expired?
    valid = [lic for lic in in_state if _parse(lic["expiry"]) >= today]
    if not valid:
        worst = max(_parse(lic["expiry"]) for lic in in_state)
        flags.append({
            "code": "expired_license",
            "detail": f"{company['name']}'s {_human(required)} license in "
                      f"{region_state} expired {worst.isoformat()}."
        })
        return {"eligible": False, "flags": flags, "required_license": required}

    return {"eligible": True, "flags": [], "required_license": required}


def _parse(d):
    return date.fromisoformat(d)


_HUMAN = {
    "electrical_highvoltage": "high-voltage electrical",
    "heavy_highway": "heavy/highway construction",
    "healthcare_facility": "healthcare-facility construction",
    "research_entity": "registered research entity",
}


def _human(category):
    return _HUMAN.get(category, category)
