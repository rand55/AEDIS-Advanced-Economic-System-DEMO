"""
aedis_training.py — Workforce Transition: The Sovereign Training Dividend

As AI and automation absorb cognitive and administrative labor, the displaced
workforce is not a burden — it is the exact labor pool required to build and
maintain the physical infrastructure of the Autonomous Era. No algorithm can
drill a geothermal well. No software installs a solar grid. No AI monitors
another AI without a trained human in the loop.

AEDIS pays displaced workers to retrain. The Training Dividend is not welfare —
it is a contracted wage for human capital development. The worker gets income
during transition; the economy gets the skilled labor the infrastructure buildout
requires. All enrollment figures and dividend amounts are ILLUSTRATIVE demo data.
"""

# ── Training Tracks ──────────────────────────────────────────────────────────
TRACKS = [
    {
        "id": "robotics",
        "name": "Robotics Engineering and Manufacturing",
        "icon": "🤖",
        "duration_months": 18,
        "dividend_monthly": 2800,
        "enrolled_global": 1_240_000,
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
        "dividend_monthly": 3100,
        "enrolled_global": 980_000,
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
        "dividend_monthly": 3400,
        "enrolled_global": 2_100_000,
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
        "dividend_monthly": 3000,
        "enrolled_global": 760_000,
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
        "dividend_monthly": 2900,
        "enrolled_global": 1_480_000,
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
        "dividend_monthly": 2700,
        "enrolled_global": 1_820_000,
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
        "dividend_monthly": 2800,
        "enrolled_global": 690_000,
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
    }


def public_view():
    return {
        "tracks": TRACKS,
        "summary": summary(),
    }
