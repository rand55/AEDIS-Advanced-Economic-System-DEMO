# aedis_reserve.py
"""
AEDIS <-> Central Bank credit model (illustrative).

This computes a country's Public Needs Credit line and the live draw state for
the Reserve portal screen. The FORMULA is intentionally isolated here so it can
be swapped without touching the screen: change INDICATORS / weights / the
compute functions and the UI updates automatically.

IMPORTANT FRAMING (kept honest for the demo):
- The needs index is built from INDEPENDENT, externally-published indicators
  (WHO/UNICEF JMP, FAO, World Bank, etc.) - NOT self-reported by the country.
  That's what makes it defensible and gaming-resistant. The values below are
  illustrative placeholders standing in for those real data feeds.
- The credit line is capped by an ABSORPTION CEILING - how fast the country can
  actually turn money into built infrastructure. This is the real constraint;
  the screen shows it rather than pretending money creation is consequence-free.
"""

# ---- The independent indicator set (the swappable formula inputs) ----------
# Each indicator: a deficit score 0-100 (higher = greater unmet need), the
# real-world data source it stands in for, and a weight in the blended index.
INDICATORS = [
    {
        "key": "water",
        "label": "Water & Sanitation",
        "source": "WHO/UNICEF Joint Monitoring Programme",
        "metric": "% without safely managed drinking water",
        "weight": 0.28,
    },
    {
        "key": "health",
        "label": "Health Access",
        "source": "WHO Global Health Observatory",
        "metric": "Out-of-pocket cost burden + infant mortality",
        "weight": 0.30,
    },
    {
        "key": "housing",
        "label": "Housing Adequacy",
        "source": "UN-Habitat",
        "metric": "% in inadequate or informal housing",
        "weight": 0.22,
    },
    {
        "key": "food",
        "label": "Food Security",
        "source": "FAO State of Food Security",
        "metric": "Prevalence of undernourishment",
        "weight": 0.20,
    },
]

# ---- Illustrative country profiles -----------------------------------------
# deficit scores per indicator (0-100), population, absorption capacity, and a
# per-capita baseline (illustrative). In production these come from data feeds.
COUNTRIES = {
    "US": {
        "name": "United States",
        "central_bank": "Federal Reserve",
        "population": 335_000_000,
        "deficits": {"water": 12, "health": 46, "housing": 28, "food": 18},
        # absorption: relative capacity to build (0-1). High for the US.
        "absorption_capacity": 0.92,
        "per_capita_baseline": 1800,  # illustrative $ baseline per person
        # how much of this year's allocation has already been drawn
        "drawn_fraction": 0.41,
    },
    "CN": {
        "name": "China",
        "central_bank": "People's Bank of China",
        "population": 1_410_000_000,
        "deficits": {"water": 24, "health": 38, "housing": 30, "food": 22},
        "absorption_capacity": 0.88,  # very high build capacity
        "per_capita_baseline": 1800,
        "drawn_fraction": 0.36,
    },
    "IN": {
        "name": "India",
        "central_bank": "Reserve Bank of India",
        "population": 1_430_000_000,
        "deficits": {"water": 44, "health": 52, "housing": 49, "food": 41},
        "absorption_capacity": 0.62,
        "per_capita_baseline": 1800,
        "drawn_fraction": 0.29,
    },
    "NG": {
        "name": "Nigeria",
        "central_bank": "Central Bank of Nigeria",
        "population": 224_000_000,
        "deficits": {"water": 64, "health": 68, "housing": 60, "food": 55},
        "absorption_capacity": 0.48,  # capacity binds hard
        "per_capita_baseline": 1800,
        "drawn_fraction": 0.19,
    },
    "DE": {
        "name": "Germany",
        "central_bank": "Deutsche Bundesbank",
        "population": 84_000_000,
        "deficits": {"water": 8, "health": 22, "housing": 19, "food": 9},
        "absorption_capacity": 0.94,  # high capacity, low need
        "per_capita_baseline": 1800,
        "drawn_fraction": 0.33,
    },
    "KE": {
        "name": "Kenya",
        "central_bank": "Central Bank of Kenya",
        "population": 55_000_000,
        "deficits": {"water": 58, "health": 64, "housing": 61, "food": 49},
        "absorption_capacity": 0.55,
        "per_capita_baseline": 1800,
        "drawn_fraction": 0.23,
    },
}


