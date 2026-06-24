# aedis_world_gen.py
"""
Procedural fill for the Public Transparency Portal.

The hand-authored jobs in aedis_public_world.JOBS (with the real, carefully
designed scams) stay the centerpiece for WA / OR / ID. This module fills in
ALL 50 states with organic-looking filler jobs so that, in a demo, clicking
any state tab shows a populated ledger - completed, underway, a few flagged.

Determinism: we seed the RNG per-state so the same state always generates the
same jobs across runs/processes. That keeps the portal stable (a job's detail
page matches what was listed) without persisting anything.

The global/world tab uses COUNTRIES - a flat roster of nations with summary
numbers, no per-state drill-down (per the design: the world view just shows
every country, blockchain-style).
"""
import random

# All 50 states + DC, with a representative city per state for filler jobs.
STATES = {
    "AL": ("Alabama", "Birmingham"), "AK": ("Alaska", "Anchorage"),
    "AZ": ("Arizona", "Phoenix"), "AR": ("Arkansas", "Little Rock"),
    "CA": ("California", "Sacramento"), "CO": ("Colorado", "Denver"),
    "CT": ("Connecticut", "Hartford"), "DE": ("Delaware", "Wilmington"),
    "FL": ("Florida", "Orlando"), "GA": ("Georgia", "Atlanta"),
    "HI": ("Hawaii", "Honolulu"), "ID": ("Idaho", "Boise"),
    "IL": ("Illinois", "Chicago"), "IN": ("Indiana", "Indianapolis"),
    "IA": ("Iowa", "Des Moines"), "KS": ("Kansas", "Wichita"),
    "KY": ("Kentucky", "Louisville"), "LA": ("Louisiana", "New Orleans"),
    "ME": ("Maine", "Portland"), "MD": ("Maryland", "Baltimore"),
    "MA": ("Massachusetts", "Boston"), "MI": ("Michigan", "Detroit"),
    "MN": ("Minnesota", "Minneapolis"), "MS": ("Mississippi", "Jackson"),
    "MO": ("Missouri", "St. Louis"), "MT": ("Montana", "Billings"),
    "NE": ("Nebraska", "Omaha"), "NV": ("Nevada", "Las Vegas"),
    "NH": ("New Hampshire", "Manchester"), "NJ": ("New Jersey", "Newark"),
    "NM": ("New Mexico", "Albuquerque"), "NY": ("New York", "Albany"),
    "NC": ("North Carolina", "Charlotte"), "ND": ("North Dakota", "Fargo"),
    "OH": ("Ohio", "Columbus"), "OK": ("Oklahoma", "Oklahoma City"),
    "OR": ("Oregon", "Portland"), "PA": ("Pennsylvania", "Philadelphia"),
    "RI": ("Rhode Island", "Providence"), "SC": ("South Carolina", "Columbia"),
    "SD": ("South Dakota", "Sioux Falls"), "TN": ("Tennessee", "Nashville"),
    "TX": ("Texas", "Austin"), "UT": ("Utah", "Salt Lake City"),
    "VT": ("Vermont", "Burlington"), "VA": ("Virginia", "Richmond"),
    "WA": ("Washington", "Seattle"), "WV": ("West Virginia", "Charleston"),
    "WI": ("Wisconsin", "Milwaukee"), "WY": ("Wyoming", "Cheyenne"),
    "DC": ("District of Columbia", "Washington"),
}

CATEGORIES = [
    "Clinic Construction", "Road Construction", "Power Grid",
    "Medical Research", "Housing", "Water Treatment", "School Construction",
    "Bridge Repair", "Public Transit", "Broadband Expansion",
]

# Company name building blocks for organic-sounding filler firms.
_PREFIX = ["Summit", "Pioneer", "Meridian", "Keystone", "Liberty", "Heartland",
           "Vanguard", "Cornerstone", "Horizon", "Granite", "Cedar", "Ironwood",
           "Beacon", "Sterling", "Crossroads", "Anchor", "Frontier", "Union",
           "Capitol", "Riverside", "Summit Ridge", "Trinity", "Apex", "Evergreen"]
