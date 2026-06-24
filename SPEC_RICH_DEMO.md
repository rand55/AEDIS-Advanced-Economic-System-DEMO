# Spec: A Richer AEDIS Demo

Concrete build specs for the "complex sections" — the detail that turns the
current illustrative demo into something a real contractor, auditor, or
official would recognize as close to the real thing.

> **This list is a starting point, not a finished blueprint — it is deliberately
> incomplete.** AEDIS touches procurement, construction, healthcare, energy,
> finance, law, and governance; no one person can foresee everything it needs.
> A large number of additional pages, detail views, and linked sub-sections
> will be required beyond what's listed here. **Part of contributing is
> identifying what's missing and proposing it.** If you see something this spec
> doesn't cover, that gap is itself a contribution — document it, announce it
> (see CONTRIBUTING.md → Coordinating work), and build it.
>
> A specific pattern that runs through the whole app: **almost every list item
> should open into a detailed view, and most of those detail views don't fully
> exist yet.** Right now, clicking a job (whether in-progress or open) shows
> only basic info. Every one of those should open into the full, reality-based
> record — scope, site data, materials *required* vs. materials *supplied*,
> timeline, payments, inspections. Wherever you find a list that doesn't drill
> into real detail, that's work to be done.

Each section below is scoped as an independent slice a contributor could pick
up. They share the existing engine (`aedis_world_gen.py`, the Flask API in
`app.py`, the vanilla-JS pages in `static/`). Where a section reuses existing
code, it's noted.

A guiding principle throughout: **the demo shows the record and lets the
viewer judge.** It should never hand-wave detail that a real participant would
need. The richer the detail, the more convincing — but keep it generated /
illustrative and clearly labeled as such. Even invented data should reflect
reality: base it on what the job actually requires and what would actually be
supplied, so a professional reading it nods instead of wincing.

---

## 1. Bid-grade job detail

**Why:** today a job is a title, category, budget, and a one-line summary.
A real contractor can't bid on that. To bid, they need the actual scope.

**What a job posting should carry:**
- **Scope of work** — structured, not prose: deliverables, quantities, phases.
- **Site data** — location (parcel/coordinates), lot size, current condition,
  access/utilities, soil/survey notes for construction, right-of-way for roads.
- **Drawings & photos** — site photos, plan sets (can be placeholder images in
  the demo; the *structure* is what matters). A road-repair job shows the road;
  a building shows the lot and elevations.
- **Materials schedule** — the specific materials and grades required (this
  already exists in miniature in the seeded jobs' `materials` field — extend it).
- **Timeline & milestones** — phases with target dates and the payment tied to
  each verified milestone.
- **Compliance requirements** — permits needed, codes that apply, environmental
  or safety requirements, required inspections.
- **Bid instructions** — what a bid must include, how it's evaluated, the
  weighting (price vs. past performance vs. timeline).

**Data model sketch:** extend the job dict with a `detail` object holding
`scope[]`, `site{}`, `media[]`, `materials_schedule[]`, `milestones[]`,
`compliance[]`, `bid_instructions{}`. Generate plausible values per category in
`aedis_world_gen.py`.

**UI:** a job-detail page (or expanded modal) with tabs: Scope / Site /
Drawings / Materials / Timeline / Compliance / How to Bid.

**Reuses:** the existing materials structure; the existing job generator.

---

## 1b. Detail views for EVERY job — in-progress and open

**Why:** this is the most pervasive gap. Across the app — the public ledger,
the "jobs being done" lists, the open-jobs / find-work lists — clicking a job
currently shows only basic info. Each should open into the full record.

**For an in-progress or completed job, the detail view should show:**
- What the job *required* (scope, materials schedule, specs) vs. what was
  *actually supplied* (delivered materials, grades, quantities) — the gap
  between the two is the entire transparency point.
- Progress and verified milestones, with inspection evidence.
- Payments released so far, against which verified milestones.
- The company doing the work (link to their profile, section 2).
- The full timeline from award to current status.

**For an open job, the detail view should show** everything in section 1
(bid-grade detail) so a contractor could actually price and bid it.

**This is not one page — it's a pattern to apply everywhere a job appears.**
A good contribution is to build a single reusable job-detail view and wire
every job list in the app to it, then enrich the generated data so the detail
reflects reality (required vs. supplied, sensible materials for the category,
plausible timelines). Audit the app for every place a job is listed and make
sure each drills into real detail.

---

## 1c. The central-bank / reserve page — needs a domain expert

**Why:** the `/reserve` page (the needs-index credit model) is built on a
*defensible structure* — allocate by independently measured need, cap by real
build capacity, make every credit publicly traceable — but the specifics of
what a central-bank-facing page should actually contain need someone who knows
monetary policy and public finance.

**This section is explicitly a request for expertise, not just code.** Someone
knowledgeable in central banking / macroeconomics should define:
- What metrics and controls actually belong on this page.
- How the credit line, draw process, and absorption ceiling should really be
  modeled (the current model is illustrative and intentionally simple).
- What guardrails a real version needs to stay credible to economists.

The honest framing must be preserved: the model does **not** claim money
creation is free of inflationary effect — it constrains creation to real
resource capacity and makes the constraint visible. An expert should refine
*how* that's modeled, not remove the honesty. If you have this expertise (or
know someone who does), this page is where you're most needed. Document your
proposed changes and announce them before building (see CONTRIBUTING.md).

