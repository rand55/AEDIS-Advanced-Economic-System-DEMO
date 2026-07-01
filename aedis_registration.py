# aedis_registration.py
"""
Registration system logic. app.py's routes are thin wrappers around the
functions here, the same delegation pattern already used for phase0/training
(app.py owns @app.route + request/jsonify plumbing; this file owns the actual
behavior, so it's testable without spinning up Flask).

AUTH NOTE - read this before deploying anywhere public:
There is no real account system here. A registrant gets a `claim_token`
(a random string) when they start a draft and must present it on every
later write to that draft. That's enough to stop casual tampering and to
support a "resume your application later" flow, but it is NOT authentication
- anyone with the token (or who guesses/intercepts it) can edit the draft.
Before this goes live to real companies, the claim_token model needs to be
replaced with real accounts (email verification at minimum). Flagged loudly
here rather than left as a silent gap.

CAPACITY-VS-CLAIM CHECK:
From the earlier AEDIS framework discussion: "a 3-person shell serving
thousands" is itself a fraud signal, independent of anything else on the
application. check_capacity_plausibility() implements a first, simple version
of that - it is intentionally conservative (only flags clear mismatches) so
it adds review queue items rather than auto-rejecting anyone.
"""
import random
import secrets
import string
from datetime import datetime, date

from extensions import db
from models_registration import (
    Organization, Individual, OrganizationCredential, REGISTRATION_STATES,
)
import aedis_registration_schemas as schemas


# ---------------------------------------------------------------------------
# AEDIS ID issuance
# ---------------------------------------------------------------------------

_SECTOR_CODES = {
    "construction_civil_engineering": "CON",
    "energy_systems": "ENR",
    "healthcare_medical_facilities": "HCF",
    "medical_research_bioscience": "MED",
    "water_environmental_systems": "WAT",
    "mining_resource_extraction": "MIN",
    "telecommunications_digital_infrastructure": "TEL",
    "transportation_logistics": "TRN",
    "food_agricultural_systems": "AGR",
    "engineering_professional_consulting": "ENG",
    "workforce_transition": "WFT",
}


def _country_code(country_name):
    """Best-effort 2-3 letter tag for the AEDIS ID. Falls back to the first
    three letters of whatever was typed - good enough for a human-readable
    ID, not meant to be a real ISO lookup (the canonical 195-country list
    already lives in aedis_world_gen / aedis_reserve for anything that needs
    to be authoritative)."""
    if not country_name:
        return "XXX"
    cleaned = "".join(ch for ch in country_name.upper() if ch.isalpha())
    return cleaned[:3] or "XXX"


def generate_aedis_id(sector, country):
    code = _SECTOR_CODES.get(sector, "GEN")
    ctry = _country_code(country)
    suffix = "".join(random.choices(string.digits, k=4))
    return f"AEDIS-{ctry}-{code}-{suffix}"


def generate_claim_token():
    return secrets.token_urlsafe(24)


# ---------------------------------------------------------------------------
# Capacity-vs-claim plausibility check
# ---------------------------------------------------------------------------

# Rough, conservative thresholds: claimed annual revenue per employee above
# this is flagged for review, not auto-rejected. Tuned high on purpose -
# legitimate capital-intensive firms (mining, energy) run high revenue/head,
# so this only catches the extreme "tiny staff, huge claimed scope" pattern.
_REVENUE_PER_EMPLOYEE_FLAG_THRESHOLD = 5_000_000


def check_capacity_plausibility(form_data):
    """Returns a list of finding strings (empty if nothing looks off). Called
    at submit time and stored as part of the under_review note, not used to
    silently reject - matches "a hold is a question, not a verdict"."""
    findings = []
    try:
        employees = float(form_data.get("employee_count") or 0)
        revenue = float(form_data.get("annual_revenue") or 0)
    except (TypeError, ValueError):
        return findings
    if employees > 0 and revenue > 0:
        per_head = revenue / employees
        if per_head > _REVENUE_PER_EMPLOYEE_FLAG_THRESHOLD:
            findings.append(
                f"Claimed annual revenue (${revenue:,.0f}) implies "
                f"${per_head:,.0f} per employee against a staff of "
                f"{employees:.0f} - outside the typical range for this "
                f"sector. Not a rejection; flagged for reviewer attention."
            )
    if employees > 0 and employees < 3 and revenue > 2_000_000:
        findings.append(
            f"A staff of {employees:.0f} claiming ${revenue:,.0f} in annual "
            f"revenue warrants a capacity check before approval."
        )
    return findings


# ---------------------------------------------------------------------------
# Core operations - each raises ValueError(message) on bad input; app.py
# catches that and turns it into a 400 with the message as the error body.
# ---------------------------------------------------------------------------

def list_sectors_view():
    return {"sectors": schemas.list_sectors()}


def get_schema_view(sector, org_type):
    result = schemas.get_schema(sector, org_type)
    if not result:
        raise ValueError(f"Unknown sector/org_type: {sector}/{org_type}")
    return result