_KIND = ["Construction", "Civil Works", "Infrastructure", "Builders",
         "Engineering", "Contractors", "Development Group", "Public Works",
         "Health Systems", "Research Group", "Power & Light", "Transit Partners"]
_SUFFIX = ["LLC", "Inc.", "Co.", "Group", "Partners", "Corp."]

_PROJECT_NOUN = {
    "Clinic Construction": ["Community Clinic", "Health Center", "Urgent Care", "Family Medicine Center"],
    "Road Construction": ["Corridor Repaving", "Highway Widening", "Arterial Resurfacing", "Interchange Project"],
    "Power Grid": ["Substation Upgrade", "Grid Modernization", "Microgrid Install", "Transmission Line"],
    "Medical Research": ["Outcomes Study", "Public Health Initiative", "Care Program", "Data Initiative"],
    "Housing": ["Affordable Housing", "Transitional Housing", "Senior Residences", "Mixed-Income Units"],
    "Water Treatment": ["Water Treatment Plant", "Filtration Upgrade", "Reservoir Project", "Pipeline Renewal"],
    "School Construction": ["Elementary School", "STEM Building", "Campus Expansion", "Athletic Facility"],
    "Bridge Repair": ["Bridge Joint Repair", "Span Rehabilitation", "Overpass Retrofit", "Deck Replacement"],
    "Public Transit": ["Bus Rapid Transit", "Light Rail Extension", "Transit Hub", "Park-and-Ride"],
    "Broadband Expansion": ["Rural Broadband", "Fiber Buildout", "Connectivity Initiative", "Network Expansion"],
}

_AREA = ["North", "South", "East", "West", "Central", "Downtown", "Riverside",
         "Lakeview", "Hillcrest", "Old Town", "Midtown", "Eastside", "Westgate"]


def _company_name(rng):
    base = rng.choice(_PREFIX) + " " + rng.choice(_KIND)
    if rng.random() < 0.5:
        base += " " + rng.choice(_SUFFIX)
    return base


# Post-award flag reasons. NOTE: licensing/eligibility problems are caught at
# BIDDING (before award) - so a job that's already underway is NOT flagged for
# those. The few that get flagged after award are caught mid-build, and most
# are minor or get resolved. Each reason carries a severity used to shape the
# claimed/verified gap and the explanation shown to the public.
_FLAG_REASONS = [
    # minor / often-resolved (the common case)
    {"code": "minor_spec_variance", "severity": "minor",
     "text": "Minor materials variance from spec; contractor submitted a substitution request, under review."},
    {"code": "schedule_slip", "severity": "minor",
     "text": "Behind schedule on one milestone; verification of progress pending."},
    {"code": "documentation_gap", "severity": "minor",
     "text": "Milestone claimed before inspection paperwork was filed; awaiting inspector sign-off."},
    {"code": "reporting_lag", "severity": "minor",
     "text": "Self-reported progress ahead of independently verified figure; reconciliation scheduled."},
    # serious (rare)
    {"code": "material_downgrade", "severity": "serious",
     "text": "Delivered material grade lower than contracted; inspection opened."},
    {"code": "progress_overclaim", "severity": "serious",
     "text": "Claimed progress materially exceeds verified site inspection; payment hold placed."},
]


