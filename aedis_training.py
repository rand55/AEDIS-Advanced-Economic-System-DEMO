"""
aedis_training.py — Workforce Transition: The Sovereign Training Dividend

As AI and automation absorb cognitive and administrative labor, the displaced
workforce is not a burden — it is the exact labor pool required to build and
maintain the physical infrastructure of the Autonomous Era. No algorithm can
drill a geothermal well. No software installs a solar grid. No AI monitors
another AI without a trained human in the loop.

AEDIS pays workers to retrain. The Training Dividend is not welfare — it is
a contracted wage for human capital development. The worker gets income
during transition; the economy gets the skilled labor the infrastructure
buildout requires.

THE TWO-TIER DIVIDEND POLICY
  Workers displaced by AI/automation are paid AT THEIR PRIOR SALARY during
  training (wage replacement) - retraining should never mean a pay cut for
  someone who lost their job to the thing AEDIS exists to address.
  Workers who were not displaced - new entrants, voluntary upskillers - are
  paid a flat living wage. See LIVING_WAGE_MONTHLY and
  WAGE_REPLACEMENT_CAP_MONTHLY below, and calculate_dividend().

SCALE METHODOLOGY (why these enrollment figures, not arbitrary big numbers)
  The World Economic Forum's Future of Jobs analysis estimates AI and
  automation could displace 85-92 million jobs globally by 2030. The IMF
  separately estimates 40% of jobs worldwide have meaningful AI exposure,
  rising to ~60% in high-income economies. McKinsey puts the share of the
  global workforce likely to need a career change by 2030 at roughly 14%.
  Sources: World Economic Forum Future of Jobs Report; IMF staff analysis
  on AI and the future of work; McKinsey Global Institute workforce
  transitions research (all as cited in 2026 secondary reporting; treat as
  directional, not load-bearing precision - the point is order of magnitude,
  not a specific decimal).

  Against an 85-92 million global displacement estimate, AEDIS Workforce
  Transition modeled at ~42 million enrolled represents the program serving
  a meaningful share - not all - of the projected need. That is the basis
  for the per-track enrolled_global figures below, scaled up from the
  previous illustrative ~9 million in the same proportions across tracks.

  All figures here remain ILLUSTRATIVE DEMO DATA representing the program
  operating at a mature, multi-year scale - not a "day one" launch number.
"""

# ── Two-tier dividend policy ─────────────────────────────────────────────────
# LIVING_WAGE_MONTHLY: paid to any enrollee who was NOT displaced by AI/
# automation - new entrants, voluntary upskillers. Flat, uniform across every
# track on purpose: a living wage is defined by what it costs to live, not by
# which track someone is training in.
LIVING_WAGE_MONTHLY = 3500

# WAGE_REPLACEMENT_CAP_MONTHLY: the ceiling on wage replacement for displaced
# workers. This is a POLICY CHOICE flagged for review, not a fact - I picked
# $150,000/year ($12,500/mo) because it's high enough to fully replace the
# large majority of real displaced workers' prior income (US median individual
# earnings are roughly $50-60K/year) while keeping the program defensible
# against the "AEDIS pays executives full salary to retrain" criticism that
# an uncapped version would invite. Change this one constant to change the
# policy everywhere it's used - it isn't duplicated anywhere else in the code.
WAGE_REPLACEMENT_CAP_MONTHLY = 12_500


def calculate_dividend(is_displaced, prior_monthly_salary=None):
    """The actual per-worker Training Dividend calculation.

    is_displaced=False                      -> flat living wage.
    is_displaced=True, prior_monthly_salary  -> wage replacement, floored at
                                                 the living wage (so no one's
                                                 worse off retraining than the
                                                 baseline) and capped at
                                                 WAGE_REPLACEMENT_CAP_MONTHLY.
    is_displaced=True, no prior_monthly_salary supplied (not yet verified)
                                              -> living wage until the prior-
                                                 salary credential is verified,
                                                 same "wall not a flag" pattern
                                                 as the rest of registration.
    """
    if not is_displaced or not prior_monthly_salary:
        return LIVING_WAGE_MONTHLY
    return int(max(LIVING_WAGE_MONTHLY, min(prior_monthly_salary, WAGE_REPLACEMENT_CAP_MONTHLY)))

