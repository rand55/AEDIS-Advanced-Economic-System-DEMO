# AEDIS Roadmap

This separates what the demo **is** from what a real system would **need** —
so contributors can see where they fit, and nobody mistakes the prototype for
the finished thing.

## Where we are now (the demo)

A runnable simulation with:

- A public transparency ledger at national / state / global scale
- US (by state) and China (by province) drill-downs
- A licensing-aware bidding flow (companies flagged if not licensed for the work)
- A central-bank credit model driven by a needs index, capped by absorption capacity
- A contractor "find work" view showing open public bids
- A real, cited fraud case (Feeding Our Future) framing the "why"
- A full test suite

It runs in two minutes, with no database setup. It is **illustrative** — the
data is generated, not real.

## Stage 1 — A richer, more convincing demo (current focus)

The goal: make the demo detailed enough that a skeptical professional in any
relevant field looks at it and says "yes, this is roughly how it would work."
Detailed specs are in **SPEC_RICH_DEMO.md**. Headlines:

- **Real bid-grade job detail** — enough that a contractor could actually
  price it: scope, site data, drawings/photos, materials schedule, timeline.
- **Full company profiles** — capabilities, employee count, equipment,
  insurance, bonding, license records, past-performance history.
- **The verification / inspection workflow** — how a claimed milestone
  becomes a verified one; who inspects; what evidence is attached.
- **The award + audit trail** — bid → evaluation → public award → build →
  verified payments → completion, all as a traceable public record.

## Stage 2 — Make it real software (not just a demo)

These are real-engineering concerns the demo deliberately skips:

- **Authentication & authorization** — right now anyone can do anything.
- **Concurrency** — the simulation tick mutates shared state with no locking.
- **A real datastore & migrations** — SQLite-by-default is fine for a demo,
  not for multi-user.
- **An API worth building clients on** — versioned, documented, paginated.
- **A frontend framework** — the no-framework vanilla JS is great for
  readability now, but a real app likely wants a component framework.
- **Real verification of identity, license, and delivery** — integrations
  with the actual external registries the demo only mocks.

## Stage 3 — The parts code can't solve alone

These need experts more than they need engineers, and they are where the idea
lives or dies:

- **The economic model.** Does the needs-index + absorption-ceiling credit
  mechanism actually hold up? Needs economists. The honest version constrains
  money creation to real resource capacity — it does not claim creation is
  free of inflationary effect. That has to be modeled seriously, not asserted.
- **The legal & procurement framework.** Open public bidding, licensing
  verification, the audit/penalty process — these map to real procurement law
  that varies by jurisdiction. Needs lawyers and procurement professionals.
- **The data foundations.** The needs index is only as good as its
  independent, gaming-resistant data sources (WHO/UNICEF, FAO, World Bank,
  etc.). Needs public-health, infrastructure, and data people.
- **Governance.** Who runs it, who audits the auditors, how disputes resolve,
  how a country's data integrity is assured. Needs governance and policy experts.

## How the pieces recruit people

- The **video** recruits the public and domain experts (it shows the vision).
- The **running code + tests** recruit engineers (they can clone and poke it).
- **SPEC_RICH_DEMO.md** gives engineers concrete things to build.
- This roadmap shows everyone — coder or not — where they fit.

## What would make this fail

Trying to build Stage 3 before Stage 1 is solid. The demo's job is to be
compelling and honest enough to attract the people who can do Stages 2 and 3
properly. Keep it runnable, keep it truthful, keep it focused.