def _gen_job(rng, state_code, city, idx):
    cat = rng.choice(CATEGORIES)
    noun = rng.choice(_PROJECT_NOUN[cat])
    area = rng.choice(_AREA)
    title = f"{area} {noun}"
    company = _company_name(rng)

    # Status mix: post-award flags are RARE (~3%) because licensing/eligibility
    # problems are caught at bidding, before award. The few flagged here are
    # mid-build issues, and most of those are minor.
    roll = rng.random()
    if roll < 0.03:
        status = "flagged"
    elif roll < 0.50:
        status = "active"
    else:
        status = "completed"

    flag = None
    if status == "completed":
        claimed, verified = 100, 100
    elif status == "flagged":
        flag = rng.choice(_FLAG_REASONS)
        if flag["severity"] == "minor":
            claimed = rng.randint(40, 75)
            verified = claimed - rng.randint(4, 12)   # small, explainable gap
        else:  # serious
            claimed = rng.randint(60, 90)
            verified = claimed - rng.randint(20, 38)  # wide gap
    else:  # active
        claimed = rng.randint(15, 85)
        verified = max(0, claimed - rng.randint(0, 4))  # honest: close

    budget = rng.choice([720000, 1250000, 1850000, 2600000, 3300000,
                         4200000, 5100000, 6800000, 980000, 1600000]) \
        + rng.randint(0, 9) * 10000

    if status == "completed":
        summary = f"{cat} project in {city}, {state_code}. Completed and verified."
        materials_note = ""
        spec_delivered = "Per contract"
        pay_note = "Verified"
    elif status == "flagged":
        summary = f"{cat} project in {city}, {state_code}. {flag['text']}"
        materials_note = flag["text"]
        spec_delivered = ("Substitution proposed" if flag["severity"] == "minor"
                          else "Discrepancy noted")
        pay_note = ("Hold placed pending inspection" if flag["severity"] == "serious"
                    else "Awaiting inspector sign-off")
    else:
        summary = f"{cat} project in {city}, {state_code}. In progress; tracking to plan."
        materials_note = ""
        spec_delivered = "Per contract"
        pay_note = "Verified"

    return {
        "id": f"{state_code}-GEN-{idx:04d}",
        "city": city, "state": state_code,
        "category": cat, "title": title,
        "company": company,
        "aedis_id": f"AEDIS-{state_code}-{rng.randint(2000, 9999)}",
        "budget": budget, "status": status,
        "is_scam": (status == "flagged" and flag and flag["severity"] == "serious"),
        "flag_reason": (flag["text"] if flag else None),
        "flag_severity": (flag["severity"] if flag else None),
        "claimed_pct": claimed, "verified_pct": verified,
        "summary": summary,
        "payments": [{"label": "Milestone payment", "amount": int(budget * 0.4),
                      "note": pay_note}],
        "materials": [{"item": "Primary materials", "spec_claimed": "Per contract",
                       "spec_delivered": spec_delivered, "note": materials_note}],
        "timeline": [{"label": "Awarded", "note": "Won open competitive bid; licensing verified at award"},
                     {"label": status.capitalize(), "note": (flag["text"] if flag else "")}],
    }


def generate_state_jobs(state_code):
    """Deterministically generate 15-40 filler jobs for a US state."""
    rng = random.Random("aedis-" + state_code)  # stable seed per state
    name, city = STATES[state_code]
    count = rng.randint(15, 40)
    return [_gen_job(rng, state_code, city, i + 1) for i in range(count)]


# ---- China provinces (second drill-down country) ---------------------------
# (code, province name, representative city). Codes prefixed CN- so generated
# job ids stay globally unique and recoverable.
CN_PROVINCES = {
    "CN-GD": ("Guangdong", "Guangzhou"), "CN-SC": ("Sichuan", "Chengdu"),
    "CN-HE": ("Henan", "Zhengzhou"), "CN-SD": ("Shandong", "Jinan"),
    "CN-JS": ("Jiangsu", "Nanjing"), "CN-HB": ("Hebei", "Shijiazhuang"),
    "CN-HN": ("Hunan", "Changsha"), "CN-AH": ("Anhui", "Hefei"),
    "CN-HU": ("Hubei", "Wuhan"), "CN-ZJ": ("Zhejiang", "Hangzhou"),
    "CN-YN": ("Yunnan", "Kunming"), "CN-JX": ("Jiangxi", "Nanchang"),
    "CN-LN": ("Liaoning", "Shenyang"), "CN-GX": ("Guangxi", "Nanning"),
    "CN-SX": ("Shaanxi", "Xi'an"), "CN-GZ": ("Guizhou", "Guiyang"),
    "CN-SH": ("Shanghai", "Shanghai"), "CN-BJ": ("Beijing", "Beijing"),
    "CN-GS": ("Gansu", "Lanzhou"), "CN-XJ": ("Xinjiang", "Urumqi"),
}


