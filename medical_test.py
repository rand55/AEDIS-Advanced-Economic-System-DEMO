"""Test the medical/dental bill verification backend."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///medical_test.db'
if os.path.exists('medical_test.db'):
    os.remove('medical_test.db')
from app import app, db
import aedis_medical as medical
with app.app_context():
    db.create_all()
c = app.test_client()


def check(label, cond):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}")
    assert cond


# Page serves
pg = c.get('/medical')
check("/medical serves", pg.status_code == 200 and b'AEDIS' in pg.data)

# Bills list
r = c.get('/api/medical/bills')
check("GET /api/medical/bills -> 200", r.status_code == 200)
bills = r.get_json()['bills']
check("returns multiple bills", len(bills) >= 3)

# Each bill is itemized with line detail
for b in bills:
    check(f"bill {b['id']} has lines", len(b['lines']) >= 1)
    for ln in b['lines']:
        assert ln['code'] and ln['description'] and 'amount' in ln
        assert ln['status'] == 'unconfirmed'
        # internal marker must NOT leak to the UI
        assert '_padded' not in ln, "internal _padded marker leaked to client!"
    assert b['total'] == sum(ln['amount'] for ln in b['lines'])
print("[PASS] bills are itemized; totals add up; no internal markers leak")

# There is at least one bill with a padded line (the ER CT scan)
padded_bills = [b for b in bills if b['has_padded_line']]
check("at least one bill has a padded line", len(padded_bills) >= 1)

# Confirming a legit line
legit = bills[0]
r = c.post('/api/medical/verify', json={
    'bill_id': legit['id'], 'line_id': legit['lines'][0]['line_id'], 'decision': 'confirm'})
check("confirm a line -> confirmed", r.status_code == 200 and r.get_json()['status'] == 'confirmed')

# Disputing the padded line catches the padding - but FIRST requires consent
er = padded_bills[0]
px = [ln for ln in er['lines'] if ln['line_id'].endswith('LX')][0]

# without consent -> needs_consent prompt, NOT yet flagged
r = c.post('/api/medical/verify', json={
    'bill_id': er['id'], 'line_id': px['line_id'], 'decision': 'dispute'})
d = r.get_json()
check("dispute without consent -> consent prompt", d.get('needs_consent') is True and 'consent_prompt' in d)

# with consent -> disputed + flagged + padding caught
r = c.post('/api/medical/verify', json={
    'bill_id': er['id'], 'line_id': px['line_id'], 'decision': 'dispute', 'consent': True})
d = r.get_json()
check("dispute WITH consent -> disputed + flagged", d['status'] == 'disputed' and d.get('flagged_for_review'))
check("consent is recorded", d.get('consent_recorded') is True)
check("dispute of padded line confirms padding", d.get('confirmed_padding') is True)

# Disputing a legit line (with consent) is still recorded
r = c.post('/api/medical/verify', json={
    'bill_id': legit['id'], 'line_id': legit['lines'][0]['line_id'], 'decision': 'dispute', 'consent': True})
d = r.get_json()
check("dispute legit line still recorded", d['status'] == 'disputed' and d.get('flagged_for_review'))
check("legit line dispute shows no confirmed padding", d.get('confirmed_padding') is False)

# Public ledger view is DE-IDENTIFIED - no procedure detail, no real patient id
pub = c.get('/api/medical/public')
check("GET /api/medical/public -> 200", pub.status_code == 200)
providers = pub.get_json()['providers']
check("public view lists providers", len(providers) >= 1)
for p in providers:
    assert 'total_billed' in p and 'patients' in p and 'category' in p
    # must NOT expose specific procedure codes or descriptions
    assert 'lines' not in p or isinstance(p.get('lines'), int)
    txt = str(p).lower()
    assert 'ct scan' not in txt and '70450' not in txt, "clinical detail leaked to public view!"
print("[PASS] public ledger view is de-identified (money + category only, no procedures)")

# Bad decision rejected
check("invalid decision -> 400",
      c.post('/api/medical/verify', json={'bill_id': legit['id'], 'line_id': 'x', 'decision': 'maybe'}).status_code == 400)

# Determinism
b1 = medical.sample_bills()
b2 = medical.sample_bills()
check("bill generation deterministic", [x['id'] for x in b1] == [x['id'] for x in b2]
      and b1[0]['total'] == b2[0]['total'])

print("\nMedical bill verification backend verified.")