def start_application(payload):
    sector = payload.get("sector")
    org_type = payload.get("org_type")
    schema = schemas.get_schema(sector, org_type)
    if not schema:
        raise ValueError(f"Unknown sector/org_type: {sector}/{org_type}")

    country = payload.get("country")
    if not country:
        raise ValueError("country is required")

    token = generate_claim_token()

    if schema["is_individual"]:
        full_name = payload.get("full_name") or payload.get("legal_name")
        if not full_name:
            raise ValueError("full_name is required for an individual registration")
        record = Individual(
            full_name=full_name,
            sector=sector,
            org_type=org_type,
            country=country,
            region=payload.get("region"),
            city=payload.get("city"),
            claim_token=token,
            status="draft",
        )
        record.transition_to("draft", note="Application started")
        db.session.add(record)
        db.session.commit()
        return {"id": str(record.id), "claim_token": token, "is_individual": True,
                "status": record.status}

    legal_name = payload.get("legal_name")
    if not legal_name:
        raise ValueError("legal_name is required")
    org = Organization(
        legal_name=legal_name,
        sector=sector,
        org_type=org_type,
        country=country,
        region=payload.get("region"),
        city=payload.get("city"),
        contact_name=payload.get("contact_name"),
        contact_email=payload.get("contact_email"),
        contact_phone=payload.get("contact_phone"),
        claim_token=token,
        status="draft",
    )
    org.transition_to("draft", note="Application started")
    db.session.add(org)
    db.session.commit()
    return {"id": str(org.id), "claim_token": token, "is_individual": False,
            "status": org.status}


def _load_org_or_individual(record_id, is_individual):
    model = Individual if is_individual else Organization
    record = model.query.get(record_id)
    if not record:
        raise ValueError("Application not found")
    return record


def _check_claim(record, claim_token):
    if not claim_token or record.claim_token != claim_token:
        raise ValueError("Invalid or missing claim token for this application")


def get_application(record_id, is_individual, claim_token=None):
    record = _load_org_or_individual(record_id, is_individual)
    # Read access still requires the token - these are unapproved drafts,
    # not public records yet.
    if record.status not in ("active", "renewal_due"):
        _check_claim(record, claim_token)
    return record.to_dict()


def save_section(record_id, is_individual, claim_token, section_data, roster=None):
    record = _load_org_or_individual(record_id, is_individual)
    _check_claim(record, claim_token)
    if record.status not in ("draft", "documents_requested"):
        raise ValueError(
            f"Cannot edit an application in '{record.status}' state. "
            f"Only draft applications or ones with requested documents can be edited."
        )

    merged = dict(record.form_data or {})
    merged.update(section_data or {})
    record.form_data = merged

    # Universal fields can also be updated through this same endpoint if the
    # frontend sends them (legal_name, contact info, region/city, website).
    for attr in ("legal_name", "region", "city", "address", "website",
                 "contact_name", "contact_email", "contact_phone",
                 "founded_year", "employee_count_band", "annual_revenue_band"):
        if attr in (section_data or {}):
            setattr(record, attr, section_data[attr])

    db.session.add(record)

    # Roster entries (physician staff, PE roster, etc.) only apply to
    # Organization-type registrations.
    created_roster = []
    if roster and not is_individual:
        schema = schemas.get_schema(record.sector, record.org_type)
        for entry in roster:
            ind = Individual(
                organization_id=record.id,
                full_name=entry.get("full_name", "Unnamed"),
                role_title=entry.get("specialty") or entry.get("discipline") or
                            entry.get("role") or (schema or {}).get("roster_label"),
                sector=record.sector,
                org_type=record.org_type,
                form_data=entry,
                status="draft",
            )
            ind.transition_to("draft", note="Added via roster")
            db.session.add(ind)
            created_roster.append(ind)

    db.session.commit()
    return {"status": "saved", "form_data": record.form_data,
            "roster_added": len(created_roster)}


def upload_credential(record_id, is_individual, claim_token, document_type,
                       original_filename, stored_path):
    record = _load_org_or_individual(record_id, is_individual)
    _check_claim(record, claim_token)

    cred = OrganizationCredential(
        organization_id=(None if is_individual else record.id),
        individual_id=(record.id if is_individual else None),
        credential_type=document_type,
        original_filename=original_filename,
        file_path=stored_path,
    )
    db.session.add(cred)
    db.session.commit()
    return cred.to_dict()