def compute_needs_index(deficits):
    """Weighted blend of indicator deficits -> single 0-100 index."""
    total = 0.0
    for ind in INDICATORS:
        total += deficits.get(ind["key"], 0) * ind["weight"]
    return round(total, 1)


def compute_allocation(country):
    """Full credit computation for a country profile.

    base = population * per_capita_baseline * (needs_index / 100)
    absorption_ceiling = base * absorption_capacity
    credit_line = min(base, absorption_ceiling)   # ceiling binds when capacity is low
    """
    needs_index = compute_needs_index(country["deficits"])
    base = country["population"] * country["per_capita_baseline"] * (needs_index / 100.0)
    absorption_ceiling = base * country["absorption_capacity"]
    credit_line = min(base, absorption_ceiling)

    drawn = credit_line * country["drawn_fraction"]
    remaining = credit_line - drawn

    # inflation-risk read: how close current draw rate is to the absorption
    # ceiling. Near the ceiling = higher risk that new money outpaces real
    # build capacity. Illustrative gauge 0-100.
    utilization = (drawn / absorption_ceiling) if absorption_ceiling else 0
    inflation_risk = round(min(100, utilization * 100), 1)

    return {
        "needs_index": needs_index,
        "base_allocation": round(base),
        "absorption_ceiling": round(absorption_ceiling),
        "credit_line": round(credit_line),
        "drawn": round(drawn),
        "remaining": round(remaining),
        "utilization_pct": round(utilization * 100, 1),
        "inflation_risk": inflation_risk,
        "ceiling_binds": absorption_ceiling < base,
    }


def country_view(code):
    c = COUNTRIES.get(code)
    if not c:
        return None
    alloc = compute_allocation(c)
    return {
        "code": code,
        "name": c["name"],
        "central_bank": c["central_bank"],
        "population": c["population"],
        "indicators": [{
            "key": ind["key"], "label": ind["label"], "source": ind["source"],
            "metric": ind["metric"], "weight": ind["weight"],
            "deficit": c["deficits"].get(ind["key"], 0),
        } for ind in INDICATORS],
        "allocation": alloc,
    }


# ---- Illustrative recent draw ledger (the public record of credit issued) ---
def draw_ledger(code):
    """A few illustrative ledger entries: credit drawn against named project
    bundles, released on verified milestones. Stands in for the live feed that
    would connect to the public-works ledger. Draw sizes scale roughly with
    the country's population so large nations don't show tiny draws."""
    if code == "US":
        return [
            {"ref": "FED-DRAW-0412", "amount": 2_100_000_000,
             "against": "14 community clinics, 3 water systems, 900 housing units",
             "released_pct": 62, "status": "releasing on verified milestones"},
            {"ref": "FED-DRAW-0411", "amount": 1_450_000_000,
             "against": "Rural broadband (7 states), 2 water treatment plants",
             "released_pct": 100, "status": "fully released, assets logged"},
            {"ref": "FED-DRAW-0410", "amount": 980_000_000,
             "against": "Veterans housing, 5 bridge rehabilitations",
             "released_pct": 38, "status": "releasing on verified milestones"},
        ]

    country = COUNTRIES.get(code, {})
    pop = country.get("population", 50_000_000)
    # scale a base draw by population (illustrative)
    scale = max(0.4, pop / 200_000_000)
    a1 = int(900_000_000 * scale / 1_000_000) * 1_000_000
    a2 = int(560_000_000 * scale / 1_000_000) * 1_000_000
    prefix = code + "-DRAW"
    return [
        {"ref": prefix + "-0044", "amount": a1,
         "against": "Clean water systems, rural health clinics, housing units",
         "released_pct": 45, "status": "releasing on verified milestones"},
        {"ref": prefix + "-0043", "amount": a2,
         "against": "Maternal health centers, food security program",
         "released_pct": 80, "status": "releasing on verified milestones"},
    ]
