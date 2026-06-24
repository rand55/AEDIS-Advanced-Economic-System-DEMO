"""Test the public transparency portal API."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///portal_test.db'
if os.path.exists('portal_test.db'):
    os.remove('portal_test.db')
from app import app, db
import aedis_public_world as world
with app.app_context():
    db.create_all()
c = app.test_client()


def ok(label, resp):
    passed = resp.status_code < 400
    print(f"[{'PASS' if passed else 'FAIL'}] {label}: {resp.status_code}")
    assert passed, resp.get_json()
    return resp.get_json()


# Portal page serves
r = c.get('/portal')
assert r.status_code == 200 and b'AEDIS' in r.data, "portal page should serve"
print(f"[PASS] GET /portal serves page ({len(r.data)} bytes)")

# Geo tree - now all 50 states + DC
geo = ok("geo tree", c.get('/api/portal/geo'))
assert geo['country'] == world.COUNTRY
assert len(geo['states']) == 51, f"expected 51 states, got {len(geo['states'])}"
print(f"    {len(geo['states'])} states/territories")

# Country roll-up includes hand-authored AND generated jobs (much larger now)
country = ok("country ledger", c.get('/api/portal/ledger?scope=country'))
assert country['summary']['job_count'] >= len(world.JOBS), country['summary']
print(f"    country: {country['summary']['job_count']} jobs, "
      f"{country['summary']['flagged']} flagged, "
      f"${country['summary']['total_budget']:,} total")

# WA state ledger still includes the hand-authored seed jobs
wa = ok("WA state ledger", c.get('/api/portal/ledger?scope=state&value=WA'))
wa_ids = [j['id'] for j in wa['jobs']]
assert 'WA-SEA-0001' in wa_ids, "hand-authored WA jobs missing from state ledger"
print(f"    WA: {wa['summary']['job_count']} jobs (incl. hand-authored)")

# City roll-up still works for a seeded city
sea = ok("Seattle city ledger", c.get('/api/portal/ledger?scope=city&value=Seattle'))
assert sea['summary']['job_count'] >= 1
print(f"    Seattle: {sea['summary']['job_count']} jobs")

# Country total is at least the sum of a couple states (sanity, not exhaustive)
assert country['summary']['job_count'] > wa['summary']['job_count']
print(f"[PASS] country total exceeds single-state total")

# Job detail works and exposes the evidence
job = ok("job detail (subtle care scam)", c.get('/api/portal/job/OR-PDX-0008'))
assert 'materials' in job and 'payments' in job and 'timeline' in job
assert job['claimed_pct'] and job['verified_pct']
print(f"    {job['title']}: claimed {job['claimed_pct']}% / verified {job['verified_pct']}%")

# CRITICAL: is_scam must NEVER be exposed by the portal (viewer must judge)
for jid in [j['id'] for j in world.JOBS]:
    detail = c.get(f'/api/portal/job/{jid}').get_json()
    assert 'is_scam' not in detail, f"is_scam leaked on {jid}!"
print(f"[PASS] is_scam never exposed across all {len(world.JOBS)} jobs (viewer must judge)")

# 404 on unknown job
r = c.get('/api/portal/job/NOPE-9999')
assert r.status_code == 404
print("[PASS] unknown job -> 404")

print("\nPublic portal API verified end-to-end.")
