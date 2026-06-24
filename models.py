# models.py
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, JSON,
    ForeignKey, DECIMAL, UniqueConstraint
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.types import TypeDecorator, CHAR
from sqlalchemy.orm import relationship

from extensions import db


class GUID(TypeDecorator):
    """Platform-independent UUID type.

    Uses Postgres' native UUID type in production, and falls back to a
    CHAR(32) hex string everywhere else (e.g. SQLite) - so this same
    models.py runs against SQLite with zero setup for local dev, and
    against Postgres in production with no code changes.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if dialect.name == 'postgresql':
            return str(value)
        if not isinstance(value, uuid.UUID):
            value = uuid.UUID(str(value))
        return value.hex

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if not isinstance(value, uuid.UUID):
            value = uuid.UUID(value)
        return value


class Player(db.Model):
    __tablename__ = 'players'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    username = Column(String(64), unique=True, nullable=False)
    reputation_score = Column(Integer, default=100)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    regions = relationship("Region", back_populates="player")
    audit_reports = relationship("Audit", back_populates="auditor")
    votes = relationship("Vote", back_populates="player")

    def __repr__(self):
        return f"<Player {self.username}>"


class Region(db.Model):
    __tablename__ = 'regions'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    player_id = Column(GUID(), ForeignKey('players.id'))
    name = Column(String(128), nullable=False)
    state = Column(String(2), default='WA')  # US state - drives bid licensing checks
    sic_pool = Column(DECIMAL(20, 2), default=0.0)
    population = Column(Integer, default=10000)
    health_metric = Column(DECIMAL(5, 2), default=70.0)
    resource_reserves = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    player = relationship("Player", back_populates="regions")
    allocations = relationship("SICAllocation", back_populates="region")
    contracts = relationship("Contract", back_populates="region")
    patches = relationship("Patch", back_populates="region")
    audits = relationship("Audit", back_populates="region")

    def __repr__(self):
        return f"<Region {self.name}>"


class SICAllocation(db.Model):
    __tablename__ = 'sic_allocations'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    region_id = Column(GUID(), ForeignKey('regions.id'))
    amount = Column(DECIMAL(20, 2), nullable=False)
    project_type = Column(String(64))
    status = Column(String(32), default='pending')  # pending, completed
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    region = relationship("Region", back_populates="allocations")

    def __repr__(self):
        return f"<SICAllocation {self.project_type}: {self.amount}>"


class Contract(db.Model):
    __tablename__ = 'contracts'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    region_id = Column(GUID(), ForeignKey('regions.id'))
    contractor_id = Column(String(128))
    company_aedis_id = Column(String(64))   # which registered company bid
    job_type = Column(String(64))           # power_grid, road, clinic, medical_research
    eligible = Column(Boolean, default=True)  # did it pass the licensing check?
    flag_reason = Column(String(512))         # why it was flagged (if not eligible)
    sic_amount = Column(DECIMAL(20, 2), nullable=False)
    material_volume = Column(DECIMAL(20, 2), default=0.0)
    societal_utility_score = Column(DECIMAL(5, 2), default=0.0)
    status = Column(String(32), default='bidding')  # bidding, active, completed, frozen, fraud, rejected
    fraud_flag = Column(Boolean, default=False)
    # Real column - the original used setattr() to bolt a 'progress'
    # attribute onto the Python object, which is never persisted to the DB
    # and silently resets to 0 on every single request.
    progress = Column(DECIMAL(5, 2), default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    region = relationship("Region", back_populates="contracts")
    audits = relationship("Audit", back_populates="contract")

    def __repr__(self):
        return f"<Contract {self.id} - {self.status}>"


class Audit(db.Model):
    __tablename__ = 'audits'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    contract_id = Column(GUID(), ForeignKey('contracts.id'))
    region_id = Column(GUID(), ForeignKey('regions.id'))
    auditor_id = Column(GUID(), ForeignKey('players.id'))
    finding = Column(String(256))
    ruling = Column(String(32))  # mistake, malice, false_accusation
    penalty_amount = Column(DECIMAL(20, 2), default=0.0)
    # Real column, same reasoning as Contract.progress above.
    tick_counter = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    contract = relationship("Contract", back_populates="audits")
    region = relationship("Region", back_populates="audits")
    auditor = relationship("Player", back_populates="audit_reports")

    def __repr__(self):
        return f"<Audit {self.id} - {self.ruling}>"


class Patch(db.Model):
    __tablename__ = 'patches'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    region_id = Column(GUID(), ForeignKey('regions.id'))
    title = Column(String(256), nullable=False)
    description = Column(String(1024))
    gemini_generated_patch = Column(String(4096))
    sandbox_status = Column(String(32), default='pending')
    vote_ratio = Column(DECIMAL(5, 2), default=0.0)
    status = Column(String(32), default='draft')
    created_at = Column(DateTime, default=datetime.utcnow)
    exported_at = Column(DateTime, nullable=True)

    region = relationship("Region", back_populates="patches")
    votes = relationship("Vote", back_populates="patch")

    def __repr__(self):
        return f"<Patch {self.title} - {self.status}>"


class Vote(db.Model):
    __tablename__ = 'votes'

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    patch_id = Column(GUID(), ForeignKey('patches.id'))
    player_id = Column(GUID(), ForeignKey('players.id'))
    vote_value = Column(Boolean)
    created_at = Column(DateTime, default=datetime.utcnow)

    patch = relationship("Patch", back_populates="votes")
    player = relationship("Player", back_populates="votes")

    __table_args__ = (UniqueConstraint('patch_id', 'player_id', name='unique_player_patch_vote'),)

    def __repr__(self):
        return f"<Vote {self.patch_id} - {self.player_id}>"


class SimulationTick(db.Model):
    __tablename__ = 'simulation_ticks'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tick_number = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    speed_multiplier = Column(Integer, default=1)

    def __repr__(self):
        return f"<SimulationTick #{self.tick_number}>"
