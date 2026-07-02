# app.py
import os
import random
from datetime import datetime, date

from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from extensions import db
import aedis_registry as registry
import aedis_public_world as world
import aedis_world_gen as gen
import aedis_reserve as reserve
import aedis_medical as medical
import aedis_phase0 as phase0
import aedis_training as training
import models_registration  # noqa: F401 - imported so db.create_all() sees these tables
import aedis_registration as company_registration
import aedis_auth as auth

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = os.environ.get(
    'AEDIS_SECRET_KEY',
    'aedis-dev-key-change-this-before-going-public'
)
# Session lifetime: 7 days so users aren't constantly re-logging in
# on a local install. Change to timedelta(hours=1) for any hosted deployment.
from datetime import timedelta
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)


@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/portal')
def portal():
    return send_from_directory(app.static_folder, 'portal.html')


@app.route('/case')
def case():
    return send_from_directory(app.static_folder, 'case.html')


@app.route('/reserve')
def reserve_page():
    return send_from_directory(app.static_folder, 'reserve.html')


@app.route('/findwork')
def findwork():
    return send_from_directory(app.static_folder, 'findwork.html')


@app.route('/medical')
def medical_page():
    return send_from_directory(app.static_folder, 'medical.html')


@app.route('/phase0')
def phase0_page():
    return send_from_directory(app.static_folder, 'phase0.html')


@app.route('/training')
def training_page():
    return send_from_directory(app.static_folder, 'training.html')


@app.route('/register')
def register_page():
    return send_from_directory(app.static_folder, 'register.html')


# Sector-specific registration form pages
@app.route('/register_company')
def register_company():
    return send_from_directory(app.static_folder, 'register.html')


@app.route('/register_construction')
def register_construction():
    return send_from_directory(app.static_folder, 'register_construction.html')


@app.route('/register_healthcare')
def register_healthcare():
    return send_from_directory(app.static_folder, 'register_healthcare.html')


@app.route('/register_worker')
def register_worker():
    return send_from_directory(app.static_folder, 'register_worker.html')


@app.route('/register_energy')
def register_energy():
    return send_from_directory(app.static_folder, 'register_energy.html')


@app.route('/register_research')
def register_research():
    return send_from_directory(app.static_folder, 'register_research.html')


@app.route('/register_water')
def register_water():
    return send_from_directory(app.static_folder, 'register_water.html')


@app.route('/register_mining')
def register_mining():
    return send_from_directory(app.static_folder, 'register_mining.html')


@app.route('/register_telecom')
def register_telecom():
    return send_from_directory(app.static_folder, 'register_telecom.html')


@app.route('/register_logistics')
def register_logistics():
    return send_from_directory(app.static_folder, 'register_logistics.html')


@app.route('/register_agriculture')
def register_agriculture():
    return send_from_directory(app.static_folder, 'register_agriculture.html')


@app.route('/register_engineering')
def register_engineering():
    return send_from_directory(app.static_folder, 'register_engineering.html')


@app.route('/api/phase0', methods=['GET'])
def phase0_data():
    return jsonify(phase0.public_view())


@app.route('/api/training', methods=['GET'])
def training_data():
    return jsonify(training.public_view())


@app.route('/templates/job')
def template_job():
    return send_from_directory(app.static_folder, 'template_job.html')


@app.route('/templates/bid')
def template_bid():
    return send_from_directory(app.static_folder, 'template_bid.html')


@app.route('/templates/research')
def template_research():
    return send_from_directory(app.static_folder, 'template_research.html')
# Defaults to a local SQLite file so you can run this with zero setup.
# Point DATABASE_URL at Postgres for production, e.g.:
#   postgresql://aedis_user:aedis_password@localhost/aedis_db
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'sqlite:///aedis_dev.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

from models import (
    Player, Region, SICAllocation, Contract, Audit, Patch, Vote, SimulationTick
)


def validate_positive_amount(value, field_name):
    try:
        val = float(value)
    except (TypeError, ValueError):
        return {'valid': False, 'error': f'{field_name} must be a number'}
    if val <= 0:
        return {'valid': False, 'error': f'{field_name} must be positive'}
    return {'valid': True, 'value': val}


# === PLAYER ENDPOINTS ===

@app.route('/api/players/create', methods=['POST'])
def create_player():
    data = request.json or {}
    username = data.get('username')
    if not username:
        return jsonify({'error': 'username required'}), 400
    if Player.query.filter_by(username=username).first():
        return jsonify({'error': 'username already exists'}), 400

    player = Player(username=username)
    db.session.add(player)
    db.session.commit()

    return jsonify({
        'message': 'Player created',
        'player_id': str(player.id),
        'username': player.username
    }), 201


# === REGION ENDPOINTS ===

@app.route('/api/regions/create', methods=['POST'])
def create_region():
    data = request.json or {}
    player_id = data.get('player_id')
    name = data.get('name')
    if not player_id or not name:
        return jsonify({'error': 'player_id and name required'}), 400

    player = Player.query.get(player_id)
    if not player:
        return jsonify({'error': 'Player not found'}), 404

    region = Region(
        player_id=player.id,
        name=name,
        state=data.get('state', 'WA'),
        sic_pool=10000.0,
        population=10000,
        health_metric=70.0,
        resource_reserves={"copper": 1000, "lithium": 500, "steel": 5000, "concrete": 10000}
    )
    db.session.add(region)
    db.session.commit()

    return jsonify({
        'message': 'Region created',
        'region_id': str(region.id),
        'name': region.name,
        'state': region.state,
        'starting_sic': float(region.sic_pool)
    }), 201


