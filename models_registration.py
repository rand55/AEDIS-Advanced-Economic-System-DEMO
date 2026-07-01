# models_registration.py
"""
The AEDIS registration system - the actual intake software.

This is separate from models.py (the simulation/demo layer: Player, Region,
Contract, etc.) on purpose. The simulation models represent a playable demo
of AEDIS mechanics. These models represent the real thing: a company,
clinic, physician, or contractor filling out a real form and getting a real
AEDIS ID that downstream systems (registry eligibility checks, bidding,
the public portal) can reference.

Three tables carry the whole system:

  Organization          One row per registered company / facility / entity.
                         Universal fields (name, sector, type, location,
                         status) are real columns. Sector-specific answers
                         (the "bond amount" on a contractor form vs the
                         "bed count" on a hospital form) live in the
                         `form_data` JSON column, validated server-side
                         against the schema in aedis_registration_schemas.py
                         before they're ever written. JSON-for-variable-
                         fields, real-columns-for-universal-fields is the
                         same pattern already used on Region.resource_reserves
                         in models.py - this isn't a new convention.

  Individual             One row per licensed person: a physician, a PE, a
                         pilot, a CPA. Can stand alone (Individual Physician
                         registering themselves) or be attached to an
                         Organization (a hospital's medical staff roster).

  OrganizationCredential  One row per uploaded credential document: a
                         license, a bond certificate, an accreditation
                         letter. Tracks verification status separately from
                         the org's overall registration status, because a
                         credential can expire or get revoked long after
                         the org itself was approved.
"""
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, JSON,
    ForeignKey, DECIMAL, Text
)
from sqlalchemy.orm import relationship

from extensions import db
from models import GUID  # reuse the existing cross-dialect UUID type


REGISTRATION_STATES = [
    "draft", "submitted", "documents_requested", "under_review",
    "approved", "active", "renewal_due", "suspended",
]