def submit_application(record_id, is_individual, claim_token):
    record = _load_org_or_individual(record_id, is_individual)
    _check_claim(record, claim_token)

    if record.status not in ("draft", "documents_requested"):
        raise ValueError(f"Application already in '{record.status}' state - cannot resubmit.")

    schema = schemas.get_schema(record.sector, record.org_type)
    if not schema:
        raise ValueError("Application has no matching schema - data integrity issue.")

    ok, errors = schemas.validate_submission(record.sector, record.org_type, record.form_data or {})
    if not ok:
        raise ValueError("Missing required fields: " + "; ".join(errors))

    required_cred_types = {
        c["type"] for c in schema.get("required_credentials", [])
        if "condition_field" not in c
        or (record.form_data or {}).get(c["condition_field"]) == c["condition_value"]
    }
    if required_cred_types:
        have = {c.credential_type for c in
                (record.credentials if hasattr(record, "credentials") else [])}
        missing = required_cred_types - have
        if missing:
            record.transition_to(
                "documents_requested",
                note=f"Missing required documents: {', '.join(sorted(missing))}",
            )
            db.session.commit()
            return {"status": record.status,
                    "missing_documents": sorted(missing),
                    "message": "Submitted, but required documents are still missing."}

    record.submitted_at = datetime.utcnow()
    record.transition_to("submitted", note="Applicant submitted application")

    findings = check_capacity_plausibility(record.form_data or {}) if not is_individual else []
    record.transition_to(
        "under_review",
        note=("Routed to review. " + " ".join(findings)) if findings else
             "Routed to review.",
    )
    db.session.commit()
    return {"status": record.status, "capacity_findings": findings}


def admin_decide(record_id, is_individual, action, note=None):
    """action: 'approve' | 'request_documents' | 'suspend' | 'reactivate'"""
    record = _load_org_or_individual(record_id, is_individual)

    if action == "approve":
        if record.status != "under_review":
            raise ValueError(f"Can only approve from 'under_review', currently '{record.status}'")
        if not record.aedis_id:
            record.aedis_id = generate_aedis_id(record.sector, getattr(record, "country", "GLOBAL"))
        record.reviewed_at = datetime.utcnow()
        record.transition_to("approved", note=note or "Approved by reviewer")
        record.transition_to("active", note="Activated - now eligible to operate/bid")

        # The one sector-specific computation in an otherwise generic system:
        # a training applicant's actual Training Dividend gets calculated and
        # recorded the moment they're approved, using the real two-tier
        # policy in aedis_training.py. If more sectors end up needing an
        # on-approval calculation like this, that's the signal to generalize
        # this into a proper hook registry - one case doesn't justify that
        # yet.
        if record.sector == "workforce_transition" and record.org_type == "training_applicant":
            import aedis_training as training_module
            # dict(...) here is load-bearing, not stylistic: `record.form_data or {}`
            # would return the SAME object when form_data is already populated, and
            # SQLAlchemy's plain JSON column type doesn't track in-place mutation of
            # that object - only a genuinely new object gets flushed. dict(...) forces
            # the copy. (Every other form_data write in this file already does this
            # correctly; this was the one spot that didn't.)
            fd = dict(record.form_data or {})
            is_displaced = (fd.get("is_displaced") == "Yes")
            prior_salary = None
            if is_displaced:
                try:
                    prior_salary = float(fd.get("prior_monthly_salary") or 0) or None
                except (TypeError, ValueError):
                    prior_salary = None
            dividend = training_module.calculate_dividend(is_displaced, prior_salary)
            fd["calculated_dividend_monthly"] = dividend
            fd["dividend_basis"] = (
                "wage_replacement" if (is_displaced and prior_salary) else "living_wage"
            )
            record.form_data = fd
    elif action == "request_documents":
        record.transition_to("documents_requested", note=note or "Reviewer requested additional documents")
    elif action == "suspend":
        record.transition_to("suspended", note=note or "Suspended by reviewer")
    elif action == "reactivate":
        if record.status != "suspended":
            raise ValueError("Can only reactivate a suspended application")
        record.transition_to("active", note=note or "Reactivated by reviewer")
    else:
        raise ValueError(f"Unknown action: {action}")

    db.session.commit()
    return record.to_dict()


def admin_queue(status_filter=None):
    org_q = Organization.query
    ind_q = Individual.query
    if status_filter:
        org_q = org_q.filter_by(status=status_filter)
        ind_q = ind_q.filter_by(status=status_filter)
    orgs = [o.to_dict(include_individuals=False, include_credentials=False) for o in org_q.all()]
    inds = [i.to_dict() for i in ind_q.filter(Individual.organization_id.is_(None)).all()]
    return {"organizations": orgs, "individuals": inds}


def public_directory(sector=None, country=None, region=None):
    """Approved-and-active organizations only - this is the public-facing
    registry. Exactly the query that could eventually replace/feed the
    static aedis_registry.COMPANIES list used by the simulation's
    solicit_bids - flagged as the natural next integration step rather than
    wired in now, since the job_type taxonomy there (power_grid/road/clinic/
    medical_research) and the sector/org_type taxonomy here aren't yet
    mapped to each other."""
    q = Organization.query.filter(Organization.status.in_(["active", "renewal_due"]))
    if sector:
        q = q.filter_by(sector=sector)
    if country:
        q = q.filter_by(country=country)
    if region:
        q = q.filter_by(region=region)
    return [o.to_dict(include_individuals=False, include_credentials=False) for o in q.all()]