@app.route('/api/regions/<region_id>', methods=['GET'])
def get_region(region_id):
    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404

    return jsonify({
        'id': str(region.id),
        'name': region.name,
        'state': region.state,
        'sic_pool': float(region.sic_pool),
        'population': region.population,
        'health_metric': float(region.health_metric),
        'resource_reserves': region.resource_reserves
    })


@app.route('/api/regions/<region_id>/allocate', methods=['POST'])
def allocate_sic(region_id):
    data = request.json or {}
    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404

    amount_check = validate_positive_amount(data.get('amount'), 'amount')
    if not amount_check['valid']:
        return jsonify({'error': amount_check['error']}), 400

    project_type = data.get('project_type')
    if not project_type:
        return jsonify({'error': 'project_type required'}), 400

    allocation = SICAllocation(
        region_id=region.id,
        amount=amount_check['value'],
        project_type=project_type,
        status='pending'
    )
    db.session.add(allocation)
    db.session.commit()

    return jsonify({'message': 'SIC allocation created', 'allocation_id': str(allocation.id)}), 201


@app.route('/api/allocations/<allocation_id>/complete', methods=['POST'])
def complete_allocation(allocation_id):
    """There was previously no way to ever mark an allocation 'completed' -
    which meant the tick loop's health/SIC-growth-from-completed-projects
    logic could never fire. This is the simplest possible bridge for the
    MVP; later this should be driven by contract completion instead of a
    manual call."""
    allocation = SICAllocation.query.get(allocation_id)
    if not allocation:
        return jsonify({'error': 'Allocation not found'}), 404
    allocation.status = 'completed'
    allocation.completed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Allocation marked complete', 'status': allocation.status}), 200


@app.route('/api/regions/<region_id>/ledger', methods=['GET'])
def get_ledger(region_id):
    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404

    allocations = SICAllocation.query.filter_by(region_id=region.id).all()
    # Ledger shows decided contracts; bids still under review are fetched
    # separately via /pending-bids so they don't clutter the permanent ledger.
    contracts = Contract.query.filter_by(region_id=region.id).filter(
        Contract.status != 'bidding').all()

    return jsonify({
        'allocations': [{
            'id': str(a.id), 'amount': float(a.amount), 'project_type': a.project_type,
            'status': a.status, 'created_at': a.created_at.isoformat()
        } for a in allocations],
        'contracts': [{
            'id': str(c.id), 'contractor_id': c.contractor_id,
            'company_aedis_id': c.company_aedis_id, 'job_type': c.job_type,
            'sic_amount': float(c.sic_amount),
            'eligible': c.eligible, 'flag_reason': c.flag_reason,
            'status': c.status, 'progress': float(c.progress or 0), 'fraud_flag': c.fraud_flag
        } for c in contracts]
    })


@app.route('/api/regions/<region_id>/pending-bids', methods=['GET'])
def pending_bids(region_id):
    """Bids awaiting steward review (status still 'bidding')."""
    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404
    bids = Contract.query.filter_by(region_id=region.id, status='bidding').all()
    return jsonify({
        'bids': [{
            'contract_id': str(c.id), 'company': c.contractor_id,
            'aedis_id': c.company_aedis_id, 'job_type': c.job_type,
            'sic_amount': float(c.sic_amount),
            'eligible': c.eligible, 'flag_reason': c.flag_reason
        } for c in bids]
    })


# === CONTRACT ENDPOINTS ===

@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """The job types a steward can solicit bids for in this US slice."""
    return jsonify({
        'jobs': [{
            'key': key,
            'label': j['label'],
            'blurb': j['blurb']
        } for key, j in registry.JOB_TYPES.items()]
    })


