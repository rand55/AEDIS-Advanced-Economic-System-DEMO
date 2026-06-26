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


# ============================================================================
# ALL-COUNTRY CENTRAL BANKS
# ============================================================================
# Real central bank names for every country. These are FACTUAL and must stay
# accurate - a country looking at this should recognize its own institution.
# The per-country economic figures (deficits, credit lines) remain ILLUSTRATIVE
# demo data, clearly labelled as such in the UI; only the bank names, country
# names, and populations are real.
_CENTRAL_BANKS = {
    "US": "Federal Reserve", "CN": "People's Bank of China",
    "IN": "Reserve Bank of India", "ID": "Bank Indonesia",
    "PK": "State Bank of Pakistan", "NG": "Central Bank of Nigeria",
    "BR": "Central Bank of Brazil", "BD": "Bangladesh Bank",
    "RU": "Bank of Russia", "MX": "Bank of Mexico",
    "ET": "National Bank of Ethiopia", "JP": "Bank of Japan",
    "PH": "Bangko Sentral ng Pilipinas", "EG": "Central Bank of Egypt",
    "CD": "Central Bank of the Congo", "VN": "State Bank of Vietnam",
    "IR": "Central Bank of Iran", "TR": "Central Bank of the Republic of Türkiye",
    "DE": "Deutsche Bundesbank", "TH": "Bank of Thailand",
    "GB": "Bank of England", "TZ": "Bank of Tanzania",
    "FR": "Banque de France", "ZA": "South African Reserve Bank",
    "IT": "Bank of Italy", "KE": "Central Bank of Kenya",
    "MM": "Central Bank of Myanmar", "CO": "Bank of the Republic (Colombia)",
    "KR": "Bank of Korea", "ES": "Bank of Spain",
    "UG": "Bank of Uganda", "AR": "Central Bank of Argentina",
    "DZ": "Bank of Algeria", "UA": "National Bank of Ukraine",
    "PL": "National Bank of Poland", "CA": "Bank of Canada",
    "MA": "Bank Al-Maghrib", "SA": "Saudi Central Bank",
    "PE": "Central Reserve Bank of Peru", "MY": "Bank Negara Malaysia",
    "GH": "Bank of Ghana", "MZ": "Bank of Mozambique",
    "AU": "Reserve Bank of Australia", "MG": "Central Bank of Madagascar",
    "CL": "Central Bank of Chile", "NL": "De Nederlandsche Bank",
    "EC": "Central Bank of Ecuador", "GT": "Bank of Guatemala",
    "SN": "Central Bank of West African States", "SE": "Sveriges Riksbank",
    "BO": "Central Bank of Bolivia", "RW": "National Bank of Rwanda",
    "NO": "Norges Bank", "NZ": "Reserve Bank of New Zealand",
    "AF": "Da Afghanistan Bank", "AO": "National Bank of Angola",
    "AL": "Bank of Albania", "AD": "(uses the euro - ECB)",
    "AE": "Central Bank of the United Arab Emirates", "AG": "Eastern Caribbean Central Bank",
    "AM": "Central Bank of Armenia", "AT": "Oesterreichische Nationalbank",
    "AZ": "Central Bank of Azerbaijan", "BS": "Central Bank of The Bahamas",
    "BH": "Central Bank of Bahrain", "BB": "Central Bank of Barbados",
    "BY": "National Bank of the Republic of Belarus", "BE": "National Bank of Belgium",
    "BZ": "Central Bank of Belize", "BJ": "Central Bank of West African States",
    "BT": "Royal Monetary Authority of Bhutan", "BA": "Central Bank of Bosnia and Herzegovina",
    "BW": "Bank of Botswana", "BN": "Brunei Darussalam Central Bank",
    "BG": "Bulgarian National Bank", "BF": "Central Bank of West African States",
    "BI": "Bank of the Republic of Burundi", "CV": "Bank of Cape Verde",
    "KH": "National Bank of Cambodia", "CM": "Bank of Central African States",
    "CF": "Bank of Central African States", "TD": "Bank of Central African States",
    "KM": "Central Bank of the Comoros", "CG": "Bank of Central African States",
    "CR": "Central Bank of Costa Rica", "HR": "Croatian National Bank",
    "CU": "Central Bank of Cuba", "CY": "Central Bank of Cyprus",
    "CZ": "Czech National Bank", "DK": "Danmarks Nationalbank",
    "DJ": "Central Bank of Djibouti", "DM": "Eastern Caribbean Central Bank",
    "DO": "Central Bank of the Dominican Republic", "TL": "Central Bank of Timor-Leste",
    "SV": "Central Reserve Bank of El Salvador", "GQ": "Bank of Central African States",
    "ER": "Bank of Eritrea", "EE": "Eesti Pank",
    "SZ": "Central Bank of Eswatini", "FJ": "Reserve Bank of Fiji",
    "FI": "Bank of Finland", "GA": "Bank of Central African States",
    "GM": "Central Bank of The Gambia", "GE": "National Bank of Georgia",
    "GR": "Bank of Greece", "GD": "Eastern Caribbean Central Bank",
    "GN": "Central Bank of the Republic of Guinea", "GW": "Central Bank of West African States",
    "GY": "Bank of Guyana", "HT": "Bank of the Republic of Haiti",
    "HN": "Central Bank of Honduras", "HU": "Hungarian National Bank",
    "IS": "Central Bank of Iceland", "IQ": "Central Bank of Iraq",
    "IE": "Central Bank of Ireland", "IL": "Bank of Israel",
    "JM": "Bank of Jamaica", "JO": "Central Bank of Jordan",
    "KZ": "National Bank of Kazakhstan", "KI": "(uses the Australian dollar)",
    "KP": "Central Bank of the DPR Korea", "KW": "Central Bank of Kuwait",
    "KG": "National Bank of the Kyrgyz Republic", "LA": "Bank of the Lao PDR",
    "LV": "Bank of Latvia", "LB": "Banque du Liban",
    "LS": "Central Bank of Lesotho", "LR": "Central Bank of Liberia",
    "LY": "Central Bank of Libya", "LI": "(uses the Swiss franc)",
    "LT": "Bank of Lithuania", "LU": "Central Bank of Luxembourg",
    "MW": "Reserve Bank of Malawi", "MV": "Maldives Monetary Authority",
    "ML": "Central Bank of West African States", "MT": "Central Bank of Malta",
    "MH": "(uses the US dollar)", "MR": "Central Bank of Mauritania",
    "MU": "Bank of Mauritius", "FM": "(uses the US dollar)",
    "MD": "National Bank of Moldova", "MC": "(uses the euro)",
    "MN": "Bank of Mongolia", "ME": "Central Bank of Montenegro",
    "NA": "Bank of Namibia", "NR": "(uses the Australian dollar)",
    "NP": "Nepal Rastra Bank", "NI": "Central Bank of Nicaragua",
    "NE": "Central Bank of West African States", "MK": "National Bank of North Macedonia",
    "OM": "Central Bank of Oman", "PW": "(uses the US dollar)",
    "PA": "(uses the US dollar; National Bank of Panama)", "PG": "Bank of Papua New Guinea",
    "PY": "Central Bank of Paraguay", "PT": "Banco de Portugal",
    "QA": "Qatar Central Bank", "RO": "National Bank of Romania",
    "WS": "Central Bank of Samoa", "SM": "Central Bank of San Marino",
    "ST": "Central Bank of São Tomé and Príncipe", "RS": "National Bank of Serbia",
    "SC": "Central Bank of Seychelles", "SL": "Bank of Sierra Leone",
    "SG": "Monetary Authority of Singapore", "SK": "National Bank of Slovakia",
    "SI": "Bank of Slovenia", "SB": "Central Bank of Solomon Islands",
    "SO": "Central Bank of Somalia", "SS": "Bank of South Sudan",
    "LK": "Central Bank of Sri Lanka", "KN": "Eastern Caribbean Central Bank",
    "LC": "Eastern Caribbean Central Bank", "VC": "Eastern Caribbean Central Bank",
    "SD": "Central Bank of Sudan", "SR": "Central Bank of Suriname",
    "CH": "Swiss National Bank", "SY": "Central Bank of Syria",
    "TW": "Central Bank of the Republic of China (Taiwan)", "TJ": "National Bank of Tajikistan",
    "TG": "Central Bank of West African States", "TO": "National Reserve Bank of Tonga",
    "TT": "Central Bank of Trinidad and Tobago", "TN": "Central Bank of Tunisia",
    "TM": "Central Bank of Turkmenistan", "TV": "(uses the Australian dollar)",
    "UY": "Central Bank of Uruguay", "UZ": "Central Bank of Uzbekistan",
    "VU": "Reserve Bank of Vanuatu", "VA": "(uses the euro)",
    "VE": "Central Bank of Venezuela", "CI": "Central Bank of West African States",
    "ZM": "Bank of Zambia", "ZW": "Reserve Bank of Zimbabwe",
}