def generate_region_jobs(region_code, region_map):
    """Generalized: deterministically generate filler jobs for any region in a
    given region_map ({code: (name, city)}). Used for both US states and China
    provinces so both drill-downs share one engine."""
    rng = random.Random("aedis-" + region_code)
    name, city = region_map[region_code]
    count = rng.randint(15, 40)
    return [_gen_job(rng, region_code, city, i + 1) for i in range(count)]


# ---- Open-for-bid opportunities (the contractor "Find Work" view) ----------
# Maps each job category to the license a contractor needs (mirrors
# aedis_registry.JOB_TYPES so the two stay consistent).
_CATEGORY_LICENSE = {
    "Clinic Construction": "Healthcare-facility construction license",
    "Road Construction": "Heavy/highway contractor license (DOT-prequalified)",
    "Power Grid": "High-voltage electrical contractor license",
    "Medical Research": "Registered research entity (IRB + biosafety)",
    "Housing": "General building contractor license",
    "Water Treatment": "Civil / water systems contractor license",
    "School Construction": "General building contractor license",
    "Bridge Repair": "Heavy/highway (structural) contractor license",
    "Public Transit": "Civil / transit infrastructure license",
    "Broadband Expansion": "Telecommunications / utility contractor license",
}

# A few representative counties per state for the opportunity location.
_COUNTIES = ["Central County", "Riverside County", "Lakeshore County",
             "Highland County", "Valley County", "Harbor County",
             "Summit County", "Prairie County"]


def generate_open_opportunities(state_code):
    """Deterministic list of OPEN-FOR-BID public jobs in a state, with the
    license each requires and the public-bid framing. Separate seed from the
    ledger generator so these are distinct 'open' postings."""
    rng = random.Random("openbid-" + state_code)
    name, city = STATES[state_code]
    count = rng.randint(6, 14)
    out = []
    for i in range(count):
        cat = rng.choice(CATEGORIES)
        noun = rng.choice(_PROJECT_NOUN[cat])
        area = rng.choice(_AREA)
        county = rng.choice(_COUNTIES)
        budget = rng.choice([720000, 1250000, 1850000, 2600000, 3300000,
                             4200000, 5100000, 980000, 1600000]) + rng.randint(0, 9) * 10000
        bids_so_far = rng.randint(0, 7)
        closes_days = rng.randint(3, 28)
        out.append({
            "id": f"{state_code}-OPP-{i+1:03d}",
            "title": f"{area} {noun}",
            "category": cat,
            "county": county,
            "city": city,
            "state": state_code,
            "budget": budget,
            "license_required": _CATEGORY_LICENSE.get(cat, "General contractor license"),
            "bids_so_far": bids_so_far,
            "closes_in_days": closes_days,
        })
    return out