@app.route('/api/regions/<region_id>/solicit', methods=['POST'])
def solicit_bids(region_id):
    """Open a job for bids. Returns a slate of bids from registered companies -
    a mix of eligible ones and ones AEDIS flags for an eligibility problem
    (wrong job type / wrong state / expired license). The steward reviews
    each and accepts or rejects it. Bids are persisted as 'bidding' contracts."""
    data = request.json or {}
    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404

    job_type = data.get('job_type')
    if job_type not in registry.JOB_TYPES:
        return jsonify({'error': f'Unknown job_type. Valid: {list(registry.JOB_TYPES)}'}), 400

    amount_check = validate_positive_amount(data.get('sic_amount'), 'sic_amount')
    if not amount_check['valid']:
        return jsonify({'error': amount_check['error']}), 400
    base_amount = amount_check['value']

    # Pick a handful of companies to bid. Shuffle so it varies each time, and
    # guarantee at least one flagged and one clean bid when possible so the
    # steward always has a real decision to make.
    pool = list(registry.COMPANIES)
    random.shuffle(pool)

    region_state = region.state or 'WA'
    today = date.today()
    eligible_pool, flagged_pool = [], []
    for company in pool:
        result = registry.check_eligibility(company, job_type, region_state, today)
        (eligible_pool if result['eligible'] else flagged_pool).append((company, result))

    chosen = []
    if eligible_pool:
        chosen.append(eligible_pool[0])
    if flagged_pool:
        chosen.append(flagged_pool[0])
    # fill up to 3-4 bids total from whatever's left
    leftovers = eligible_pool[1:] + flagged_pool[1:]
    random.shuffle(leftovers)
    chosen += leftovers[:2]
    random.shuffle(chosen)

    created = []
    for company, result in chosen:
        # vary the bid amount a little per company
        bid_amount = round(base_amount * random.uniform(0.85, 1.15), 2)
        flag_text = "; ".join(f['detail'] for f in result['flags']) if result['flags'] else None
        contract = Contract(
            region_id=region.id,
            contractor_id=company['name'],
            company_aedis_id=company['aedis_id'],
            job_type=job_type,
            eligible=result['eligible'],
            flag_reason=flag_text,
            sic_amount=bid_amount,
            status='bidding'
        )
        db.session.add(contract)
        created.append((contract, company, result))
    db.session.commit()

    return jsonify({
        'message': f'{len(created)} bids received for {registry.JOB_TYPES[job_type]["label"]}',
        'job_type': job_type,
        'bids': [{
            'contract_id': str(c.id),
            'company': company['name'],
            'aedis_id': company['aedis_id'],
            'home_state': company['home_state'],
            'sic_amount': float(c.sic_amount),
            'eligible': c.eligible,
            'flag_reason': c.flag_reason,
        } for (c, company, result) in created]
    }), 201


@app.route('/api/contracts/bid', methods=['POST'])
def submit_bid():
    """Legacy free-form bid (no licensing check). Kept so older flows/tests
    still work; the licensing-aware path is /api/regions/<id>/solicit."""
    data = request.json or {}
    region_id = data.get('region_id')
    contractor_id = data.get('contractor_id')

    amount_check = validate_positive_amount(data.get('sic_amount'), 'sic_amount')
    if not amount_check['valid']:
        return jsonify({'error': amount_check['error']}), 400
    if not region_id or not contractor_id:
        return jsonify({'error': 'region_id and contractor_id required'}), 400

    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404

    contract = Contract(
        region_id=region_id,
        contractor_id=contractor_id,
        sic_amount=amount_check['value'],
        material_volume=data.get('material_volume', 0),
        societal_utility_score=data.get('societal_utility_score', 0),
        eligible=True,
        status='bidding'
    )
    db.session.add(contract)
    db.session.commit()

    return jsonify({'message': 'Bid submitted', 'contract_id': str(contract.id)}), 201


@app.route('/api/contracts/<contract_id>/accept', methods=['POST'])
def accept_contract(contract_id):
    """Steward accepts a bid, moving it to 'active' so the tick loop builds it.
    Accepting a FLAGGED bid is allowed but recorded - the override and its
    consequences are where later gameplay (inspections, fraud) will hook in."""
    contract = Contract.query.get(contract_id)
    if not contract:
        return jsonify({'error': 'Contract not found'}), 404
    if contract.status != 'bidding':
        return jsonify({'error': f'Contract is {contract.status}, not biddable'}), 400

    contract.status = 'active'
    db.session.commit()
    return jsonify({
        'message': 'Contract accepted',
        'status': contract.status,
        'overrode_flag': (not contract.eligible)
    }), 200


@app.route('/api/contracts/<contract_id>/reject', methods=['POST'])
def reject_contract(contract_id):
    """Steward rejects a bid (e.g. because AEDIS flagged it)."""
    contract = Contract.query.get(contract_id)
    if not contract:
        return jsonify({'error': 'Contract not found'}), 404
    if contract.status != 'bidding':
        return jsonify({'error': f'Contract is {contract.status}, not rejectable'}), 400

    contract.status = 'rejected'
    db.session.commit()
    return jsonify({'message': 'Bid rejected', 'status': contract.status}), 200


# === AUDIT ENDPOINTS ===

@app.route('/api/audits/report', methods=['POST'])
def report_audit():
    data = request.json or {}
    contract_id = data.get('contract_id')
    auditor_id = data.get('auditor_id')
    finding = data.get('finding')
    ruling = data.get('ruling')

    valid_rulings = ['mistake', 'malice', 'false_accusation']
    if ruling not in valid_rulings:
        return jsonify({'error': f'Invalid ruling. Must be one of: {valid_rulings}'}), 400
    if not contract_id or not auditor_id or not finding:
        return jsonify({'error': 'Missing required fields'}), 400

    contract = Contract.query.get(contract_id)
    if not contract:
        return jsonify({'error': 'Contract not found'}), 404
    auditor = Player.query.get(auditor_id)
    if not auditor:
        return jsonify({'error': 'Auditor not found'}), 404

    audit = Audit(
        contract_id=contract.id, region_id=contract.region_id, auditor_id=auditor.id,
        finding=finding, ruling=ruling, penalty_amount=0.0
    )
    db.session.add(audit)
    db.session.commit()

    return jsonify({
        'message': 'Audit submitted - resolves automatically after 3 ticks',
        'audit_id': str(audit.id)
    }), 201