---

## 2. Full company / contractor profiles

**Why:** a registered company is currently just a name + AEDIS ID + license
records. To evaluate a bid (and to detect fraud) you need the real picture.

**What a company profile should carry:**
- **Identity & registration** — legal name, AEDIS ID, registered address,
  business structure, years in operation, registration/verification status.
- **Capabilities** — which job categories they're qualified for, specialties.
- **Capacity** — number of employees (by role: skilled trades, engineers,
  laborers), so the system can sanity-check whether they can actually staff a
  job. (This is a real fraud signal — a 3-person shell "serving thousands.")
- **Equipment** — owned/leased major equipment relevant to their work.
- **Licenses** — category, jurisdiction, issue/expiry, issuing body
  (extends the existing `licenses` records in `aedis_registry.py`).
- **Insurance & bonding** — liability coverage, bonding capacity, expiry dates.
- **Past performance** — completed AEDIS jobs, on-time/on-budget record,
  any flags or penalties. This is the reputational backbone.

**Fraud-detection hook:** capacity vs. claimed work is a powerful automated
check. A company bidding far beyond its staff/equipment capacity gets flagged
for review — a generalization of the licensing check that already exists.

**Data model sketch:** a `companies` registry richer than today's
`aedis_registry.COMPANIES`, with `capacity{}`, `equipment[]`, `insurance{}`,
`bonding{}`, `past_performance[]`. Could move to the database (a `Company`
model) rather than a static list.

**UI:** a company profile page reachable from any bid or ledger entry. On the
find-work side, a "company registration" form (the page you described where a
business submits all its details before it can bid).

**Reuses:** the licensing eligibility logic; the find-work portal.

---

## 3. Company registration / onboarding

**Why:** you described a portal where companies fill out their details before
they can bid. This is the gate that makes the registry trustworthy.

**What it covers:**
- A multi-step registration form capturing everything in section 2.
- **Verification status** — submitted → under review → verified / rejected.
  In the demo this can be simulated; in reality it's where external checks
  (license registries, insurance verification, business registration) plug in.
- The rule from earlier design discussions: an unregistered or unverifiable
  company never reaches the bidding stage at all — registration is a wall, not
  a flag. So the form should show *why* a registration would be rejected
  (e.g. unverifiable license, lapsed insurance).

**UI:** a `/register` form; an admin/review view showing pending registrations.

---

## 4. The verification / inspection workflow

**Why:** the whole premise is "paid only against *verified* delivery." Today
the claimed-vs-verified gap is shown but the *mechanism* that produces a
verified number isn't modeled.

**What it covers:**
- A **milestone** moves from `claimed` → `inspection_requested` →
  `verified` / `disputed`.
- An **inspector** (role) is dispatched; an **inspection report** is attached
  with findings and evidence (photos, measurements, material checks).
- The earlier design decision: a flagged claim gets a **short verification
  hold**, not a cutoff and not an accusation — an inspector confirms, typically
  within ~a day, and legitimate work clears and pays. A hold is a question, not
  a verdict. Model this explicitly.
- Outcomes: verified (payment releases), honest discrepancy (corrected,
  logged), or fraud (flagged, penalized, company review).

**Data model sketch:** an `Inspection` model linked to a milestone:
`status`, `inspector_id`, `findings`, `evidence[]`, `resolved_at`, `outcome`.

**UI:** an inspection view; a "hold" indicator on the public ledger so the
public sees a claim is under verification (transparency of the process itself).

**Reuses:** the existing audit model and the claimed-vs-verified fields are the
seed of this.

---

## 5. The full award + audit trail

**Why:** to make the anti-favoritism claim real, the entire lifecycle of a job
must be a single, public, traceable record.

**The lifecycle to model end-to-end:**
1. Job posted (public)
2. Bids submitted (each bid public once bidding closes)
3. Evaluation (scored against published criteria)
4. Award (who won, for how much, and *why* — public)
5. Build (milestones, inspections, verified payments)
6. Completion (final verification, asset logged, performance recorded)

Every step is an immutable ledger entry. The "why" of the award is the
anti-corruption core: a public, criteria-based justification, not a back-room
choice.

**UI:** a single job's full timeline view, from posting to completion, that
anyone can read.

---

## 6. Cross-cutting: fraud-pattern detection

**Why:** some fraud is only visible across many records, not in one. This is
where transparency genuinely beats a human auditor.

**Patterns worth surfacing (illustrative in the demo):**
- One company winning suspiciously often in one region
- Bids clustered just under a threshold (bid-rigging signal)
- Capacity-vs-claim mismatches (section 2)
- Claimed-vs-verified gaps trending up across a company's jobs
- Payments to entities connected to the awarding authority

**UI:** a "patterns" view in the Flagged Cases section that highlights these
across the whole ledger.

---

## Notes for contributors

- Pick **one** slice. Each of the above is a meaningful contribution on its own.
- Keep generated data plausible and clearly illustrative.
- Add a test (`*_test.py`) following the existing pattern: spin up the app
  against a throwaway SQLite db, assert on real behavior.
- Several of these (company profiles, inspections, awards) probably justify
  moving from static Python lists to real database models — a good, contained
  refactor for someone who wants one.
- The non-code dependencies (what counts as valid licensing, what an inspection
  must check, how awards should be scored) need domain experts. Flag where you
  need them; don't invent rules that a professional would have to correct later.