# ---- Additional drill-down countries (to reach 15 clickable) ---------------
# Each is {region_code: (region_name, representative_city)}. Region codes are
# prefixed with the country code so generated job ids stay globally unique.
IN_STATES = {
    "IN-MH": ("Maharashtra", "Mumbai"), "IN-UP": ("Uttar Pradesh", "Lucknow"),
    "IN-TN": ("Tamil Nadu", "Chennai"), "IN-KA": ("Karnataka", "Bengaluru"),
    "IN-GJ": ("Gujarat", "Ahmedabad"), "IN-WB": ("West Bengal", "Kolkata"),
    "IN-RJ": ("Rajasthan", "Jaipur"), "IN-MP": ("Madhya Pradesh", "Bhopal"),
    "IN-BR": ("Bihar", "Patna"), "IN-TG": ("Telangana", "Hyderabad"),
    "IN-KL": ("Kerala", "Kochi"), "IN-PB": ("Punjab", "Ludhiana"),
}
BR_STATES = {
    "BR-SP": ("São Paulo", "São Paulo"), "BR-RJ": ("Rio de Janeiro", "Rio de Janeiro"),
    "BR-MG": ("Minas Gerais", "Belo Horizonte"), "BR-BA": ("Bahia", "Salvador"),
    "BR-PR": ("Paraná", "Curitiba"), "BR-RS": ("Rio Grande do Sul", "Porto Alegre"),
    "BR-PE": ("Pernambuco", "Recife"), "BR-CE": ("Ceará", "Fortaleza"),
    "BR-AM": ("Amazonas", "Manaus"), "BR-GO": ("Goiás", "Goiânia"),
}
NG_STATES = {
    "NG-LA": ("Lagos", "Lagos"), "NG-KN": ("Kano", "Kano"),
    "NG-RV": ("Rivers", "Port Harcourt"), "NG-OY": ("Oyo", "Ibadan"),
    "NG-KD": ("Kaduna", "Kaduna"), "NG-FC": ("FCT Abuja", "Abuja"),
    "NG-EN": ("Enugu", "Enugu"), "NG-BO": ("Borno", "Maiduguri"),
}
ID_PROVINCES = {
    "ID-JK": ("Jakarta", "Jakarta"), "ID-JB": ("West Java", "Bandung"),
    "ID-JT": ("Central Java", "Semarang"), "ID-JI": ("East Java", "Surabaya"),
    "ID-SN": ("North Sumatra", "Medan"), "ID-BT": ("Banten", "Serang"),
    "ID-SS": ("South Sulawesi", "Makassar"), "ID-BA": ("Bali", "Denpasar"),
}
KE_COUNTIES = {
    "KE-NB": ("Nairobi", "Nairobi"), "KE-MB": ("Mombasa", "Mombasa"),
    "KE-KS": ("Kisumu", "Kisumu"), "KE-NK": ("Nakuru", "Nakuru"),
    "KE-UG": ("Uasin Gishu", "Eldoret"), "KE-KJ": ("Kiambu", "Thika"),
    "KE-MC": ("Machakos", "Machakos"), "KE-KL": ("Kilifi", "Kilifi"),
}
DE_STATES = {
    "DE-BY": ("Bavaria", "Munich"), "DE-NW": ("North Rhine-Westphalia", "Cologne"),
    "DE-BW": ("Baden-Württemberg", "Stuttgart"), "DE-NI": ("Lower Saxony", "Hanover"),
    "DE-HE": ("Hesse", "Frankfurt"), "DE-BE": ("Berlin", "Berlin"),
    "DE-SN": ("Saxony", "Dresden"), "DE-RP": ("Rhineland-Palatinate", "Mainz"),
}
GB_REGIONS = {
    "GB-LND": ("Greater London", "London"), "GB-SE": ("South East", "Brighton"),
    "GB-NW": ("North West", "Manchester"), "GB-WM": ("West Midlands", "Birmingham"),
    "GB-YH": ("Yorkshire", "Leeds"), "GB-SCT": ("Scotland", "Glasgow"),
    "GB-WLS": ("Wales", "Cardiff"), "GB-NIR": ("Northern Ireland", "Belfast"),
}
BR_LABEL = "State"
JP_PREFECTURES = {
    "JP-13": ("Tokyo", "Tokyo"), "JP-27": ("Osaka", "Osaka"),
    "JP-23": ("Aichi", "Nagoya"), "JP-14": ("Kanagawa", "Yokohama"),
    "JP-01": ("Hokkaido", "Sapporo"), "JP-40": ("Fukuoka", "Fukuoka"),
    "JP-28": ("Hyogo", "Kobe"), "JP-26": ("Kyoto", "Kyoto"),
}
MX_STATES = {
    "MX-CMX": ("Mexico City", "Mexico City"), "MX-JAL": ("Jalisco", "Guadalajara"),
    "MX-NLE": ("Nuevo León", "Monterrey"), "MX-PUE": ("Puebla", "Puebla"),
    "MX-GUA": ("Guanajuato", "León"), "MX-VER": ("Veracruz", "Veracruz"),
    "MX-CHH": ("Chihuahua", "Chihuahua"), "MX-BCN": ("Baja California", "Tijuana"),
}
ZA_PROVINCES = {
    "ZA-GT": ("Gauteng", "Johannesburg"), "ZA-WC": ("Western Cape", "Cape Town"),
    "ZA-KZN": ("KwaZulu-Natal", "Durban"), "ZA-EC": ("Eastern Cape", "Gqeberha"),
    "ZA-LP": ("Limpopo", "Polokwane"), "ZA-MP": ("Mpumalanga", "Nelspruit"),
    "ZA-FS": ("Free State", "Bloemfontein"), "ZA-NW": ("North West", "Mahikeng"),
}
EG_GOVERNORATES = {
    "EG-C": ("Cairo", "Cairo"), "EG-ALX": ("Alexandria", "Alexandria"),
    "EG-GZ": ("Giza", "Giza"), "EG-DK": ("Dakahlia", "Mansoura"),
    "EG-SHR": ("Sharqia", "Zagazig"), "EG-QH": ("Qalyubia", "Banha"),
    "EG-BNS": ("Beni Suef", "Beni Suef"), "EG-ASN": ("Aswan", "Aswan"),
}
PK_PROVINCES = {
    "PK-PB": ("Punjab", "Lahore"), "PK-SD": ("Sindh", "Karachi"),
    "PK-KP": ("Khyber Pakhtunkhwa", "Peshawar"), "PK-BA": ("Balochistan", "Quetta"),
    "PK-IS": ("Islamabad", "Islamabad"), "PK-GB": ("Gilgit-Baltistan", "Gilgit"),
}
PH_REGIONS = {
    "PH-NCR": ("Metro Manila", "Manila"), "PH-CEB": ("Cebu", "Cebu City"),
    "PH-DAV": ("Davao", "Davao City"), "PH-CL": ("Central Luzon", "Angeles"),
    "PH-CAL": ("Calabarzon", "Calamba"), "PH-WV": ("Western Visayas", "Iloilo"),
    "PH-NM": ("Northern Mindanao", "Cagayan de Oro"), "PH-IL": ("Ilocos", "Vigan"),
}


