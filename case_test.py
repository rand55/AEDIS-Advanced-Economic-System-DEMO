"""Test the standalone /case page serves and carries the accurate framing."""
import os
os.environ['DATABASE_URL'] = 'sqlite:///case_test.db'
if os.path.exists('case_test.db'):
    os.remove('case_test.db')
from app import app, db
with app.app_context():
    db.create_all()
c = app.test_client()


def check(label, cond):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}")
    assert cond


r = c.get('/case')
check("GET /case serves 200", r.status_code == 200)
html = r.data.decode('utf-8')

# Real cases are cited
check("mentions Feeding Our Future", 'Feeding Our Future' in html)
check("links to DOJ source", 'justice.gov' in html)
check("links to HHS source", 'hhs.gov' in html)

# Accurate framing present
check("frames as verification HOLD not cutoff", 'verification hold' in html.lower())
check("explains hold is not a verdict", 'not a verdict' in html.lower())
check("includes the simulation/proposed-design disclaimer",
      'proposed design' in html.lower() and 'simulation' in html.lower())

# Links into the live demo
check("links to the portal", '/portal' in html)

# Does NOT include the off-message ethnic/immigration angle
for term in ['Somali', 'immigration', 'Trump', 'refugee']:
    check(f"stays on-message: omits '{term}'", term not in html)

print("\nCase page verified.")
