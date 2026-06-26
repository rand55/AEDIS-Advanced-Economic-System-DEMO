"""Test the central-bank reserve credit model and API."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///reserve_test.db'
if os.path.exists('reserve_test.db'):
    os.remove('reserve_test.db')
from app import app, db
import aedis_reserve as reserve
with app.app_context():
    db.create_all()
c = app.test_client()


def check(label, cond):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}")
    assert cond


# Needs index is a sane 0-100 blend
us = reserve.COUNTRIES['US']
idx = reserve.compute_needs_index(us['deficits'])
check(f"US needs index in 0-100 ({idx})", 0 <= idx <= 100)

# Higher-deficit country has higher index
ke_idx = reserve.compute_needs_index(reserve.COUNTRIES['KE']['deficits'])
check(f"Kenya index ({ke_idx}) > US index ({idx})", ke_idx > idx)

# Weights sum to 1.0 (so the index is a proper weighted average)
wsum = round(sum(i['weight'] for i in reserve.INDICATORS), 4)
check(f"indicator weights sum to 1.0 ({wsum})", wsum == 1.0)

# Allocation math: credit_line never exceeds base, and ceiling binds when
# absorption < 1
us_alloc = reserve.compute_allocation(us)
check("US credit_line <= base_allocation",
      us_alloc['credit_line'] <= us_alloc['base_allocation'])
check("US absorption ceiling applied",
      us_alloc['absorption_ceiling'] <= us_alloc['base_allocation'])
check("drawn + remaining == credit_line (within rounding)",
      abs((us_alloc['drawn'] + us_alloc['remaining']) - us_alloc['credit_line']) <= 2)

# Low-absorption country: ceiling should bind harder
ke_alloc = reserve.compute_allocation(reserve.COUNTRIES['KE'])
check("Kenya ceiling binds (low absorption capacity)", ke_alloc['ceiling_binds'])

# inflation_risk is a 0-100 read
check(f"US inflation_risk 0-100 ({us_alloc['inflation_risk']})",
      0 <= us_alloc['inflation_risk'] <= 100)

# API
r = c.get('/api/reserve')
clist = r.get_json()['countries']
check("GET /api/reserve lists all countries", r.status_code == 200 and len(clist) >= 190)
print(f"    {len(clist)} central banks listed")

# real bank names present for a sample (these are FACTUAL, must be correct)
banks = {x['code']: x['central_bank'] for x in clist}
expected = {
    'US': 'Federal Reserve', 'JP': 'Bank of Japan', 'GB': 'Bank of England',
    'FR': 'Banque de France', 'DE': 'Deutsche Bundesbank',
    'CN': "People's Bank of China", 'AU': 'Reserve Bank of Australia',
}
for code, bank in expected.items():
    check(f"{code} central bank = {bank}", banks.get(code) == bank)

# every listed country resolves with a full view
for entry in clist:
    cv = c.get('/api/reserve/' + entry['code'])
    check(f"GET /api/reserve/{entry['code']} -> 200", cv.status_code == 200)
    cvd = cv.get_json()
    assert len(cvd['indicators']) == 4
    assert cvd['allocation']['credit_line'] > 0
    assert len(cvd['draw_ledger']) > 0

# Nigeria should have a higher need index than Germany (sanity on ordering)
ng = c.get('/api/reserve/NG').get_json()['allocation']['needs_index']
de = c.get('/api/reserve/DE').get_json()['allocation']['needs_index']
check(f"Nigeria need index ({ng}) > Germany ({de})", ng > de)

rv = c.get('/api/reserve/US')
check("GET /api/reserve/US -> 200", rv.status_code == 200)
data = rv.get_json()
check("US view has indicators", len(data['indicators']) == 4)
check("each indicator names its independent source",
      all(i['source'] for i in data['indicators']))
check("US view has allocation block", 'allocation' in data and data['allocation']['credit_line'] > 0)
check("US view has draw ledger", len(data['draw_ledger']) > 0)

# Page serves
pg = c.get('/reserve')
check("GET /reserve serves page", pg.status_code == 200 and b'AEDIS' in pg.data)

# Unknown country -> 404
check("unknown country -> 404", c.get('/api/reserve/ZZ').status_code == 404)

print("\nReserve credit model + API verified.")