# Country registry for clickable drill-down countries in the global view.
# 15 countries are clickable; the rest of the global roster is "data pending".
COUNTRY_REGIONS = {
    "US": {"name": "United States", "region_label": "State", "regions": STATES},
    "CN": {"name": "China", "region_label": "Province", "regions": CN_PROVINCES},
    "IN": {"name": "India", "region_label": "State", "regions": IN_STATES},
    "ID": {"name": "Indonesia", "region_label": "Province", "regions": ID_PROVINCES},
    "PK": {"name": "Pakistan", "region_label": "Province", "regions": PK_PROVINCES},
    "BR": {"name": "Brazil", "region_label": "State", "regions": BR_STATES},
    "NG": {"name": "Nigeria", "region_label": "State", "regions": NG_STATES},
    "PH": {"name": "Philippines", "region_label": "Region", "regions": PH_REGIONS},
    "EG": {"name": "Egypt", "region_label": "Governorate", "regions": EG_GOVERNORATES},
    "MX": {"name": "Mexico", "region_label": "State", "regions": MX_STATES},
    "JP": {"name": "Japan", "region_label": "Prefecture", "regions": JP_PREFECTURES},
    "DE": {"name": "Germany", "region_label": "State", "regions": DE_STATES},
    "GB": {"name": "United Kingdom", "region_label": "Region", "regions": GB_REGIONS},
    "ZA": {"name": "South Africa", "region_label": "Province", "regions": ZA_PROVINCES},
    "KE": {"name": "Kenya", "region_label": "County", "regions": KE_COUNTIES},
}


# Map every drill-down region code prefix to its region map, so generated job
# ids (e.g. "IN-MH-GEN-0003") can be recovered to their region.
def region_map_for_code(region_code):
    """Given a region code like 'IN-MH' or 'WA', return (country_code, region_map)
    or (None, None) if not a known drill-down region."""
    if region_code in STATES:
        return ("US", STATES)
    for ccode, cfg in COUNTRY_REGIONS.items():
        if ccode == "US":
            continue
        if region_code in cfg["regions"]:
            return (ccode, cfg["regions"])
    return (None, None)


