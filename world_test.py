"""Test the 50-state portal expansion: geo, per-state ledgers, world, cases."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///world_test.db'
if os.path.exists('world_test.db'):
    os.remove('world_test.db')
from app import app, db
import aedis_world_gen as gen
with app.app_context():
    db.create_all()
c = app.test_client()


def ok(label, resp):
    passed = resp.status_code < 400
    print(f"[{'PASS' if passed else 'FAIL'}] {label}: {resp.status_code}")
    assert passed, resp.get_json()
    return resp.get_json()


# Geo lists all 51 (50 states + DC)
geo = ok("geo lists all states", c.get('/api/portal/geo'))
assert len(geo['states']) == 51, f"expected 51, got {len(geo['states'])}"
print(f"    {len(geo['states'])} states/territories listed")

# Determinism: same state generates same job count twice
a = gen.generate_state_jobs('TX')
b = gen.generate_state_jobs('TX')
assert [j['id'] for j in a] == [j['id'] for j in b], "generation not deterministic!"
print(f"    TX generates {len(a)} jobs deterministically")

# Every state ledger is populated and in the 15-40 (+seeded) range
empty = []
for s in geo['states']:
    led = c.get(f"/api/portal/ledger?scope=state&value={s['state']}").get_json()
    n = led['summary']['job_count']
    if n == 0:
        empty.append(s['state'])
    assert 15 <= n <= 60, f"{s['state']} has {n} jobs (out of expected range)"
assert not empty, f"empty states: {empty}"
print(f"[PASS] all 51 state ledgers populated (15-60 jobs each)")

# WA still has its hand-authored seed jobs (the real scams) first
wa = c.get('/api/portal/ledger?scope=state&value=WA').get_json()
wa_ids = [j['id'] for j in wa['jobs']]
assert 'WA-SEA-0001' in wa_ids, "hand-authored WA jobs missing"
assert 'OR-PDX-0008' not in wa_ids, "OR job leaked into WA"
print(f"    WA ledger includes seeded jobs ({wa['summary']['job_count']} total)")

# Country roll-up is big (all states combined)
country = ok("country ledger", c.get('/api/portal/ledger?scope=country'))
print(f"    country total: {country['summary']['job_count']} jobs, "
      f"{country['summary']['flagged']} flagged")
assert country['summary']['job_count'] > 750, "country total unexpectedly small"

# Generated job detail is recoverable
sample_id = [j['id'] for j in wa['jobs'] if 'GEN' in j['id']][0]
detail = ok(f"generated job detail ({sample_id})", c.get(f'/api/portal/job/{sample_id}'))
assert detail['id'] == sample_id
assert 'is_scam' not in detail, "is_scam leaked!"

# World view
worldv = ok("world view", c.get('/api/portal/world'))
assert len(worldv['countries']) >= 10
assert worldv['totals']['countries'] == len(worldv['countries'])
print(f"    world: {worldv['totals']['countries']} countries, "
      f"{worldv['totals']['projects']:,} projects")
# sorted by projects desc (the display order; high pop x gap on top)
projects = [c_['projects'] for c_ in worldv['countries']]
assert projects == sorted(projects, reverse=True), "world not sorted by projects"

# Cases view
cases = ok("cases view", c.get('/api/portal/cases'))
assert cases['flagged_count'] > 0
assert len(cases['banned']) > 0
print(f"    {cases['flagged_count']} flagged cases, {len(cases['banned'])} banned companies")

print("\n50-state world + global view verified.")