# === PATCH ENDPOINTS ===

@app.route('/api/patches/draft', methods=['POST'])
def draft_patch():
    data = request.json or {}
    region_id = data.get('region_id')
    issue_description = data.get('issue_description')
    if not region_id or not issue_description:
        return jsonify({'error': 'Missing region_id or issue_description'}), 400

    region = Region.query.get(region_id)
    if not region:
        return jsonify({'error': 'Region not found'}), 404

    mock_patch = f"// AI-Generated Patch for: {issue_description}\n// placeholder until AI Architect integration is wired up"

    patch = Patch(
        region_id=region.id, title=f"Auto-patch for {issue_description[:50]}",
        description=issue_description, gemini_generated_patch=mock_patch,
        sandbox_status='pending', status='draft'
    )
    db.session.add(patch)
    db.session.commit()

    return jsonify({
        'message': 'Patch drafted', 'patch_id': str(patch.id), 'patch_content': patch.gemini_generated_patch
    }), 201


@app.route('/api/patches/<patch_id>/vote', methods=['POST'])
def vote_patch(patch_id):
    data = request.json or {}
    player_id = data.get('player_id')
    vote_value = data.get('vote_value')
    if player_id is None or vote_value is None:
        return jsonify({'error': 'Missing player_id or vote_value'}), 400

    patch = Patch.query.get(patch_id)
    if not patch:
        return jsonify({'error': 'Patch not found'}), 404
    player = Player.query.get(player_id)
    if not player:
        return jsonify({'error': 'Player not found'}), 404
    if Vote.query.filter_by(patch_id=patch.id, player_id=player.id).first():
        return jsonify({'error': 'Player already voted on this patch'}), 400

    vote = Vote(patch_id=patch.id, player_id=player.id, vote_value=vote_value)
    db.session.add(vote)
    db.session.commit()

    total_votes = Vote.query.filter_by(patch_id=patch.id).count()
    yes_votes = Vote.query.filter_by(patch_id=patch.id, vote_value=True).count()
    patch.vote_ratio = (yes_votes / total_votes) * 100 if total_votes else 0

    if patch.vote_ratio >= 60 and total_votes >= 5:
        patch.status = 'approved'
    elif total_votes >= 5 and patch.vote_ratio < 60:
        patch.status = 'rejected'
    db.session.commit()

    return jsonify({
        'message': 'Vote recorded', 'patch_status': patch.status, 'vote_ratio': float(patch.vote_ratio)
    }), 201


# === SIMULATION ENDPOINTS ===

@app.route('/api/simulation/state', methods=['GET'])
def get_simulation_state():
    regions = Region.query.all()
    players = Player.query.all()

    total_sic = sum(float(r.sic_pool) for r in regions)
    total_population = sum(r.population for r in regions)
    avg_health = sum(float(r.health_metric) for r in regions) / len(regions) if regions else 0

    return jsonify({
        'total_sic': total_sic,
        'total_population': total_population,
        'avg_health_metric': round(avg_health, 2),
        'active_players': len([p for p in players if p.is_active]),
        'regions': [{
            'id': str(r.id), 'name': r.name, 'sic_pool': float(r.sic_pool),
            'population': r.population, 'health_metric': float(r.health_metric)
        } for r in regions]
    })