# ── Training Tracks ──────────────────────────────────────────────────────────
TRACKS = [
    {
        "id": "robotics",
        "name": "Robotics Engineering and Manufacturing",
        "icon": "🤖",
        "duration_months": 18,
        "dividend_monthly": 3900,  # blended avg: mix of displaced factory workers near the living-wage floor and displaced engineers at higher wage-replacement levels
        "enrolled_global": 5_700_000,
        "description": (
            "Design, build, and maintain the robotic systems that will construct "
            "and operate infrastructure in the Autonomous Era. Includes mechanical "
            "design, embedded systems programming, sensor integration, and factory "
            "floor deployment. The robots that will build the future need humans "
            "to build them first."
        ),
        "modules": [
            "Mechanical systems and actuator design",
            "Embedded control systems and firmware",
            "Computer vision and sensor fusion",
            "Robotic process deployment and commissioning",
            "Maintenance, diagnostics, and field repair",
        ],
        "employment_outcomes": [
            "Robotics assembly technician",
            "Automation systems engineer",
            "Field robotics deployment specialist",
            "Manufacturing line integration lead",
        ],
    },
    {
        "id": "ai-oversight",
        "name": "AI Systems Oversight and Monitoring",
        "icon": "🧠",
        "duration_months": 12,
        "dividend_monthly": 5200,  # blended avg: this track draws heavily from displaced higher-wage analyst, programmer, and research roles, so wage-replacement cases dominate
        "enrolled_global": 4_500_000,
        "description": (
            "AI systems require human oversight, anomaly detection, and "
            "escalation management — tasks that AI cannot reliably perform "
            "on itself. This track trains workers to monitor AI decision-making "
            "in critical infrastructure contexts, identify edge cases, flag "
            "failures, and ensure systems operate safely and within intended "
            "parameters."
        ),
        "modules": [
            "AI system architecture fundamentals",
            "Anomaly detection and alert response",
            "Bias identification and correction protocols",
            "Critical infrastructure AI safety standards",
            "Human-AI collaboration frameworks",
        ],
        "employment_outcomes": [
            "AI operations monitor",
            "Infrastructure AI safety analyst",
            "Algorithmic audit technician",
            "Edge-case escalation specialist",
        ],
    },
    {
        "id": "infrastructure",
        "name": "Infrastructure Deployment",
        "icon": "⚡",
        "duration_months": 24,
        "dividend_monthly": 3800,  # blended avg: largest track by enrollment, mostly displaced factory/logistics workers plus new entrants
        "enrolled_global": 9_700_000,
        "description": (
            "The largest physical buildout in human history requires workers "
            "with hands-on skills in solar and wind installation, advanced "
            "hydro-cascade systems, geothermal drilling, water treatment, "
            "and grid interconnection. This is where the most labor is needed "
            "and where former factory and logistics workers transition most directly."
        ),
        "modules": [
            "Solar PV installation and commissioning",
            "Wind turbine assembly and maintenance",
            "Geothermal drilling operations",
            "Water treatment and distribution systems",
            "Grid interconnection and safety protocols",
        ],
        "employment_outcomes": [
            "Solar installation technician",
            "Geothermal drilling operator",
            "Water systems field engineer",
            "Grid commissioning specialist",
        ],
    },
    {
        "id": "hardware-maintenance",
        "name": "Hardware and Data Center Maintenance",
        "icon": "🖥",
        "duration_months": 12,
        "dividend_monthly": 4100,  # blended avg: mix of displaced IT support/sysadmin roles at moderate wage-replacement and new entrants
        "enrolled_global": 3_500_000,
        "description": (
            "AI runs on physical hardware. Data centers, server farms, "
            "cooling systems, fiber networks, and edge computing nodes all "
            "require continuous human maintenance. This is the physical immune "
            "system of the AI grid — and it requires skilled humans who "
            "understand both hardware systems and the AI workloads they support."
        ),
        "modules": [
            "Server hardware and component repair",
            "Data center cooling and power systems",
            "Network infrastructure and fiber installation",
            "Edge computing node deployment",
            "Preventive maintenance and lifecycle management",
        ],
        "employment_outcomes": [
            "Data center operations technician",
            "Network infrastructure specialist",
            "Hardware maintenance engineer",
            "Edge node deployment technician",
        ],
    },
    {
        "id": "healthcare-tech",
        "name": "Healthcare Technology and Community Health",
        "icon": "🏥",
        "duration_months": 18,
        "dividend_monthly": 3700,  # blended avg: many new entrants alongside displaced healthcare admin/clerical roles, closer to the living-wage floor
        "enrolled_global": 6_800_000,
        "description": (
            "AEDIS funds the construction of clinics and hospitals worldwide. "
            "Those facilities need trained workers to operate them. This track "
            "covers community health worker roles, medical equipment operation, "
            "telehealth technology, and healthcare infrastructure management — "
            "enabling the healthcare buildout to immediately deploy a trained "
            "workforce as each facility opens."
        ),
        "modules": [
            "Community health fundamentals and triage",
            "Medical device operation and calibration",
            "Telehealth platform management",
            "Clinic supply chain and cold-chain logistics",
            "Health data recording and Public Ledger integration",
        ],
        "employment_outcomes": [
            "Community health worker",
            "Medical equipment technician",
            "Clinic operations coordinator",
            "Telehealth systems specialist",
        ],
    },
    {
        "id": "agricultural-tech",
        "name": "Agricultural Technology and Food Security",
        "icon": "🌾",
        "duration_months": 12,
        "dividend_monthly": 3600,  # blended avg: mostly existing lower-wage agricultural workers and new entrants, closest of all tracks to the living-wage floor
        "enrolled_global": 8_400_000,
        "description": (
            "AI-powered precision agriculture, automated irrigation systems, "
            "and food supply chain logistics require trained human operators "
            "and maintenance technicians. Food security is infrastructure — "
            "and the workers who currently farm by hand are the most experienced "
            "practitioners of the problem AI is trying to solve."
        ),
        "modules": [
            "Precision agriculture sensor networks",
            "Automated irrigation and water management",
            "Food supply chain traceability systems",
            "Cold storage and distribution infrastructure",
            "Agricultural drone operation and maintenance",
        ],
        "employment_outcomes": [
            "Precision agriculture technician",
            "Food systems logistics coordinator",
            "Agricultural sensor network operator",
            "Rural infrastructure specialist",
        ],
    },
    {
        "id": "environmental",
        "name": "Environmental Monitoring and Ecological Restoration",
        "icon": "🌿",
        "duration_months": 15,
        "dividend_monthly": 3700,  # blended avg: mix of new entrants and displaced environmental/research roles
        "enrolled_global": 3_200_000,
        "description": (
            "Ocean cleanup, watershed restoration, reforestation, and "
            "biome monitoring require coordinated human field work that "
            "no AI can perform remotely. This track trains workers in "
            "environmental monitoring systems, ecological restoration "
            "techniques, and the AEDIS ledger protocols for verifying "
            "environmental project outcomes."
        ),
        "modules": [
            "Environmental sensor deployment and data collection",
            "Watershed and marine ecosystem assessment",
            "Reforestation and habitat restoration techniques",
            "Climate monitoring and reporting protocols",
            "Ecological project AEDIS verification methods",
        ],
        "employment_outcomes": [
            "Environmental monitoring technician",
            "Ecological restoration field worker",
            "Watershed management specialist",
            "Climate data verification analyst",
        ],
    },
]


def summary():
    total_enrolled = sum(t["enrolled_global"] for t in TRACKS)
    avg_dividend = int(sum(t["dividend_monthly"] for t in TRACKS) / len(TRACKS))
    return {
        "total_tracks": len(TRACKS),
        "total_enrolled_global": total_enrolled,
        "average_monthly_dividend": avg_dividend,
        "total_monthly_dividend_payout_b": round(
            total_enrolled * avg_dividend / 1_000_000_000, 2
        ),
        "dividend_policy": {
            "living_wage_monthly": LIVING_WAGE_MONTHLY,
            "wage_replacement_cap_monthly": WAGE_REPLACEMENT_CAP_MONTHLY,
            "description": (
                "Workers displaced by AI/automation are paid at their prior "
                "salary during training, floored at the living wage and "
                "capped for program sustainability. Workers who were not "
                "displaced are paid a flat living wage."
            ),
        },
        "scale_basis": (
            "World Economic Forum: 85-92 million jobs displaced globally by "
            "2030 (AI/automation). AEDIS Workforce Transition at ~42 million "
            "enrolled represents a meaningful share of that projected need."
        ),
    }


def public_view():
    return {
        "tracks": TRACKS,
        "summary": summary(),
    }
