"""Drive the EXACT API sequence the dashboard JS makes, via the test client.
Validates the front-end/back-end contract: same paths, JSON keys, methods
the browser will use."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///dashboard_contract.db'
if os.path.exists('dashboard_contract.db'):
    os.remove('dashboard_contract.db')
from app import app, db
with app.app_context():
    db.create_all()
c = app.test_client()


def show(label, resp):
    print(f"[{resp.status_code}] {label}: {resp.get_json()}")
    assert resp.status_code < 400, f"FAILED: {label}"
    return resp.get_json()


# 0. Does / serve the dashboard HTML?
r = c.get('/')
assert r.status_code == 200 and b'AEDIS' in r.data, "dashboard HTML not served at /"
print(f"[200] GET / serves dashboard ({len(r.data)} bytes of HTML)")

# 1-2. Found region (two-step setup)
p = show("create player", c.post('/api/players/create', json={'username': 'browsertest'}))
reg = show("create region", c.post('/api/regions/create', json={'player_id': p['player_id'], 'name': 'Cascadia'}))
pid, rid = p['player_id'], reg['region_id']

# 3. refreshAll -> GET region + GET ledger
show("get region", c.get(f'/api/regions/{rid}'))
show("get ledger", c.get(f'/api/regions/{rid}/ledger'))

# 4. allocate
show("allocate clinic", c.post(f'/api/regions/{rid}/allocate', json={'amount': 500, 'project_type': 'clinic'}))

# 4b. NEW licensing flow the dashboard uses: list jobs -> solicit -> pending-bids -> decide
jobs = show("list jobs", c.get('/api/jobs'))
assert len(jobs['jobs']) == 4
solicit = show("solicit road bids", c.post(f'/api/regions/{rid}/solicit', json={'job_type': 'road', 'sic_amount': 2000}))
assert len(solicit['bids']) >= 1
pend = show("pending bids", c.get(f'/api/regions/{rid}/pending-bids'))
assert len(pend['bids']) == len(solicit['bids'])
# decide every bid: accept eligible, reject flagged
for b in pend['bids']:
    if b['eligible']:
        show(f"accept {b['company']}", c.post(f"/api/contracts/{b['contract_id']}/accept"))
    else:
        show(f"reject {b['company']}", c.post(f"/api/contracts/{b['contract_id']}/reject"))

# 5-6. legacy bid + accept (kept working)
bid = show("submit legacy bid", c.post('/api/contracts/bid', json={'region_id': rid, 'contractor_id': 'Helix Build Co.', 'sic_amount': 2000}))
cid = bid['contract_id']
show("accept contract", c.post(f'/api/contracts/{cid}/accept'))

# 7. audit (malice -> whistleblower bonus + fraud flag)
show("file audit", c.post('/api/audits/report', json={'contract_id': cid, 'auditor_id': pid, 'finding': 'Invoice mismatch', 'ruling': 'malice'}))

# 8. tick x3 to resolve the audit
for i in range(3):
    show(f"tick {i+1}", c.post('/api/simulation/tick', json={'speed': 1}))

# 9. verify malice ruling flagged the audited contract as fraud
ledger = c.get(f'/api/regions/{rid}/ledger').get_json()
contract = [ct for ct in ledger['contracts'] if ct['id'] == cid][0]
print(f"\nAudited contract final status: {contract['status']} (fraud_flag={contract['fraud_flag']})")
assert contract['status'] == 'fraud', "malice audit should have flagged contract as fraud"
print("\nFull dashboard API contract verified end-to-end.")