@app.route('/api/simulation/tick', methods=['POST'])
def advance_tick():
    data = request.json or {}
    speed = data.get('speed', 1)

    last_tick = SimulationTick.query.order_by(SimulationTick.tick_number.desc()).first()
    tick_number = (last_tick.tick_number + 1) if last_tick else 1
    db.session.add(SimulationTick(tick_number=tick_number, speed_multiplier=speed))

    # === PROCESS CONTRACTS ===
    active_contracts = Contract.query.filter_by(status='active').all()
    for contract in active_contracts:
        new_progress = min(100, float(contract.progress or 0) + (10 * speed))
        contract.progress = new_progress
        if new_progress >= 100:
            contract.status = 'completed'
            contract.completed_at = datetime.utcnow()
            region = Region.query.get(contract.region_id)
            if region:
                # cast to float before multiplying - sic_amount and sic_pool
                # are Decimal columns, and Python's decimal.Decimal cannot
                # be multiplied directly by a float (raises TypeError).
                region.sic_pool = float(region.sic_pool) + float(contract.sic_amount) * 0.10

    # === PROCESS AUDITS ===
    pending_audits = Audit.query.filter_by(resolved_at=None).all()
    for audit in pending_audits:
        audit.tick_counter = (audit.tick_counter or 0) + speed
        if audit.tick_counter >= 3:
            audit.resolved_at = datetime.utcnow()
            contract = Contract.query.get(audit.contract_id)
            if audit.ruling == 'malice' and contract:
                contract.status = 'fraud'
                contract.fraud_flag = True
                auditor = Player.query.get(audit.auditor_id)
                if auditor:
                    auditor.reputation_score += 10
                region = Region.query.get(audit.region_id)
                if region:
                    region.sic_pool = float(region.sic_pool) + 1000
            elif audit.ruling == 'mistake' and contract:
                contract.status = 'frozen'
                penalty = float(contract.sic_amount) * 0.10
                contract.sic_amount = float(contract.sic_amount) - penalty
                audit.penalty_amount = penalty
            elif audit.ruling == 'false_accusation':
                auditor = Player.query.get(audit.auditor_id)
                if auditor:
                    auditor.reputation_score -= 15

    # === UPDATE METRICS ===
    regions = Region.query.all()
    for region in regions:
        completed_clinics = SICAllocation.query.filter_by(
            region_id=region.id, project_type='clinic', status='completed').count()
        if completed_clinics:
            region.health_metric = min(100, float(region.health_metric) + 0.5 * speed * completed_clinics)

        completed_projects = SICAllocation.query.filter_by(
            region_id=region.id, status='completed').count()
        if completed_projects:
            region.sic_pool = float(region.sic_pool) + completed_projects * 50 * speed

        if float(region.health_metric) > 80:
            region.population = min(100000, int(region.population + 10 * speed))

    # === CHECK CRISIS ===
    triggered_crisis = None
    if random.random() < (0.03 * speed):
        triggered_crisis = random.choice(['famine', 'blackout', 'corruption_wave'])
        for region in regions:
            if triggered_crisis == 'famine':
                region.population = max(1000, region.population - int(region.population * 0.05))
                region.health_metric = max(20, float(region.health_metric) - 5)
            elif triggered_crisis == 'blackout':
                region.sic_pool = max(0, float(region.sic_pool) - 1000 * speed)
                region.health_metric = max(30, float(region.health_metric) - 3)
            elif triggered_crisis == 'corruption_wave':
                flagged = Contract.query.filter_by(region_id=region.id, status='active').limit(3 * speed).all()
                for c in flagged:
                    c.fraud_flag = True
                    c.status = 'fraud'

    db.session.commit()

    return jsonify({
        'message': 'Simulation advanced',
        'tick_number': tick_number,
        'speed': speed,
        'contracts_processed': len(active_contracts),
        'audits_checked': len(pending_audits),
        'crisis': triggered_crisis
    }), 200


# === PUBLIC TRANSPARENCY PORTAL ENDPOINTS ===
# These serve the seeded demo world (aedis_public_world). They are read-only
# and independent of the player's region - this is the "anyone can log in and
# watch" view, navigable by country -> state -> city.

def _jobs_for_state(state_code):
    """All jobs for a US state: hand-authored seed jobs + generated filler.
    Hand-authored jobs (with the real scams) take priority and appear first."""
    seeded = [j for j in world.JOBS if j['state'] == state_code]
    generated = gen.generate_state_jobs(state_code) if state_code in gen.STATES else []
    return seeded + generated


def _jobs_for_region(country_code, region_code):
    """Jobs for a region in any drill-down country. US states keep their
    hand-authored seed jobs; other countries (China) use pure generated fill."""
    if country_code == 'US':
        return _jobs_for_state(region_code)
    cfg = gen.COUNTRY_REGIONS.get(country_code)
    if not cfg or region_code not in cfg['regions']:
        return []
    return gen.generate_region_jobs(region_code, cfg['regions'])


def _all_jobs():
    out = []
    for code in gen.STATES:
        out.extend(_jobs_for_state(code))
    return out


def _job_brief(j):
    return {
        'id': j['id'], 'title': j['title'], 'category': j['category'],
        'company': j['company'], 'city': j['city'], 'state': j['state'],
        'budget': j['budget'], 'status': j['status'],
        'claimed_pct': j['claimed_pct'], 'verified_pct': j['verified_pct'],
        'flag_reason': j.get('flag_reason'), 'flag_severity': j.get('flag_severity'),
    }


@app.route('/api/portal/geo', methods=['GET'])
def portal_geo():
    """The geography tree the portal navigates - now all 50 states + DC."""
    states = []
    for code, (name, city) in sorted(gen.STATES.items(), key=lambda kv: kv[1][0]):
        states.append({'state': code, 'name': name, 'cities': [city]})
    return jsonify({'country': world.COUNTRY, 'states': states})


@app.route('/api/portal/ledger', methods=['GET'])
def portal_ledger():
    """Jobs for a tier. Query params: scope=country|state|city, value=<state code or city>."""
    scope = request.args.get('scope', 'country')
    value = request.args.get('value', '')
    if scope not in ('country', 'state', 'city'):
        return jsonify({'error': "scope must be country, state, or city"}), 400

    if scope == 'country':
        jobs = _all_jobs()
        label = world.COUNTRY
    elif scope == 'state':
        jobs = _jobs_for_state(value)
        label = gen.STATES.get(value, (value,))[0]
    else:  # city
        jobs = [j for j in _all_jobs() if j['city'] == value]
        label = value

    return jsonify({
        'scope': scope, 'value': label,
        'summary': world.summarize(jobs),
        'jobs': [_job_brief(j) for j in jobs]
    })


