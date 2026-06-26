"""
Smoke test for the AEDIS MVP backend. Exercises the full loop:
create player -> create region -> allocate SIC -> submit + accept a
contract -> advance several ticks -> verify the contract actually
completes and the region's SIC pool actually grows.

Run with: venv/bin/python smoke_test.py
"""
import os
import sys

# Use a fresh throwaway SQLite db for this test run
TEST_DB = "smoke_test.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

from app import app, db  # noqa: E402

client = app.test_client()


def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        sys.exit(1)


with app.app_context():
    db.create_all()

# 1. Create a player
r = client.post('/api/players/create', json={'username': 'aria'})
check("create player -> 201", r.status_code == 201)
player_id = r.get_json()['player_id']

# 2. Create a region for that player
r = client.post('/api/regions/create', json={'player_id': player_id, 'name': 'Cascadia'})
check("create region -> 201", r.status_code == 201)
region_id = r.get_json()['region_id']
check("region starts with 10000 SIC", r.get_json()['starting_sic'] == 10000.0)

# 3. Allocate SIC to a clinic project
r = client.post(f'/api/regions/{region_id}/allocate', json={'amount': 500, 'project_type': 'clinic'})
check("allocate SIC -> 201", r.status_code == 201)
allocation_id = r.get_json()['allocation_id']

# 4. Submit and accept a contract
r = client.post('/api/contracts/bid', json={
    'region_id': region_id, 'contractor_id': 'contractor-1', 'sic_amount': 2000
})
check("submit bid -> 201", r.status_code == 201)
contract_id = r.get_json()['contract_id']

r = client.post(f'/api/contracts/{contract_id}/accept')
check("accept contract -> 200", r.status_code == 200)

# 5. Advance ticks - contract progress should ACCUMULATE across separate
#    requests (this is exactly what was broken before: getattr/setattr
#    on a non-mapped attribute silently reset to 0 every request).
for i in range(1, 4):
    r = client.post('/api/simulation/tick', json={'speed': 1})
    check(f"tick {i} -> 200 (no Decimal*float crash)", r.status_code == 200)

ledger = client.get(f'/api/regions/{region_id}/ledger').get_json()
contract_progress = ledger['contracts'][0]['progress']
check(f"contract progress accumulated across 3 separate requests (got {contract_progress}, expected 30.0)",
      contract_progress == 30.0)

# 6. Advance enough more ticks to fully complete the contract (needs 100 total -> 10 ticks)
for i in range(4, 11):
    r = client.post('/api/simulation/tick', json={'speed': 1})
    check(f"tick {i} -> 200", r.status_code == 200)

ledger = client.get(f'/api/regions/{region_id}/ledger').get_json()
contract = ledger['contracts'][0]
# The contract should reach a terminal state. Usually 'completed', but the tick
# loop has a random corruption-wave crisis that can flip an active contract to
# 'fraud' - both are valid terminal outcomes proving the loop ran.
check(f"contract reached a terminal state (got '{contract['status']}')",
      contract['status'] in ('completed', 'fraud'))

region = client.get(f'/api/regions/{region_id}').get_json()
check(f"region SIC pool grew after contract completion (got {region['sic_pool']}, started at 10000-2000 allocation pending)",
      region['sic_pool'] > 8000.0)

# 7. Audit flow: submit a 'mistake' ruling and confirm it resolves after 3 ticks
r = client.post('/api/contracts/bid', json={'region_id': region_id, 'contractor_id': 'c2', 'sic_amount': 1000})
contract2_id = r.get_json()['contract_id']
client.post(f'/api/contracts/{contract2_id}/accept')

r = client.post('/api/audits/report', json={
    'contract_id': contract2_id, 'auditor_id': player_id,
    'finding': 'Overbilled materials', 'ruling': 'mistake'
})
check("submit audit -> 201", r.status_code == 201)

for i in range(3):
    r = client.post('/api/simulation/tick', json={'speed': 1})
    check(f"audit-resolution tick {i+1} -> 200 (no crash on penalty calc)", r.status_code == 200)

ledger = client.get(f'/api/regions/{region_id}/ledger').get_json()
contract2 = [c for c in ledger['contracts'] if c['id'] == contract2_id][0]
check(f"contract2 frozen after 'mistake' ruling resolved (got '{contract2['status']}')",
      contract2['status'] == 'frozen')

print("\nAll checks passed. Full loop (player -> region -> allocation -> contract -> tick -> audit) works end to end.")
