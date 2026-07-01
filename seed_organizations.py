# seed_organizations.py
"""
Run this once to load the real-company launch data into your AEDIS database.

    python seed_organizations.py

What it does:
  - Reads COMPANIES from aedis_company_seed.py
  - Creates one Organization row per company, set directly to 'active'
    status with a real AEDIS ID (these are pre-verified, known real
    companies - seed data, not self-submitted applications, so they skip
    the draft -> documents_requested -> under_review wall that a real
    self-registration goes through).
  - Marks seed_source=True on every row, so the UI/data layer can always
    tell a launch-seed company apart from one that registered itself.
  - Skips any company whose legal_name already exists, so it's safe to run
    more than once (e.g. after adding new companies to the seed file).

This does NOT touch the simulation's aedis_registry.COMPANIES list - that's
a separate, intentionally small WA-focused training dataset for the
eligibility-check game mechanic. This script populates the real
registration system's Organization table instead.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from extensions import db
from models_registration import Organization
from aedis_company_seed import COMPANIES
import aedis_registration as company_registration


def run():
    with app.app_context():
        db.create_all()

        existing_names = {
            name for (name,) in db.session.query(Organization.legal_name).all()
        }

        created, skipped = 0, 0
        for c in COMPANIES:
            if c["legal_name"] in existing_names:
                skipped += 1
                continue

            org = Organization(
                legal_name=c["legal_name"],
                sector=c["sector"],
                org_type=c["org_type"],
                country=c["country"],
                region=c.get("region"),
                city=c.get("city"),
                website=c.get("website"),
                founded_year=c.get("founded_year"),
                employee_count_band=c.get("employee_count_band"),
                annual_revenue_band=c.get("annual_revenue_band"),
                form_data=c.get("form_data", {}),
                seed_source=True,
                aedis_id=company_registration.generate_aedis_id(c["sector"], c["country"]),
                status="active",
            )
            org.transition_to(
                "active",
                note="Launch-seed real company - pre-verified by public record, "
                     "not a self-submitted application",
            )
            db.session.add(org)
            created += 1

        db.session.commit()
        print(f"Seed complete: {created} organizations created, {skipped} already present (skipped).")

        total_active = Organization.query.filter_by(status="active").count()
        print(f"Total active organizations in database: {total_active}")


if __name__ == "__main__":
    run()