class Organization(db.Model):
    __tablename__ = 'organizations'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)

    # Issued only on approval - this is the credential the rest of AEDIS
    # (bidding, eligibility checks, the public portal) keys off of. Null
    # while the registration is still a draft or under review.
    aedis_id = Column(String(64), unique=True, nullable=True, index=True)

    # --- Universal fields, present on every org regardless of sector ---
    legal_name = Column(String(256), nullable=False)
    sector = Column(String(64), nullable=False)          # e.g. construction_civil
    org_type = Column(String(64), nullable=False)         # e.g. general_contractor
    country = Column(String(128), nullable=False)
    region = Column(String(128))                          # state/province
    city = Column(String(128))
    address = Column(String(256))
    contact_name = Column(String(128))
    contact_email = Column(String(128))
    contact_phone = Column(String(64))
    website = Column(String(256))
    founded_year = Column(Integer, nullable=True)
    employee_count_band = Column(String(32), nullable=True)   # "1-10","11-50","1000-5000","10000+",...
    annual_revenue_band = Column(String(32), nullable=True)

    # Lightweight draft-ownership token (legacy mechanism - see module
    # docstring and the Account model below for the real one). The frontend
    # stores this in localStorage to resume a draft pre-login; the server
    # accepts EITHER a matching claim_token OR a logged-in session whose
    # account_id matches, so existing token-based flows keep working
    # unchanged while accounts are the path forward.
    claim_token = Column(String(64), nullable=True)
    account_id = Column(GUID(), ForeignKey('accounts.id'), nullable=True)
    seed_source = Column(Boolean, default=False)  # True for launch-seed real companies

    # --- Sector-specific answers, validated against the schema on write ---
    form_data = Column(JSON, default=dict)

    # --- Workflow state ---
    # Proposed 8-state lifecycle (I could not locate an existing explicit
    # spec for this anywhere available to me - this is a one-line change in
    # REGISTRATION_STATES below if you already have a different 8 states in
    # mind; nothing structural depends on the exact names):
    #   draft -> submitted -> documents_requested -> under_review
    #         -> approved -> active -> renewal_due
    #                              -> suspended
    # "documents_requested" is the wall, not a flag: AEDIS always names what's
    # missing rather than silently rejecting (per the original design notes).
    status = Column(String(32), default='draft', nullable=False)
    rejection_reason = Column(Text, nullable=True)

    # Full transition history as a public-auditable trail, consistent with
    # AEDIS's anti-corruption thesis: every state change is a timestamped,
    # attributable record, not just a mutable status column.
    state_history = Column(JSON, default=list)  # [{state, at, note}, ...]

    created_at = Column(DateTime, default=datetime.utcnow)
    submitted_at = Column(DateTime, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    reviewed_by = Column(String(128), nullable=True)

    individuals = relationship(
        "Individual", back_populates="organization",
        cascade="all, delete-orphan"
    )
    credentials = relationship(
        "OrganizationCredential", back_populates="organization",
        cascade="all, delete-orphan"
    )
    account = relationship("Account", back_populates="organizations")

    def __repr__(self):
        return f"<Organization {self.legal_name} [{self.status}]>"

    def transition_to(self, new_state, note=None):
        """The only sanctioned way to change .status - always appends a
        timestamped history entry so the lifecycle stays a real audit trail."""
        history = list(self.state_history or [])
        history.append({
            "state": new_state,
            "at": datetime.utcnow().isoformat(),
            "note": note,
        })
        self.state_history = history
        self.status = new_state

    def to_dict(self, include_individuals=True, include_credentials=True):
        out = {
            'id': str(self.id),
            'aedis_id': self.aedis_id,
            'legal_name': self.legal_name,
            'sector': self.sector,
            'org_type': self.org_type,
            'country': self.country,
            'region': self.region,
            'city': self.city,
            'address': self.address,
            'contact_name': self.contact_name,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'website': self.website,
            'founded_year': self.founded_year,
            'employee_count_band': self.employee_count_band,
            'annual_revenue_band': self.annual_revenue_band,
            'form_data': self.form_data or {},
            'status': self.status,
            'state_history': self.state_history or [],
            'rejection_reason': self.rejection_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
        }
        if include_individuals:
            out['individuals'] = [i.to_dict() for i in self.individuals]
        if include_credentials:
            out['credentials'] = [c.to_dict() for c in self.credentials]
        return out


class Individual(db.Model):
    """A licensed person: physician, PE, CPA, pilot, etc.

    `organization_id` is nullable on purpose - an Individual Physician
    registering standalone (not yet affiliated with any clinic) has no
    parent Organization. A hospital's medical staff roster is a list of
    Individual rows that DO point back to that hospital's Organization.id.
    """
    __tablename__ = 'individuals'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    organization_id = Column(GUID(), ForeignKey('organizations.id'), nullable=True)

    aedis_id = Column(String(64), unique=True, nullable=True, index=True)
    claim_token = Column(String(64), nullable=True)
    account_id = Column(GUID(), ForeignKey('accounts.id'), nullable=True)

    full_name = Column(String(128), nullable=False)
    role_title = Column(String(128))          # e.g. "Cardiologist", "Structural PE"
    sector = Column(String(64), nullable=False)
    org_type = Column(String(64), nullable=False)   # e.g. individual_physician

    # An Individual can be standalone (a worker or solo practitioner with no
    # parent Organization) so it needs its own location fields, same as
    # Organization has - previously missing, which meant a standalone
    # registrant's country was silently dropped on the floor.
    country = Column(String(128), nullable=True)
    region = Column(String(128), nullable=True)
    city = Column(String(128), nullable=True)

    # Role-specific answers (license #, NPI, DEA #, board certs, etc.)
    # validated against the schema the same way Organization.form_data is.
    form_data = Column(JSON, default=dict)

    status = Column(String(32), default='draft', nullable=False)
    state_history = Column(JSON, default=list)
    rejection_reason = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    submitted_at = Column(DateTime, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)

    organization = relationship("Organization", back_populates="individuals")
    credentials = relationship(
        "OrganizationCredential", back_populates="individual",
        cascade="all, delete-orphan"
    )
    account = relationship("Account", back_populates="individuals",
                           foreign_keys="Individual.account_id")

    def __repr__(self):
        return f"<Individual {self.full_name} [{self.status}]>"

    def transition_to(self, new_state, note=None):
        history = list(self.state_history or [])
        history.append({"state": new_state, "at": datetime.utcnow().isoformat(), "note": note})
        self.state_history = history
        self.status = new_state

    def to_dict(self):
        return {
            'id': str(self.id),
            'aedis_id': self.aedis_id,
            'organization_id': str(self.organization_id) if self.organization_id else None,
            'full_name': self.full_name,
            'role_title': self.role_title,
            'sector': self.sector,
            'org_type': self.org_type,
            'country': self.country,
            'region': self.region,
            'city': self.city,
            'form_data': self.form_data or {},
            'status': self.status,
            'state_history': self.state_history or [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class OrganizationCredential(db.Model):
    """One uploaded credential document: a license, bond certificate,
    accreditation letter, insurance certificate. Attached to either an
    Organization or an Individual (never both - one will be null)."""
    __tablename__ = 'organization_credentials'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    organization_id = Column(GUID(), ForeignKey('organizations.id'), nullable=True)
    individual_id = Column(GUID(), ForeignKey('individuals.id'), nullable=True)

    credential_type = Column(String(64), nullable=False)   # e.g. general_contractor_license
    credential_number = Column(String(128))
    issuing_body = Column(String(128))
    issuing_region = Column(String(64))
    expiry_date = Column(String(32))            # ISO date string, kept simple
    file_path = Column(String(512))             # path on disk where the upload landed
    original_filename = Column(String(256))

    verified = Column(Boolean, default=False)
    verified_at = Column(DateTime, nullable=True)
    verification_note = Column(Text, nullable=True)

    uploaded_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="credentials")
    individual = relationship("Individual", back_populates="credentials")

    def __repr__(self):
        return f"<Credential {self.credential_type} verified={self.verified}>"

    def to_dict(self):
        return {
            'id': str(self.id),
            'organization_id': str(self.organization_id) if self.organization_id else None,
            'individual_id': str(self.individual_id) if self.individual_id else None,
            'credential_type': self.credential_type,
            'credential_number': self.credential_number,
            'issuing_body': self.issuing_body,
            'issuing_region': self.issuing_region,
            'expiry_date': self.expiry_date,
            'original_filename': self.original_filename,
            'verified': self.verified,
            'verified_at': self.verified_at.isoformat() if self.verified_at else None,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None,
        }


class Account(db.Model):
    """A real user account on the AEDIS portal.

    An Account is what ties together everything an entity has submitted:
    their Organization records, their Individual records (for solo
    practitioners or displaced workers), their uploaded credentials. Without
    an account, registrations live behind a one-time claim token that expires
    when the browser tab closes. With an account, a company can have multiple
    people managing the same registration, resume a draft on any device, and
    receive renewal notices.

    account_type controls what the account holder can do:
      registrant   Default. Can start, edit, and submit their own applications.
                   Cannot see anyone else's applications.
      reviewer     Read access to the admin queue. Can mark documents verified,
                   request missing items, and move applications to under_review.
                   Cannot approve or issue AEDIS IDs (that's admin-only).
      admin        Full access. Can approve applications, issue AEDIS IDs,
                   suspend registrations, and see everything.

    email_verified: For a local installer this starts True (no SMTP needed).
    Set AEDIS_REQUIRE_EMAIL_VERIFY=1 in the environment to enforce real email
    confirmation before an account can submit applications.
    """
    __tablename__ = 'accounts'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)

    email = Column(String(256), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)

    full_name = Column(String(256), nullable=False)
    account_type = Column(String(32), default='registrant', nullable=False)
    # registrant | reviewer | admin

    email_verified = Column(Boolean, default=True)   # True by default for local installs
    email_verify_token = Column(String(64), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    last_login_at = Column(DateTime, nullable=True)

    organizations = relationship(
        "Organization", back_populates="account",
        foreign_keys="Organization.account_id"
    )
    individuals = relationship(
        "Individual", back_populates="account",
        foreign_keys="Individual.account_id"
    )

    def __repr__(self):
        return f"<Account {self.email} [{self.account_type}]>"

    def to_dict(self, include_applications=False):
        out = {
            'id': str(self.id),
            'email': self.email,
            'full_name': self.full_name,
            'account_type': self.account_type,
            'email_verified': self.email_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None,
        }
        if include_applications:
            out['organizations'] = [
                o.to_dict(include_individuals=False, include_credentials=False)
                for o in self.organizations
            ]
            out['individuals'] = [i.to_dict() for i in self.individuals]
        return out