def _derive_profile(code, name, pop_millions, gap):
    """Build a reserve profile for any country from the world roster's
    population + development-gap, when it's not one of the hand-authored rich
    profiles. Deficit scores are derived from the single 'gap' figure with
    small per-indicator variation so the needs index is plausible. ILLUSTRATIVE.
    """
    g = int(round(gap * 100))
    deficits = {
        "water": max(2, min(95, g + 4)),
        "health": max(2, min(95, g + 8)),
        "housing": max(2, min(95, g)),
        "food": max(2, min(95, g - 4)),
    }
    # absorption capacity: richer/low-gap countries can build faster
    absorption = round(min(0.95, max(0.40, 1.0 - gap * 0.75)), 2)
    return {
        "name": name,
        "central_bank": _CENTRAL_BANKS.get(code, "Central Bank"),
        "population": int(pop_millions * 1_000_000),
        "deficits": deficits,
        "absorption_capacity": absorption,
        "per_capita_baseline": 1800,
        "drawn_fraction": 0.30,
    }


def _full_country_table():
    """Merge the 6 hand-authored rich profiles with derived profiles for every
    other country in the world roster, so the reserve portal covers all nations
    with real central bank names."""
    import aedis_world_gen as _gen
    table = dict(COUNTRIES)  # start with the rich hand-authored ones
    for code, name, pop_m, gap in _gen._NATIONS:
        if code not in table:
            table[code] = _derive_profile(code, name, pop_m, gap)
        else:
            # ensure even hand-authored ones carry the canonical bank name
            table[code]["central_bank"] = _CENTRAL_BANKS.get(code, table[code]["central_bank"])
    return table


# Replace the module-level COUNTRIES with the full all-nation table.
COUNTRIES = _full_country_table()
