"""
aedis_phase0.py — Phase Zero: Global Resource Mobilization

AEDIS begins before the first clinic is built or the first road is paved.
Phase Zero issues Sovereign Infrastructure Credit to resource extraction
and heavy manufacturing companies worldwide to ensure the physical supply
chain exists before the construction demand hits it. Without this step,
demand-side spending on infrastructure would drive commodity inflation
that undermines the whole system.

All company names, figures, and authorization amounts are ILLUSTRATIVE
demo data. Commodity categories and country assignments are real.
"""

# ── Material Constraint Oracle ──────────────────────────────────────────────
# The Oracle monitors real-time commodity health. SIC issuance velocity for
# projects requiring a commodity is throttled when that commodity is under
# supply pressure, preventing demand-pull inflation.
# Status: OK / MODERATE / ELEVATED / RESTRICTED
ORACLE = [
    {
        "commodity": "Copper",
        "symbol": "Cu",
        "use": "Electrical wiring, grid infrastructure, motors",
        "status": "MODERATE",
        "note": "Elevated prices — authorization velocity reduced 15% for grid projects",
        "color": "amber",
    },
    {
        "commodity": "Lithium",
        "symbol": "Li",
        "use": "Battery storage, grid stabilization, EVs",
        "status": "ELEVATED",
        "note": "High demand vs. supply — authorization velocity reduced 30% for storage projects",
        "color": "red",
    },
    {
        "commodity": "Steel",
        "symbol": "Fe",
        "use": "Structural construction, water systems, manufacturing",
        "status": "OK",
        "note": "Supply adequate — full authorization velocity",
        "color": "teal",
    },
    {
        "commodity": "Cement",
        "symbol": "CaSiO",
        "use": "Roads, buildings, foundations, water infrastructure",
        "status": "OK",
        "note": "Supply adequate — full authorization velocity",
        "color": "teal",
    },
    {
        "commodity": "Rare Earth Elements",
        "symbol": "REE",
        "use": "AI hardware, motors, sensors, clean energy systems",
        "status": "ELEVATED",
        "note": "Concentrated supply — diversification credits prioritized",
        "color": "red",
    },
    {
        "commodity": "Silicon",
        "symbol": "Si",
        "use": "Solar panels, semiconductors, data infrastructure",
        "status": "MODERATE",
        "note": "Capacity expanding — velocity at 80%",
        "color": "amber",
    },
    {
        "commodity": "Cobalt",
        "symbol": "Co",
        "use": "Battery chemistry, aerospace alloys",
        "status": "RESTRICTED",
        "note": "Critical shortage — SIC Sink engaged; alternative chemistry R&D prioritized",
        "color": "red",
    },
    {
        "commodity": "Aluminum",
        "symbol": "Al",
        "use": "Construction, grid hardware, transportation",
        "status": "OK",
        "note": "Supply adequate — full authorization velocity",
        "color": "teal",
    },
    {
        "commodity": "Phosphate",
        "symbol": "PO₄",
        "use": "Fertilizers, food security infrastructure",
        "status": "OK",
        "note": "Supply adequate — food security authorizations at full velocity",
        "color": "teal",
    },
]

