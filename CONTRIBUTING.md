# Contributing to AEDIS

Thanks for taking a look. AEDIS is a **working demonstration** of a
transparency-first public-spending system: every publicly funded project
posted on an open ledger, awards made by open competitive bid, payments
released only against independently verified delivery, and a central-bank
credit model gated by measured need and real build capacity.

This repo is a **simulation / proof-of-concept**, not a live system. The
goal right now is to make the demo richer and more convincing so it can
recruit the people — in every industry — needed to design the real thing.

If you write code, this document gets you running in a few minutes and
points you at where help is most useful.

## Run it locally (about 2 minutes)

Requirements: Python 3.10+.

```bash
# clone, then:
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000/ — the steward console. The other surfaces:

- `/portal`    Public transparency ledger (National / By State / Global / Flagged Cases)
- `/reserve`   Central-bank needs-index credit model
- `/findwork`  Contractor "find open work" view
- `/case`      The real fraud case that motivates the project

No database setup needed — it defaults to a local SQLite file and creates
the schema on first run.

## Run the tests

Every feature has a test that spins up the app against a throwaway SQLite db
and asserts on real behavior. Run any of them:

```bash
python smoke_test.py              # core game loop
python registry_test.py           # licensing eligibility logic
python licensing_flow_test.py     # bid solicit / review / accept / reject
python dashboard_contract_test.py # dashboard API contract
python portal_test.py             # public portal API
python world_test.py              # 50-state generation + global view
python drilldown_test.py          # US + China country drill-down
python reserve_test.py            # central-bank credit model
python findwork_test.py           # contractor find-work portal
python case_test.py               # /case content + on-message checks
```

Please add or update a test with any behavior change.

## Architecture (the 60-second version)

- **Flask + SQLAlchemy.** `app.py` holds all routes and API endpoints.
- **`models.py`** — the database models (Player, Region, Contract, Audit,
  Patch, Vote, etc.). `extensions.py` holds the shared `db` instance so the
  models and app share one SQLAlchemy session.
- **`aedis_registry.py`** — registered companies + licensing eligibility
  logic (the "is this company allowed to bid on this job in this state" check).
- **`aedis_public_world.py`** — hand-authored seeded ledger jobs, including
  the deliberately subtle fraud cases.
- **`aedis_world_gen.py`** — procedural generation that fills all 50 US
  states (and China's provinces) with organic-looking jobs, plus the global
  country roster and the find-work opportunity generator. Deterministic:
  each region is seeded by name, so output is stable across runs.
- **`aedis_reserve.py`** — the central-bank needs-index credit model
  (population × measured-need, capped by an absorption ceiling).
- **`static/`** — one self-contained HTML/CSS/JS file per surface. No build
  step, no framework; plain vanilla JS hitting the Flask API.

The frontend deliberately uses no framework right now so it's trivial to run
and read. That is a candidate for change (see ROADMAP).

## Coordinating work (read this before you start building)

This project will have many people working on it. To avoid two people building
the same thing and wasting each other's time, **announce what you're working
on before you start.**

The workflow:

1. **Before you start**, open a GitHub **Issue** describing what you intend to
   work on (e.g. "Building the company-profile detail page, section 2 of
   SPEC_RICH_DEMO"). Check existing open Issues first — if someone's already on
   it, either pick something else or coordinate with them to split the work.
2. **Claim it** — say in the Issue that you're starting, so others see it's
   taken. Maintainers can assign the Issue to you.
3. **Keep it visible** — post brief progress updates on the Issue. If you pause
   or stop, say so, so someone else can pick it up.
4. **Split large pieces** — if a section is big, break it into sub-tasks in the
   Issue so several people can work in parallel without colliding. Coordinate on
   the boundaries (who owns which file/endpoint) up front.
5. **Open a Pull Request** when ready, referencing the Issue. Keep PRs focused —
   one slice per PR is easier to review than a giant change.

The short version: **post what you're working on in GitHub before you start, so
others don't duplicate it.** Anyone scanning the open Issues should be able to
see what's claimed, what's in progress, and what's still open to pick up.

A "good first issue" label is a good idea for small, self-contained tasks so
new contributors have an easy entry point.

## How to help

See **ROADMAP.md** for the big picture and **SPEC_RICH_DEMO.md** for detailed
specs of the larger features (richer job detail, full company profiles, site
data, the verification/inspection workflow).

Good first contributions:
- Pick any item from SPEC_RICH_DEMO.md and build a slice of it.
- Improve the data realism in `aedis_world_gen.py`.
- Add real-world indicator data sourcing to the needs index in `aedis_reserve.py`.
- Harden the backend (auth, input validation, concurrency on the tick loop).

Areas that specifically need **non-programmers** too (flag these to people
you know): procurement/contract-law expertise for the licensing model,
economists for the credit model, public-health and infrastructure data
people for the needs index. The code is only one part.

## Ground rules

- Keep the demo **honest**. All figures are illustrative; don't present
  generated data as real statistics. The credibility of the whole project
  depends on never overstating what it is.
- Keep it **runnable in two minutes**. Don't add heavy setup without a strong
  reason; the low barrier to running it is what recruits contributors.
- Add a test with behavior changes.
- This is a politically sensitive idea. Keep the project itself focused on
  the mechanism (transparency, verification) and out of partisan framing, so
  it stays something people across the spectrum can contribute to.

## A note on scope

AEDIS-the-idea is enormous. AEDIS-this-repo is a focused demo. The fastest
way to kill it is to try to build everything at once. Small, tested,
runnable slices — that's how this gets real.