@app.route('/api/portal/job/<job_id>', methods=['GET'])
def portal_job(job_id):
    """Full public detail for one job. Checks hand-authored jobs first, then
    regenerates the owning region's filler to find a generated job."""
    for j in world.JOBS:
        if j['id'] == job_id:
            return jsonify(world.public_job_view(j))
    parts = job_id.split('-')
    # US generated ids: "WA-GEN-0003" -> region code is parts[0]
    if len(parts) >= 2 and parts[0] in gen.STATES:
        for j in gen.generate_state_jobs(parts[0]):
            if j['id'] == job_id:
                return jsonify(world.public_job_view(j))
    # Other countries: ids like "IN-MH-GEN-0003" -> region code is "IN-MH"
    if len(parts) >= 3:
        region_code = parts[0] + '-' + parts[1]
        ccode, rmap = gen.region_map_for_code(region_code)
        if rmap is not None:
            for j in gen.generate_region_jobs(region_code, rmap):
                if j['id'] == job_id:
                    return jsonify(world.public_job_view(j))
    return jsonify({'error': 'Job not found'}), 404


@app.route('/api/portal/world', methods=['GET'])
def portal_world():
    """The global view: every country. ALL countries are clickable now - built
    ones drill into real data, the rest open to a contributor template page."""
    built = set(gen.COUNTRY_REGIONS.keys())
    countries = sorted(gen.COUNTRIES, key=lambda c: -c['projects'])
    return jsonify({
        'countries': [dict(c, clickable=True, built=(c['code'] in built))
                      for c in countries],
        'totals': {
            'countries': len(countries),
            'projects': sum(c['projects'] for c in countries),
            'flagged': sum(c['flagged'] for c in countries),
            'funds': sum(c['funds'] for c in countries),
        }
    })


@app.route('/api/portal/country/<code>', methods=['GET'])
def portal_country(code):
    """Country summary + region list. Built-out countries (US, CN, IN, ...)
    return real generated data. Countries without a built region map return a
    'template' response so the UI shows a contributor placeholder page."""
    code = code.upper()
    cfg = gen.COUNTRY_REGIONS.get(code)
    headline = next((c for c in gen.COUNTRIES if c['code'] == code), None)

    if not cfg:
        # Not built out yet - return a template marker for contributors to fill.
        if headline is None:
            return jsonify({'error': 'Unknown country'}), 404
        return jsonify({
            'code': code, 'name': headline['name'], 'built': False,
            'template': True, 'headline': headline,
            'message': 'This country has not been built out yet. '
                       'It is a template for contributors to populate.',
        })

    # roll-up summary across all the country's regions
    all_country_jobs = []
    regions = []
    for rcode, (rname, rcity) in cfg['regions'].items():
        rjobs = _jobs_for_region(code, rcode)
        all_country_jobs.extend(rjobs)
        s = world.summarize(rjobs)
        regions.append({'code': rcode, 'name': rname, 'city': rcity,
                        'job_count': s['job_count'], 'flagged': s['flagged']})
    regions.sort(key=lambda r: r['name'])

    return jsonify({
        'code': code, 'name': cfg['name'], 'region_label': cfg['region_label'],
        'built': True, 'template': False,
        'headline': headline,
        'summary': world.summarize(all_country_jobs),
        'regions': regions,
    })


@app.route('/api/portal/country/<code>/region/<region_code>', methods=['GET'])
def portal_country_region(code, region_code):
    """Ledger for one region within a drill-down country."""
    code = code.upper()
    cfg = gen.COUNTRY_REGIONS.get(code)
    if not cfg or region_code not in cfg['regions']:
        return jsonify({'error': 'Unknown country/region'}), 404
    jobs = _jobs_for_region(code, region_code)
    rname = cfg['regions'][region_code][0]
    return jsonify({
        'country': cfg['name'], 'region': rname, 'region_code': region_code,
        'summary': world.summarize(jobs),
        'jobs': [_job_brief(j) for j in jobs]
    })


@app.route('/api/portal/cases', methods=['GET'])
def portal_cases():
    """Flagged cases and banned companies. Reflects the corrected model:
    licensing problems are caught at BIDDING, so post-award flags are rare and
    mostly minor (resolved or under review). Only SERIOUS, confirmed fraud
    leads to a ban."""
    flagged = [j for j in _all_jobs() if j['status'] == 'flagged']
    serious = [j for j in flagged if j.get('flag_severity') == 'serious']
    minor = [j for j in flagged if j.get('flag_severity') != 'serious']

    # Banned companies come only from serious, confirmed cases - and only a
    # subset of those (most serious flags are still 'under inspection', not yet
    # a confirmed ban). This keeps bans appropriately rare.
    banned = []
    seen = set()
    for j in serious:
        if j['company'] not in seen and len(banned) < 6:
            seen.add(j['company'])
            banned.append({
                'company': j['company'], 'aedis_id': j['aedis_id'],
                'state': j['state'],
                'reason': j.get('flag_reason') or 'Confirmed claim/verification fraud',
            })

    return jsonify({
        'flagged_count': len(flagged),
        'serious_count': len(serious),
        'minor_count': len(minor),
        'cases': [_job_brief(j) for j in flagged[:60]],
        'banned': banned,
    })


@app.route('/api/reserve/<code>', methods=['GET'])
def reserve_country(code):
    """Central-bank credit view for a country (needs index, allocation, draws)."""
    view = reserve.country_view(code.upper())
    if not view:
        return jsonify({'error': 'Country not in reserve demo set'}), 404
    view['draw_ledger'] = reserve.draw_ledger(code.upper())
    return jsonify(view)