# ── Resource Authorization Categories ───────────────────────────────────────
# Each category shows a sample of companies receiving Phase Zero SIC
# authorizations to expand physical production capacity.
# Companies are FICTIONAL and clearly illustrative.
CATEGORIES = [
    {
        "id": "critical-minerals",
        "name": "Critical Minerals Extraction",
        "icon": "⛏",
        "description": (
            "Lithium, cobalt, and rare earth elements are the physical "
            "foundation of AI infrastructure, clean energy, and advanced "
            "manufacturing. Phase Zero prioritizes expanding extraction "
            "capacity before construction demand overwhelms supply."
        ),
        "total_authorized_b": 420,
        "companies": [
            {
                "name": "Altiplano Lithium Corp.",
                "country": "Chile",
                "authorization_m": 2800,
                "purpose": "Expand lithium brine extraction capacity — Atacama operations",
                "status": "active",
                "local_labor_pct": 84,
            },
            {
                "name": "Kasai Minerals Ltd.",
                "country": "DR Congo",
                "authorization_m": 1400,
                "purpose": "Cobalt + copper mine expansion with worker safety upgrades",
                "status": "active",
                "local_labor_pct": 91,
            },
            {
                "name": "Western Rare Earth Industries",
                "country": "Australia",
                "authorization_m": 1900,
                "purpose": "REE processing facility — reduces concentration risk",
                "status": "authorizing",
                "local_labor_pct": 88,
            },
            {
                "name": "Intermountain REE Partners",
                "country": "United States",
                "authorization_m": 1600,
                "purpose": "Domestic rare earth extraction — Mountain Pass expansion",
                "status": "active",
                "local_labor_pct": 93,
            },
        ],
    },
    {
        "id": "industrial-metals",
        "name": "Industrial Metals and Steel",
        "icon": "🏭",
        "description": (
            "Copper, steel, and aluminum underpin every kilometer of power "
            "grid, every water pipe, and every structural building frame. "
            "Phase Zero scales global production capacity before construction "
            "bidding begins."
        ),
        "total_authorized_b": 610,
        "companies": [
            {
                "name": "Andean Copper Holdings",
                "country": "Peru",
                "authorization_m": 3200,
                "purpose": "Open-pit copper expansion — Northern Highlands circuit",
                "status": "active",
                "local_labor_pct": 87,
            },
            {
                "name": "Copperbelt Industrial Partners",
                "country": "Zambia",
                "authorization_m": 1800,
                "purpose": "Deep copper shaft rehabilitation and capacity restoration",
                "status": "active",
                "local_labor_pct": 92,
            },
            {
                "name": "Bharat Steel Infrastructure Ltd.",
                "country": "India",
                "authorization_m": 4100,
                "purpose": "Structural steel mill expansion — 12M tonne/year target",
                "status": "authorizing",
                "local_labor_pct": 96,
            },
            {
                "name": "Danube Aluminum Works",
                "country": "Austria",
                "authorization_m": 2200,
                "purpose": "Low-carbon aluminum smelting — 100% hydroelectric powered",
                "status": "active",
                "local_labor_pct": 89,
            },
        ],
    },
    {
        "id": "energy-infrastructure",
        "name": "Energy Infrastructure Materials",
        "icon": "⚡",
        "description": (
            "Solar panels, wind turbine components, transformer hardware, "
            "and grid control systems require specialized manufacturing at "
            "unprecedented scale. Phase Zero credits build that manufacturing "
            "capacity globally, including in the nations that will use it."
        ),
        "total_authorized_b": 380,
        "companies": [
            {
                "name": "Sahara Solar Manufacturing Co.",
                "country": "Egypt",
                "authorization_m": 2600,
                "purpose": "Photovoltaic panel manufacturing — 8GW annual capacity",
                "status": "active",
                "local_labor_pct": 91,
            },
            {
                "name": "Nordic Grid Systems",
                "country": "Sweden",
                "authorization_m": 1900,
                "purpose": "High-voltage transformer and substation hardware production",
                "status": "authorizing",
                "local_labor_pct": 85,
            },
            {
                "name": "Patagonia Wind Components",
                "country": "Argentina",
                "authorization_m": 1500,
                "purpose": "Wind turbine nacelle and blade manufacturing",
                "status": "active",
                "local_labor_pct": 88,
            },
            {
                "name": "Karnataka Silicon Ltd.",
                "country": "India",
                "authorization_m": 2200,
                "purpose": "Polysilicon purification for solar and semiconductor supply",
                "status": "active",
                "local_labor_pct": 94,
            },
        ],
    },
    {
        "id": "construction-materials",
        "name": "Construction Materials",
        "icon": "🧱",
        "description": (
            "Cement, aggregate, structural timber, and prefabricated components "
            "are consumed at massive scale during infrastructure construction. "
            "Phase Zero builds local production capacity in every region so "
            "materials are available where and when they are needed."
        ),
        "total_authorized_b": 290,
        "companies": [
            {
                "name": "Nile Basin Cement Group",
                "country": "Ethiopia",
                "authorization_m": 1100,
                "purpose": "Regional cement plant — serves East Africa infrastructure buildout",
                "status": "active",
                "local_labor_pct": 95,
            },
            {
                "name": "Mekong Prefab Systems",
                "country": "Vietnam",
                "authorization_m": 950,
                "purpose": "Modular housing and clinic component manufacturing",
                "status": "authorizing",
                "local_labor_pct": 93,
            },
            {
                "name": "Pacific Aggregate Partners",
                "country": "Australia",
                "authorization_m": 1400,
                "purpose": "Crushed rock and sand supply for Pacific infrastructure zone",
                "status": "active",
                "local_labor_pct": 82,
            },
            {
                "name": "Great Plains Structural Timber",
                "country": "Canada",
                "authorization_m": 1200,
                "purpose": "Mass timber and engineered lumber — carbon-certified supply",
                "status": "active",
                "local_labor_pct": 87,
            },
        ],
    },
    {
        "id": "medical-supply",
        "name": "Medical and Pharmaceutical Supply Chain",
        "icon": "💊",
        "description": (
            "Healthcare infrastructure requires a continuous supply of "
            "pharmaceuticals, medical devices, diagnostics, and cold-chain "
            "logistics. Phase Zero builds this supply chain in every region, "
            "ending dependency on single-source global suppliers."
        ),
        "total_authorized_b": 180,
        "companies": [
            {
                "name": "Hyderabad Pharma Commons",
                "country": "India",
                "authorization_m": 1800,
                "purpose": "Generic pharmaceutical API production — 400+ essential medicines",
                "status": "active",
                "local_labor_pct": 97,
            },
            {
                "name": "Lagos Medical Device Works",
                "country": "Nigeria",
                "authorization_m": 820,
                "purpose": "Diagnostic equipment and basic medical device manufacturing",
                "status": "authorizing",
                "local_labor_pct": 94,
            },
            {
                "name": "Andean Cold Chain Logistics",
                "country": "Colombia",
                "authorization_m": 640,
                "purpose": "Vaccine cold-chain network — Andean + Amazon regions",
                "status": "active",
                "local_labor_pct": 91,
            },
        ],
    },
]

# ── Phase Zero Summary Statistics ────────────────────────────────────────────
def summary():
    total_auth = sum(c["total_authorized_b"] for c in CATEGORIES)
    total_companies = sum(len(c["companies"]) for c in CATEGORIES)
    active = sum(
        1 for cat in CATEGORIES
        for co in cat["companies"] if co["status"] == "active"
    )
    oracle_ok = sum(1 for o in ORACLE if o["status"] == "OK")
    oracle_watch = sum(1 for o in ORACLE if o["status"] in ("MODERATE", "ELEVATED"))
    oracle_restricted = sum(1 for o in ORACLE if o["status"] == "RESTRICTED")
    return {
        "total_authorized_b": total_auth,
        "categories": len(CATEGORIES),
        "companies_authorized": total_companies,
        "companies_active": active,
        "oracle_ok": oracle_ok,
        "oracle_watch": oracle_watch,
        "oracle_restricted": oracle_restricted,
    }


def public_view():
    return {
        "oracle": ORACLE,
        "categories": CATEGORIES,
        "summary": summary(),
    }
