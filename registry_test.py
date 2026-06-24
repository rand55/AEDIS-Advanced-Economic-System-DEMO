"""Test the eligibility checker against each flag reason."""
from datetime import date
from aedis_registry import get_company, check_eligibility, COMPANIES

WA = "WA"
TODAY = date(2026, 6, 21)


def expect(label, result, eligible, code=None):
    ok = result["eligible"] == eligible
    if code is not None:
        ok = ok and any(f["code"] == code for f in result["flags"])
    status = "PASS" if ok else "FAIL"
    detail = "" if result["eligible"] else " | " + "; ".join(f["code"] for f in result["flags"])
    print(f"[{status}] {label}: eligible={result['eligible']}{detail}")
    assert ok, f"{label} -> {result}"


# Clean cases - should be eligible
expect("Cascade Grid -> power_grid in WA",
       check_eligibility(get_company("AEDIS-WA-1001"), "power_grid", WA, TODAY), True)
expect("Rainier Heavy Civil -> road in WA",
       check_eligibility(get_company("AEDIS-WA-1002"), "road", WA, TODAY), True)
expect("Puget Healthcare -> clinic in WA",
       check_eligibility(get_company("AEDIS-WA-1003"), "clinic", WA, TODAY), True)
expect("Olympia BioResearch -> medical_research in WA",
       check_eligibility(get_company("AEDIS-WA-1004"), "medical_research", WA, TODAY), True)
expect("Columbia Infrastructure -> power_grid in WA (multi-license)",
       check_eligibility(get_company("AEDIS-WA-1008"), "power_grid", WA, TODAY), True)

# Wrong state - Willamette is OR-only
expect("Willamette Power (OR) -> power_grid in WA",
       check_eligibility(get_company("AEDIS-OR-2001"), "power_grid", WA, TODAY), False, "wrong_state")

# Expired - Evergreen's healthcare cert expired 2024
expect("Evergreen (expired healthcare) -> clinic in WA",
       check_eligibility(get_company("AEDIS-WA-1005"), "clinic", WA, TODAY), False, "expired_license")

# Wrong job type - Sound Paving holds only heavy_highway, bids on clinic
expect("Sound Paving -> clinic in WA",
       check_eligibility(get_company("AEDIS-WA-1006"), "clinic", WA, TODAY), False, "wrong_job_type")

# Wrong job type - Tacoma Build (healthcare builder) bids on medical_research
expect("Tacoma Build -> medical_research in WA",
       check_eligibility(get_company("AEDIS-WA-1009"), "medical_research", WA, TODAY), False, "wrong_job_type")

# A clean company bidding the WRONG job they don't hold
expect("Cascade Grid -> clinic in WA (only holds electrical)",
       check_eligibility(get_company("AEDIS-WA-1001"), "clinic", WA, TODAY), False, "wrong_job_type")

print("\nAll eligibility checks passed.")
