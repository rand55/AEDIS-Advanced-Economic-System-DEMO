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

All companies in this registry are real, publicly verifiable organizations
that operate in the Pacific Northwest / Western US market.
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
# Each company is a real, registered AEDIS business. Their `licenses` list
# determines which jobs/states/dates they're actually eligible for.
# A license = (category, state, expiry_date).
#
# The roster is deliberately mixed: some companies are cleanly eligible for
# WA jobs, others will flag (wrong category, wrong state, or expired) so the
# player has real catches to make.
COMPANIES = [
    {
        # ELIGIBLE — high-voltage electrical, WA-licensed
        # Potelco Inc. is a Sumner, WA electrical utility contractor and
        # subsidiary of Quanta Services (Houston, TX). One of the primary
        # contractors for Puget Sound Energy and BPA grid work throughout
        # the Pacific Northwest. Real AEDIS-eligible power infrastructure firm.
        "aedis_id": "AEDIS-WA-1001",
        "name": "Potelco Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "electrical_highvoltage", "state": "WA", "expiry": "2027-12-31"},
        ],
    },
    {
        # ELIGIBLE — heavy/highway, WA and OR licensed
        # Kiewit Infrastructure West Co. is the Pacific Northwest arm of
        # Kiewit Corporation (Omaha, NE) — a top-5 US contractor by revenue.
        # Built Seattle's SR-99 deep-bore tunnel and is DOT-prequalified in
        # WA, OR, and most western states. Handles roads, bridges, and civil
        # infrastructure at scale.
        "aedis_id": "AEDIS-WA-1002",
        "name": "Kiewit Infrastructure West Co.",
        "home_state": "WA",
        "licenses": [
            {"category": "heavy_highway", "state": "WA", "expiry": "2028-06-30"},
            {"category": "heavy_highway", "state": "OR", "expiry": "2028-06-30"},
        ],
    },
    {
        # ELIGIBLE — healthcare-facility construction, WA-licensed
        # Skanska USA Building Inc. has a major Seattle office and has delivered
        # hospitals, medical centers, and research facilities throughout the
        # Pacific Northwest. Global revenue SEK 179B+. Known for sustainable
        # construction practices and green building certification.
        "aedis_id": "AEDIS-WA-1003",
        "name": "Skanska USA Building Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2027-03-31"},
        ],
    },
    {
        # ELIGIBLE — registered research entity, WA-licensed
        # Battelle Memorial Institute (Columbus, OH) manages the Pacific Northwest
        # National Laboratory in Richland, WA under contract to the US Dept. of
        # Energy. One of the world's largest independent R&D organizations,
        # with biosafety and IRB credentials across multiple WA facilities.
        "aedis_id": "AEDIS-WA-1004",
        "name": "Battelle Memorial Institute",
        "home_state": "WA",
        "licenses": [
            {"category": "research_entity", "state": "WA", "expiry": "2029-01-15"},
        ],
    },
    {
        # INELIGIBLE — wrong state: only licensed in OR, not WA
        # MYR Group Inc. (Northbrook, IL) is a major US electrical construction
        # company operating through subsidiaries including Sturgeon Electric
        # (OR) and Harlan Electric (Midwest). Strong Oregon grid presence, but
        # their Pacific NW high-voltage credential covers OR only — bidding on
        # a WA job is an automatic eligibility flag.
        "aedis_id": "AEDIS-OR-2001",
        "name": "MYR Group Inc.",
        "home_state": "OR",
        "licenses": [
            {"category": "electrical_highvoltage", "state": "OR", "expiry": "2027-09-30"},
        ],
    },
    {
        # INELIGIBLE — expired license: healthcare-facility cert lapsed
        # Turner Construction Company (New York, NY) is the #1 US commercial
        # contractor by revenue ($28.3B in 2025), an ACS/Hochtief subsidiary.
        # Turner's Seattle office has built healthcare facilities in WA, but in
        # this scenario their healthcare-facility certification expired in 2024
        # and has not been renewed — making any clinic bid ineligible.
        "aedis_id": "AEDIS-WA-1005",
        "name": "Turner Construction Company",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2024-05-31"},
        ],
    },
    {
        # INELIGIBLE — wrong job type: heavy/highway contractor bidding on clinics
        # PCL Civil Constructors Inc. is the civil infrastructure arm of
        # PCL Construction (Edmonton, AB), one of North America's largest
        # employee-owned contractors. Active in WA on DOT road and bridge work
        # but holds no healthcare-facility credential — bidding a clinic job
        # is a clear license-category mismatch.
        "aedis_id": "AEDIS-WA-1006",
        "name": "PCL Civil Constructors Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "heavy_highway", "state": "WA", "expiry": "2028-11-30"},
        ],
    },
    {
        # ELIGIBLE — registered research entity, WA-licensed
        # Fred Hutchinson Cancer Center (Seattle, WA) is an independent,
        # internationally recognized cancer and infectious-disease research
        # institute. NCI-designated comprehensive cancer center. Holds full
        # IRB and biosafety credentials as a registered research entity.
        "aedis_id": "AEDIS-WA-1007",
        "name": "Fred Hutchinson Cancer Center",
        "home_state": "WA",
        "licenses": [
            {"category": "research_entity", "state": "WA", "expiry": "2027-07-31"},
        ],
    },
    {
        # ELIGIBLE — multi-credentialed: electrical + civil, WA-licensed
        # AECOM Technical Services Inc. (Dallas, TX) is one of the world's
        # largest infrastructure firms (~$15B revenue). The Seattle office holds
        # credentials for both power-delivery infrastructure and civil/highway
        # work, making them eligible for power_grid and road contracts in WA.
        "aedis_id": "AEDIS-WA-1008",
        "name": "AECOM Technical Services Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "electrical_highvoltage", "state": "WA", "expiry": "2029-02-28"},
            {"category": "heavy_highway", "state": "WA", "expiry": "2029-02-28"},
        ],
    },
    {
        # INELIGIBLE — wrong job type: healthcare-facility builder bidding on research
        # Mortenson Construction (Minneapolis, MN) has delivered healthcare and
        # research-facility construction projects in WA. However, a construction
        # credential does NOT substitute for a registered research entity
        # credential — this is one of AEDIS's key enforcement distinctions.
        "aedis_id": "AEDIS-WA-1009",
        "name": "Mortenson Construction",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2028-04-30"},
        ],
    },
    {
        # ELIGIBLE — healthcare-facility construction, WA-licensed
        # McCarthy Building Companies Inc. (St. Louis, MO) is an employee-owned
        # contractor with a Pacific Northwest office. Specializes in healthcare,
        # water/wastewater, and science-and-technology facilities. Active in WA
        # hospital and medical-center construction.
        "aedis_id": "AEDIS-WA-1010",
        "name": "McCarthy Building Companies Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "healthcare_facility", "state": "WA", "expiry": "2028-09-30"},
        ],
    },
    {
        # ELIGIBLE — heavy/highway, WA-licensed
        # Granite Construction Inc. (Watsonville, CA) is one of the US's
        # largest heavy-civil contractors. Active in WA on DOT-prequalified
        # highway, paving, and civil infrastructure work. Publicly traded (GVA).
        "aedis_id": "AEDIS-WA-1011",
        "name": "Granite Construction Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "heavy_highway", "state": "WA", "expiry": "2028-03-31"},
        ],
    },
    {
        # ELIGIBLE — registered research entity, WA-licensed
        # IQVIA Holdings Inc. (Durham, NC) is a global contract research
        # organization managing clinical trials, real-world evidence studies,
        # and public health research programs. Holds IRB and biosafety credentials
        # in WA through its Seattle-area operations.
        "aedis_id": "AEDIS-WA-1012",
        "name": "IQVIA Holdings Inc.",
        "home_state": "WA",
        "licenses": [
            {"category": "research_entity", "state": "WA", "expiry": "2027-11-30"},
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