@app.route('/api/reserve', methods=['GET'])
def reserve_list():
    """Which countries the reserve demo can show."""
    return jsonify({'countries': [
        {'code': k, 'name': v['name'], 'central_bank': v['central_bank']}
        for k, v in reserve.COUNTRIES.items()
    ]})


@app.route('/api/findwork/states', methods=['GET'])
def findwork_states():
    """States a contractor can browse for open work."""
    return jsonify({'states': [
        {'code': code, 'name': name}
        for code, (name, city) in sorted(gen.STATES.items(), key=lambda kv: kv[1][0])
    ]})


@app.route('/api/findwork/<state_code>', methods=['GET'])
def findwork_state(state_code):
    """Open-for-bid public jobs in a state, with license requirements."""
    state_code = state_code.upper()
    if state_code not in gen.STATES:
        return jsonify({'error': 'Unknown state'}), 404
    opps = gen.generate_open_opportunities(state_code)
    return jsonify({
        'state': state_code,
        'state_name': gen.STATES[state_code][0],
        'count': len(opps),
        'opportunities': opps,
    })


@app.route('/api/medical/bills', methods=['GET'])
def medical_bills():
    """The PATIENT'S OWN private itemized bills (the patient portal view)."""
    bills = medical.sample_bills()
    return jsonify({'bills': [medical.public_bill_view(b) for b in bills]})


@app.route('/api/medical/public', methods=['GET'])
def medical_public():
    """The PUBLIC ledger view: de-identified. Money and verification status are
    public; clinical detail and patient identity are not."""
    return jsonify({'providers': medical.provider_public_summary()})


@app.route('/api/medical/verify', methods=['POST'])
def medical_verify():
    """Record a patient's confirm/dispute on a bill line. A DISPUTE requires
    explicit consent to escalate that one line to AEDIS review - the patient
    authorizes access to that single charge, nothing else."""
    data = request.get_json(force=True) or {}
    bill_id = data.get('bill_id')
    line_id = data.get('line_id')
    decision = data.get('decision')  # 'confirm' or 'dispute'
    consent = bool(data.get('consent', False))
    if decision not in ('confirm', 'dispute'):
        return jsonify({'error': "decision must be 'confirm' or 'dispute'"}), 400

    bills = {b['id']: b for b in medical.sample_bills()}
    bill = bills.get(bill_id)
    if not bill:
        return jsonify({'error': 'Unknown bill'}), 404

    # A dispute escalates a private record, so it requires explicit consent.
    if decision == 'dispute' and not consent:
        return jsonify({
            'needs_consent': True,
            'consent_prompt': ("Disputing this line authorizes AEDIS to access this "
                               "one charge's record for review. Your other medical "
                               "details stay private. Authorize review of this line?")
        }), 200

    padded_line = medical.expected_dispute_line(bill)
    was_padded = (line_id == padded_line)

    result = {
        'bill_id': bill_id, 'line_id': line_id, 'decision': decision,
        'status': 'confirmed' if decision == 'confirm' else 'disputed',
    }
    if decision == 'dispute':
        result['flagged_for_review'] = True
        result['consent_recorded'] = True
        result['note'] = ("Dispute recorded with your consent. Only this line is "
                           "shared with an auditor; payment for it pauses pending "
                           "verification.")
        result['confirmed_padding'] = was_padded
    return jsonify(result)


# =============================================================================
# REGISTRATION SYSTEM
# =============================================================================
# Real company / facility / individual-professional registration. Separate
# from the simulation API above on purpose - this is the actual intake
# software described in the AEDIS pivot, not a demo mechanic. Thin routes
# here; all real logic lives in aedis_registration.py (company_registration)
# and the form schema in aedis_registration_schemas.py, matching the existing
# phase0/training delegation pattern in this file.

UPLOAD_DIR = os.path.join(app.instance_path, 'uploads')


def _ensure_upload_dir():
    os.makedirs(UPLOAD_DIR, exist_ok=True)


# =============================================================================
# AUTHENTICATION
# =============================================================================

@app.route('/account')
def account_page():
    return send_from_directory(app.static_folder, 'account.html')