# ---- Global / world roster --------------------------------------------------
# 50+ nations for the world tab. Numbers are ILLUSTRATIVE, not real statistics.
# They are derived from (population, development_gap) so the relative ordering
# is defensible: project volume scales with how many people there are AND how
# large the unmet-infrastructure gap is. High-population + high-gap nations
# (India, China, Nigeria, Indonesia...) land near the top; wealthy low-gap
# nations (Sweden, Norway...) land lower. The US is substantial but NOT #1.
#
# _NATIONS: (code, name, population_millions, development_gap 0-1)
#   development_gap ~ share of basic infrastructure need still unmet
#   (low for high-income countries, high for low-income / developing).
_NATIONS = [
    ("IN", "India", 1430, 0.46), ("CN", "China", 1410, 0.30),
    ("US", "United States", 335, 0.18), ("ID", "Indonesia", 278, 0.42),
    ("PK", "Pakistan", 240, 0.55), ("NG", "Nigeria", 224, 0.62),
    ("BR", "Brazil", 216, 0.40), ("BD", "Bangladesh", 173, 0.54),
    ("RU", "Russia", 144, 0.28), ("MX", "Mexico", 128, 0.38),
    ("ET", "Ethiopia", 126, 0.66), ("JP", "Japan", 123, 0.12),
    ("PH", "Philippines", 117, 0.48), ("EG", "Egypt", 113, 0.50),
    ("CD", "DR Congo", 102, 0.72), ("VN", "Vietnam", 99, 0.44),
    ("IR", "Iran", 89, 0.45), ("TR", "Turkey", 85, 0.34),
    ("DE", "Germany", 84, 0.10), ("TH", "Thailand", 72, 0.38),
    ("GB", "United Kingdom", 68, 0.12), ("TZ", "Tanzania", 67, 0.64),
    ("FR", "France", 65, 0.11), ("ZA", "South Africa", 60, 0.47),
    ("IT", "Italy", 59, 0.14), ("KE", "Kenya", 55, 0.60),
    ("MM", "Myanmar", 54, 0.58), ("CO", "Colombia", 52, 0.41),
    ("KR", "South Korea", 52, 0.13), ("ES", "Spain", 48, 0.14),
    ("UG", "Uganda", 48, 0.65), ("AR", "Argentina", 46, 0.33),
    ("DZ", "Algeria", 45, 0.44), ("UA", "Ukraine", 38, 0.40),
    ("PL", "Poland", 38, 0.20), ("CA", "Canada", 40, 0.11),
    ("MA", "Morocco", 38, 0.46), ("SA", "Saudi Arabia", 37, 0.26),
    ("PE", "Peru", 34, 0.45), ("MY", "Malaysia", 34, 0.30),
    ("GH", "Ghana", 34, 0.58), ("MZ", "Mozambique", 33, 0.70),
    ("AU", "Australia", 26, 0.10), ("MG", "Madagascar", 30, 0.71),
    ("CL", "Chile", 20, 0.27), ("NL", "Netherlands", 18, 0.09),
    ("EC", "Ecuador", 18, 0.43), ("GT", "Guatemala", 18, 0.55),
    ("SN", "Senegal", 18, 0.59), ("SE", "Sweden", 11, 0.08),
    ("BO", "Bolivia", 12, 0.52), ("RW", "Rwanda", 14, 0.61),
    ("NO", "Norway", 5, 0.07), ("NZ", "New Zealand", 5, 0.10),
]


def _build_countries():
    out = []
    rng = random.Random("aedis-world")  # stable jitter
    for code, name, pop_m, gap in _NATIONS:
        # base project volume ~ population * gap, scaled to readable numbers,
        # with mild jitter so it doesn't look mechanically uniform.
        base = pop_m * gap
        projects = int(base * 2.2 * rng.uniform(0.9, 1.1)) + 30
        # flagged scales with gap (weaker institutions -> more caught issues)
        flagged = int(projects * (0.005 + gap * 0.03) * rng.uniform(0.8, 1.2))
        # funds scale with projects but higher-income (low-gap) spend more/project
        per_project = 6_000_000 + (1 - gap) * 28_000_000
        funds = int(projects * per_project * rng.uniform(0.9, 1.1))
        out.append({"code": code, "name": name, "projects": projects,
                    "flagged": flagged, "funds": funds})
    # sort by project volume desc for display
    out.sort(key=lambda c: -c["projects"])
    return out


COUNTRIES = _build_countries()
