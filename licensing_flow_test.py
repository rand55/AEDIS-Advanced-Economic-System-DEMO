"""Integration test for the licensing-aware bid flow."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///licensing_flow.db'
if os.path.exists('licensing_flow.db'):
    os.remove('licensing_flow.db')
from app import app, db
with app.app_context():
    db.create_all()
c = app.test_client()


def ok(label, resp, code=None):
    j = resp.get_json()
    passed = resp.status_code < 400
    if code:
        passed = passed and resp.status_code == code
    print(f"[{'PASS' if passed else 'FAIL'}] {label}: {resp.status_code}")
    assert passed, j
    return j


# Setup
p = ok("create player", c.post('/api/players/create', json={'username': 'steward1'}))
reg = ok("create WA region", c.post('/api/regions/create',
         json={'player_id': p['player_id'], 'name': 'Cascadia', 'state': 'WA'}))
rid = reg['region_id']
assert reg['state'] == 'WA'

# Job list
jobs = ok("list jobs", c.get('/api/jobs'))
assert len(jobs['jobs']) == 4, jobs
print("    job types:", [j['key'] for j in jobs['jobs']])

# Solicit clinic bids repeatedly until we get at least one eligible and one
# flagged in the same slate (shuffle means it varies; the endpoint tries to
# guarantee both when the pool allows).
got_flagged = got_clean = False
for attempt in range(10):
    res = ok(f"solicit clinic bids (attempt {attempt+1})",
             c.post(f'/api/regions/{rid}/solicit', json={'job_type': 'clinic', 'sic_amount': 2000}), 201)
    flagged = [b for b in res['bids'] if not b['eligible']]
    clean = [b for b in res['bids'] if b['eligible']]
    if flagged:
        got_flagged = True
        print("    flagged bid reason:", flagged[0]['flag_reason'])
    if clean:
        got_clean = True
    # clean up bids between attempts except the last so pending tray is known
    if attempt < 9 and not (flagged and clean):
        for b in res['bids']:
            c.post(f"/api/contracts/{b['contract_id']}/reject")
    if flagged and clean:
        break

print(f"[{'PASS' if got_flagged else 'FAIL'}] at least one flagged bid seen across attempts")
print(f"[{'PASS' if got_clean else 'FAIL'}] at least one clean bid seen across attempts")
assert got_flagged and got_clean

# Pending bids endpoint should list the current slate
pend = ok("get pending bids", c.get(f'/api/regions/{rid}/pending-bids'))
assert len(pend['bids']) >= 1

# Reject every flagged bid, accept one clean bid
clean_accepted = None
for b in pend['bids']:
    if b['eligible'] and clean_accepted is None:
        r = ok(f"accept clean bid ({b['company']})", c.post(f"/api/contracts/{b['contract_id']}/accept"))
        assert r['overrode_flag'] is False
        clean_accepted = b['contract_id']
    else:
        r = ok(f"reject bid ({b['company']})", c.post(f"/api/contracts/{b['contract_id']}/reject"))
        assert r['status'] == 'rejected'

assert clean_accepted, "should have accepted one clean bid"

# Verify: ledger shows the accepted contract (active), not the rejected/bidding ones
ledger = ok("get ledger", c.get(f'/api/regions/{rid}/ledger'))
statuses = [c_['status'] for c_ in ledger['contracts']]
print("    ledger contract statuses:", statuses)
assert 'bidding' not in statuses, "bidding contracts should not appear in ledger"
assert any(s == 'active' for s in statuses), "accepted contract should be active"

# Tick until the accepted contract completes (robust to the random crisis
# in the tick loop and to per-bid amount variance). Stop early once done.
accepted = None
for i in range(30):
    c.post('/api/simulation/tick', json={'speed': 1})
    ledger = c.get(f'/api/regions/{rid}/ledger').get_json()
    accepted = [c_ for c_ in ledger['contracts'] if c_['id'] == clean_accepted][0]
    if accepted['status'] in ('completed', 'fraud'):
        break
print(f"    accepted contract final status after {i+1} ticks: {accepted['status']}")
# It should reach 'completed' unless a random corruption_wave crisis flagged it
# as fraud first - both are valid terminal states proving the tick loop ran.
assert accepted['status'] in ('completed', 'fraud'), accepted['status']
print(f"[PASS] accepted contract reached a terminal state ({accepted['status']})")

# Test override path: solicit, accept a FLAGGED bid, confirm overrode_flag True
res = c.post(f'/api/regions/{rid}/solicit', json={'job_type': 'medical_research', 'sic_amount': 1500}).get_json()
flagged = [b for b in res['bids'] if not b['eligible']]
if flagged:
    r = ok("override-accept a flagged bid", c.post(f"/api/contracts/{flagged[0]['contract_id']}/accept"))
    assert r['overrode_flag'] is True
    print("    override correctly recorded")

print("\nLicensing bid flow verified end-to-end.")