@app.route('/api/auth/register', methods=['POST'])
def auth_register():
    data = request.json or {}
    try:
        account = auth.create_account(
            email=data.get('email'),
            password=data.get('password'),
            full_name=data.get('full_name'),
            account_type='registrant',
        )
        # Auto-login on successful registration
        auth.login(data['email'], data['password'])
        # Link any pending draft applications the user may have started
        # as a guest (identified by a claim_token in localStorage)
        if data.get('claim_token'):
            auth.link_draft_to_account(data['claim_token'], str(account.id))
        return jsonify(account.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    data = request.json or {}
    try:
        account = auth.login(data.get('email', ''), data.get('password', ''))
        if data.get('claim_token'):
            auth.link_draft_to_account(data['claim_token'], str(account.id))
        return jsonify(account.to_dict())
    except ValueError as e:
        return jsonify({'error': str(e)}), 401


@app.route('/api/auth/logout', methods=['POST'])
def auth_logout():
    auth.logout()
    return jsonify({'ok': True})


@app.route('/api/auth/me', methods=['GET'])
def auth_me():
    account = auth.current_account()
    if not account:
        return jsonify({'authenticated': False}), 401
    return jsonify({'authenticated': True, 'account': account.to_dict()})


@app.route('/api/auth/dashboard', methods=['GET'])
def auth_dashboard():
    account = auth.current_account()
    if not account:
        return jsonify({'error': 'Login required.'}), 401
    try:
        return jsonify(auth.account_dashboard(str(account.id)))
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/auth/change-password', methods=['POST'])
def auth_change_password():
    account = auth.current_account()
    if not account:
        return jsonify({'error': 'Login required.'}), 401
    data = request.json or {}
    try:
        auth.change_password(str(account.id), data.get('current_password', ''), data.get('new_password', ''))
        return jsonify({'ok': True})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/auth/verify/<token>', methods=['GET'])
def auth_verify_email(token):
    try:
        account = auth.verify_email_token(token)
        return jsonify({'ok': True, 'message': f'Email verified for {account.email}.', 'email': account.email})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/register/sectors', methods=['GET'])
def register_sectors():
    return jsonify(company_registration.list_sectors_view())


@app.route('/api/register/schema/<sector>/<org_type>', methods=['GET'])
def register_schema(sector, org_type):
    try:
        return jsonify(company_registration.get_schema_view(sector, org_type))
    except ValueError as e:
        return jsonify({'error': str(e)}), 404


@app.route('/api/register/start', methods=['POST'])
def register_start():
    data = request.json or {}
    try:
        return jsonify(company_registration.start_application(data)), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/register/<record_id>', methods=['GET'])
def register_get(record_id):
    is_individual = request.args.get('individual', 'false').lower() == 'true'
    claim_token = request.args.get('claim_token')
    try:
        return jsonify(company_registration.get_application(record_id, is_individual, claim_token))
    except ValueError as e:
        return jsonify({'error': str(e)}), 404


@app.route('/api/register/<record_id>/section', methods=['POST'])
def register_save_section(record_id):
    data = request.json or {}
    is_individual = bool(data.get('is_individual', False))
    claim_token = data.get('claim_token')
    section_data = data.get('form_data', {})
    roster = data.get('roster')
    try:
        return jsonify(company_registration.save_section(
            record_id, is_individual, claim_token, section_data, roster
        ))
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/register/<record_id>/document', methods=['POST'])
def register_upload_document(record_id):
    is_individual = request.form.get('individual', 'false').lower() == 'true'
    claim_token = request.form.get('claim_token')
    document_type = request.form.get('document_type')
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400
    if not document_type:
        return jsonify({'error': 'document_type is required'}), 400

    _ensure_upload_dir()
    safe_name = secure_filename(file.filename)
    stored_name = f"{record_id}_{document_type}_{int(datetime.utcnow().timestamp())}_{safe_name}"
    stored_path = os.path.join(UPLOAD_DIR, stored_name)
    file.save(stored_path)

    try:
        return jsonify(company_registration.upload_credential(
            record_id, is_individual, claim_token, document_type, safe_name, stored_path
        )), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/register/<record_id>/submit', methods=['POST'])
def register_submit(record_id):
    data = request.json or {}
    is_individual = bool(data.get('is_individual', False))
    claim_token = data.get('claim_token')
    try:
        return jsonify(company_registration.submit_application(record_id, is_individual, claim_token))
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/admin')
def admin_page():
    return send_from_directory(app.static_folder, 'admin.html')


@app.route('/api/register/admin/queue', methods=['GET'])
def register_admin_queue():
    # Reviewer or admin only - the queue exposes unapproved applications,
    # contact details, and reviewer flags that are not public information.
    acct = auth.current_account()
    if not acct:
        return jsonify({'error': 'Login required.'}), 401
    if acct.account_type not in ('reviewer', 'admin'):
        return jsonify({'error': 'Reviewer or admin access required.'}), 403
    status_filter = request.args.get('status')
    return jsonify(company_registration.admin_queue(status_filter))


@app.route('/api/register/admin/<record_id>/decide', methods=['POST'])
def register_admin_decide(record_id):
    # Role-gated by action: reviewers can request documents (a hold, not a
    # verdict); only admins can approve, suspend, or reactivate - approval
    # issues a permanent AEDIS ID, which is the system's highest-stakes act.
    acct = auth.current_account()
    if not acct:
        return jsonify({'error': 'Login required.'}), 401
    if acct.account_type not in ('reviewer', 'admin'):
        return jsonify({'error': 'Reviewer or admin access required.'}), 403

    data = request.json or {}
    action = data.get('action')
    if action != 'request_documents' and acct.account_type != 'admin':
        return jsonify({'error': 'Only admin accounts can approve, suspend, or reactivate.'}), 403

    is_individual = bool(data.get('is_individual', False))
    note = data.get('note')
    # Attribute the decision in the audit trail
    attributed_note = f"{note} — {acct.full_name}" if note else f"By {acct.full_name}"
    try:
        return jsonify(company_registration.admin_decide(record_id, is_individual, action, attributed_note))
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/register/directory', methods=['GET'])
def register_directory():
    sector = request.args.get('sector')
    country = request.args.get('country')
    region = request.args.get('region')
    return jsonify({'organizations': company_registration.public_directory(sector, country, region)})


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
