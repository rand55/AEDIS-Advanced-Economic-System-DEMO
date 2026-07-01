# What's new in this update — the real registration system

This adds the actual intake software alongside the existing demo/simulation.
Nothing about the simulation (Public Portal, Find Work, Phase Zero, Training,
Medical, Reserve) was touched — this is purely additive.

## How to run it

Same as always: SETUP_AEDIS.bat the first time, then START_AEDIS.bat. A new
page appears at http://localhost:5000/register (also linked from the
homepage nav as "Register").

The first time you start the app, run this once to load real launch data:

    python seed_organizations.py

That loads 123 real, named companies (BHP, Bechtel, AT&T, Cargill, Mayo
Clinic, and so on) across all 10 sectors into the new registration database.
Safe to run more than once — it skips anything already loaded.

## What's new, file by file

  models_registration.py        The real database tables: Organization,
                                 Individual (licensed people), and
                                 OrganizationCredential (uploaded documents).
                                 Separate from models.py on purpose - that
                                 file is the simulation, this is the real
                                 thing.

  aedis_registration_schemas.py All 59 form types across the 10 sectors,
                                 as data. This is what makes the system
                                 extensible - add a new form type by adding
                                 a dict entry here, no other code changes.

  aedis_registration.py         The actual logic: starting an application,
                                 saving sections, validating required fields,
                                 the capacity-vs-claim fraud check, AEDIS ID
                                 issuance, the admin approve/suspend actions.

  static/register.html          The frontend. One page that can render any
                                 of the 59 forms, because it asks the server
                                 for the form's schema and builds the UI from
                                 that - not 59 hand-written HTML files.

  aedis_company_seed.py         The 123 real companies.

  seed_organizations.py         Run this once to load them into the database.

  app.py                        ~150 new lines added at the bottom (the API
                                 routes), two new imports at the top, one new
                                 page route. Nothing else changed.

  static/index.html             One new nav link: "Register".

## The honest list of what's NOT done yet

Real auth. Right now a registrant gets a random token when they start a
draft, and that token is what proves it's "their" application on every
later edit. That's enough to stop casual tampering and support a "finish
this later" flow, but it is not real authentication. Before this goes live
to actual companies, that needs to become real accounts with email
verification at minimum. This is flagged loudly in the code (top of
aedis_registration.py) so it doesn't get missed.

Admin review UI. The approve/suspend/request-documents actions all work and
are tested (/api/register/admin/queue and /api/register/admin/<id>/decide),
but there's no frontend for a human reviewer to click through yet - only
the API. Worth building once the intake side is proven out.

Wiring the simulation to the real registry. Right now aedis_registry.COMPANIES
(used by the WA eligibility-check game mechanic) is still its own small,
separate list. The new Organization table could eventually feed that
instead of - or alongside - the hand-written one, which would mean the
training game and the real registry are the same data. Didn't do this yet
because the two systems use different category names for the same things
(job_type vs sector/org_type) and mapping them properly deserves its own
pass rather than a rushed connection.

Service-area fields are free text right now ("Washington, Oregon" typed into
a box) rather than pulling from the real 195-country / ~1,131-region dataset
that already exists in aedis_world_gen.py. Obvious next upgrade once the
core intake flow has been used for real.
