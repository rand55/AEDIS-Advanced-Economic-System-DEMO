# aedis_registration_schemas.py
"""
The registration form directory, as data.

Every form on the AEDIS portal - "General Contractor", "Hospital / Medical
Center", "Individual Physician", all of them - is one entry in SECTORS
below. There is no hand-written HTML per form. aedis_registration routes
read this structure to validate submissions server-side, and
static/register.html reads the same structure (via /api/register/schema)
to render the form client-side. Add a new form type by adding a dict entry
here - no other code changes, front or back end.

Field types the frontend renderer understands:
    text, textarea, number, email, tel, url, date, select, checkbox

Each org_type entry:
    label                 str   display name
    description           str   one-line explanation shown on the picker
    is_individual         bool  True for forms that register a PERSON
                                 (Individual Physician, etc.) rather than a
                                 company. Individual rows go in the
                                 `individuals` table with no parent org.
    fields                list  the main form fields
    requires_roster       bool  True if this org type needs a roster of
                                 named individuals (e.g. a hospital's
                                 medical staff). Each roster member becomes
                                 its own Individual row linked back to this
                                 Organization.
    roster_label           str  what to call the roster section
    roster_fields          list fields collected per roster member
    required_credentials   list documents this org type must upload before
                                 it can move past documents_requested

NOTE on service-area fields: these are currently free-text ("Washington,
Oregon" or "Global"). AEDIS already has a real 195-country / ~1,131-region
dataset (aedis_world_gen.STATES / COUNTRIES). Wiring service-area fields to
that as a true multi-select is the obvious next pass once the core intake
flow is verified end-to-end - flagged here rather than silently skipped.
"""

# Imported so the worker registration form's track picker is always built
# from the real, current track list - never a hand-copied, driftable list.
import aedis_training as _training

# ---------------------------------------------------------------------------
# Reusable field fragments, so 50+ forms don't each redefine "license number"
# from scratch with slightly different keys.
# ---------------------------------------------------------------------------

def _f(name, label, ftype="text", required=True, options=None, placeholder=None):
    field = {"name": name, "label": label, "type": ftype, "required": required}
    if options:
        field["options"] = options
    if placeholder:
        field["placeholder"] = placeholder
    return field


F_SERVICE_AREA = _f("service_area", "Service area (countries / states / provinces)", "textarea",
                     placeholder="e.g. Washington, Oregon, Idaho  -or-  Global")
F_EMPLOYEE_COUNT = _f("employee_count", "Number of employees", "number")
F_ANNUAL_REVENUE = _f("annual_revenue", "Annual revenue (USD, most recent fiscal year)", "number", required=False)
F_YEARS_IN_OPERATION = _f("years_in_operation", "Years in operation", "number")
F_BONDING_CAPACITY = _f("bonding_capacity", "Bonding capacity (USD)", "number")
F_INSURANCE_CARRIER = _f("insurance_carrier", "General liability insurance carrier")
F_INSURANCE_COVERAGE = _f("insurance_coverage_amount", "Liability coverage amount (USD)", "number")
F_SAFETY_RECORD = _f("osha_recordable_incidents", "OSHA recordable incidents (last 3 years)", "number", required=False)
F_PROJECT_HISTORY = _f("project_history", "Representative projects (up to 5 - name, location, value, year)", "textarea", required=False)
F_OWNERSHIP = _f("ownership_structure", "Legal entity type and ownership structure", "textarea")
F_DBE_STATUS = _f("dbe_sdvosb_status", "DBE / MBE / WBE / SDVOSB status (if any)", "text", required=False)
F_EQUIPMENT = _f("equipment_inventory", "Major equipment inventory", "textarea", required=False)
F_FOUNDED_YEAR = _f("founded_year", "Year founded", "number")

ROSTER_PHYSICIAN = [
    _f("full_name", "Full name"),
    _f("specialty", "Specialty"),
    _f("state_medical_license", "State medical license number"),
    _f("license_state", "Licensing state / region"),
    _f("npi_number", "NPI number"),
    _f("dea_number", "DEA number (if prescribing controlled substances)", required=False),
    _f("board_certifications", "Board certifications", "textarea", required=False),
]

ROSTER_PE = [
    _f("full_name", "Full name"),
    _f("discipline", "Discipline", "select", options=[
        "Civil", "Structural", "Mechanical", "Electrical", "Geotechnical",
        "Environmental", "Transportation", "Water Resources"]),
    _f("pe_license_number", "PE license number"),
    _f("license_state", "Licensing state / region"),
    _f("license_expiry", "License expiry date", "date"),
]

ROSTER_LINEMAN = [
    _f("full_name", "Full name"),
    _f("classification", "Classification", "select",
       options=["Journeyman Lineman", "Apprentice Lineman", "Master Electrician", "Journeyman Electrician"]),
    _f("license_number", "License number"),
    _f("license_expiry", "License expiry", "date"),
]

ROSTER_RESEARCHER = [
    _f("full_name", "Full name"),
    _f("role", "Role", "select", options=["Principal Investigator", "Co-Investigator", "Study Coordinator"]),
    _f("credentials", "Credentials (MD, PhD, etc.)"),
    _f("irb_approval_number", "IRB approval number (if applicable)", required=False),
]


def CRED(t, label, condition=None):
    """condition, if given, is (field_name, required_value) - the credential
    is only actually required when form_data[field_name] == required_value.
    Used for forms where some documents only apply in certain answer paths
    (e.g. proof of displacement only matters if the applicant claims
    displacement) - generic, not special-cased per form type."""
    cred = {"type": t, "label": label}
    if condition:
        cred["condition_field"], cred["condition_value"] = condition
    return cred


# ---------------------------------------------------------------------------
# SECTORS
# ---------------------------------------------------------------------------

SECTORS = {

    # =========================================================================
    "construction_civil_engineering": {
        "label": "Construction & Civil Engineering",
        "icon": "construction",
        "org_types": {

            "general_contractor": {
                "label": "General Contractor",
                "description": "Building, commercial, institutional, and mixed-use construction.",
                "fields": [
                    _f("license_number", "State general contractor license number"),
                    _f("license_state", "Licensing state / province"),
                    F_BONDING_CAPACITY, F_INSURANCE_CARRIER, F_INSURANCE_COVERAGE,
                    F_EMPLOYEE_COUNT, F_ANNUAL_REVENUE, F_YEARS_IN_OPERATION,
                    F_SERVICE_AREA, F_PROJECT_HISTORY, F_SAFETY_RECORD,
                    F_OWNERSHIP, F_DBE_STATUS,
                ],
                "required_credentials": [
                    CRED("general_contractor_license", "State general contractor license"),
                    CRED("liability_insurance", "Certificate of liability insurance"),
                    CRED("bonding_certificate", "Bonding / surety certificate"),
                ],
            },
            "road_highway_contractor": {
                "label": "Road & Highway Contractor",
                "description": "DOT-prequalified heavy/highway civil work - paving, earthwork, drainage, traffic systems.",
                "fields": [
                    _f("dot_prequalification_number", "DOT prequalification number"),
                    _f("prequalified_states", "States / regions where DOT-prequalified", "textarea"),
                    F_EQUIPMENT, F_BONDING_CAPACITY, F_EMPLOYEE_COUNT, F_ANNUAL_REVENUE,
                    F_SERVICE_AREA, F_PROJECT_HISTORY, F_SAFETY_RECORD,
                ],
                "required_credentials": [
                    CRED("dot_prequalification", "DOT prequalification certificate"),
                    CRED("heavy_highway_license", "Heavy/highway contractor license"),
                    CRED("liability_insurance", "Certificate of liability insurance"),
                ],
            },
            "electrical_highvoltage_contractor": {
                "label": "Electrical & High-Voltage Contractor",
                "description": "Transmission lines, distribution, substations, underground cable, renewable interconnect.",
                "fields": [
                    _f("hv_license_number", "High-voltage electrical contractor license number"),
                    _f("license_states", "Licensed states / regions", "textarea"),
                    _f("emr_rating", "Experience Modification Rate (EMR)", "number"),
                    F_BONDING_CAPACITY, F_EMPLOYEE_COUNT, F_SERVICE_AREA,
                    F_PROJECT_HISTORY, F_SAFETY_RECORD,
                ],
                "requires_roster": True,
                "roster_label": "Licensed linemen / electricians",
                "roster_fields": ROSTER_LINEMAN,
                "required_credentials": [
                    CRED("hv_electrical_license", "High-voltage electrical contractor license"),
                    CRED("osha_30", "OSHA 30 certification"),
                ],
            },
            "healthcare_facility_constructor": {
                "label": "Healthcare Facility Constructor",
                "description": "Hospitals, clinics, research labs. FGI guideline and ICRA/ILSM compliance required.",
                "fields": [
                    _f("hc_facility_license", "Healthcare facility construction license number"),
                    _f("fgi_certified", "FGI guidelines certified?", "select", options=["Yes", "No"]),
                    _f("icra_trained_staff", "ICRA-trained staff count", "number"),
                    F_BONDING_CAPACITY, F_EMPLOYEE_COUNT, F_SERVICE_AREA, F_PROJECT_HISTORY,
                ],
                "required_credentials": [
                    CRED("hc_facility_license", "Healthcare-facility construction license"),
                    CRED("liability_insurance", "Certificate of liability insurance"),
                ],
            },
            "water_wastewater_facility_constructor": {
                "label": "Water & Wastewater Facility Constructor",
                "description": "Treatment plants, pipelines, pump stations, reservoirs.",
                "fields": [
                    _f("water_systems_license", "Civil / water systems contractor license number"),
                    _f("pe_on_staff", "Licensed PE on staff?", "select", options=["Yes", "No"]),
                    _f("awwa_member", "AWWA member?", "select", options=["Yes", "No"], required=False),
                    F_BONDING_CAPACITY, F_EMPLOYEE_COUNT, F_SERVICE_AREA, F_PROJECT_HISTORY,
                ],
                "required_credentials": [
                    CRED("water_systems_license", "Water systems contractor license"),
                ],
            },
            "bridge_structural_engineering_firm": {
                "label": "Bridge & Structural Engineering Firm",
                "description": "Bridge construction, repair, and structural rehabilitation.",
                "fields": [
                    _f("load_rating_certified", "Load-rating certified?", "select", options=["Yes", "No"]),
                    _f("inspection_capacity_per_year", "Bridge inspections completed per year", "number", required=False),
                    F_BONDING_CAPACITY, F_EMPLOYEE_COUNT, F_SERVICE_AREA, F_PROJECT_HISTORY,
                ],
                "requires_roster": True,
                "roster_label": "Structural PEs on staff",
                "roster_fields": ROSTER_PE,
                "required_credentials": [
                    CRED("heavy_highway_structural_license", "Heavy/highway structural contractor license"),
                ],
            },
            "environmental_remediation_contractor": {
                "label": "Environmental Remediation Contractor",
                "description": "Hazardous waste, soil remediation, brownfield cleanup, landfill closure.",
                "fields": [
                    _f("epa_certifications", "EPA certifications held", "textarea"),
                    _f("hazmat_handlers_count", "Certified hazmat handlers on staff", "number"),
                    _f("manifesting_capability", "Hazardous waste manifesting capability?", "select", options=["Yes", "No"]),
                    F_BONDING_CAPACITY, F_SERVICE_AREA,
                ],
                "required_credentials": [
                    CRED("epa_certification", "EPA certification"),
                    CRED("hazmat_certification", "Hazmat handling certification"),
                ],
            },
            "demolition_contractor": {
                "label": "Demolition Contractor",
                "description": "Structural demolition, asbestos/lead abatement, site clearance.",
                "fields": [
                    _f("demo_license_number", "Demolition license number"),
                    _f("abatement_certified", "Asbestos/lead abatement certified?", "select", options=["Yes", "No"]),
                    F_BONDING_CAPACITY, F_INSURANCE_COVERAGE, F_SERVICE_AREA,
                ],
                "required_credentials": [
                    CRED("demolition_license", "Demolition license"),
                    CRED("abatement_certification", "Abatement certification"),
                ],
            },
        },
    },

    # =========================================================================
    "energy_systems": {
        "label": "Energy Systems",
        "icon": "energy",
        "org_types": {

            "renewable_energy_developer": {
                "label": "Renewable Energy Developer",
                "description": "Solar, wind, hydro, geothermal, storage - developer, EPC, or O&M provider.",
                "fields": [
                    _f("technology_type", "Primary technology", "select",
                       options=["Solar", "Wind", "Hydro", "Geothermal", "Storage", "Multiple"]),
                    _f("mw_installed", "MW installed capacity", "number"),
                    _f("mw_pipeline", "MW pipeline (in development)", "number", required=False),
                    _f("grid_interconnect_experience", "Grid interconnection experience?", "select", options=["Yes", "No"]),
                    _f("ppa_experience", "PPA negotiation experience?", "select", options=["Yes", "No"], required=False),
                    F_EMPLOYEE_COUNT, F_SERVICE_AREA, F_PROJECT_HISTORY,
                ],
                "required_credentials": [
                    CRED("contractor_or_developer_license", "Relevant contractor / developer license"),
                    CRED("liability_insurance", "Certificate of liability insurance"),
                ],
            },
            "grid_transmission_distribution_operator": {
                "label": "Grid Transmission & Distribution Operator",
                "description": "Utility-scale grid infrastructure - NERC certification, SCADA, smart grid.",
                "fields": [
                    _f("nerc_certified", "NERC certified?", "select", options=["Yes", "No"]),
                    _f("utility_affiliations", "Affiliated utilities", "textarea", required=False),
                    _f("scada_platforms", "SCADA platforms used", "text", required=False),
                    _f("outage_response_plan", "Has documented outage response plan?", "select", options=["Yes", "No"]),
                    F_SERVICE_AREA,
                ],
                "required_credentials": [
                    CRED("nerc_certification", "NERC certification"),
                ],
            },
            "energy_storage_system_provider": {
                "label": "Energy Storage System Provider",
                "description": "Battery storage, pumped hydro, compressed air, thermal - grid-scale and distributed.",
                "fields": [
                    _f("storage_technology", "Storage technology", "select",
                       options=["Lithium-ion battery", "Pumped hydro", "Compressed air", "Thermal", "Other"]),
                    _f("mwh_capacity", "MWh capacity deployed", "number"),
                    _f("cycle_life_spec", "Cycle life specification", "text", required=False),
                    _f("grid_services_offered", "Grid services offered (frequency regulation, etc.)", "textarea", required=False),
                ],
                "required_credentials": [
                    CRED("safety_certification", "Battery / storage safety certification"),
                ],
            },
            "hydrogen_fuel_cell_provider": {
                "label": "Hydrogen & Fuel Cell Provider",
                "description": "Green hydrogen production, fuel cell systems, distribution infrastructure.",
                "fields": [
                    _f("production_kg_per_day", "Hydrogen production capacity (kg/day)", "number", required=False),
                    _f("electrolysis_type", "Electrolysis type", "select",
                       options=["PEM", "Alkaline", "Solid oxide", "N/A - fuel cells only"], required=False),
                    _f("safety_certifications", "Safety certifications held", "textarea"),
                ],
                "required_credentials": [
                    CRED("safety_certification", "Hydrogen handling safety certification"),
                ],
            },
            "nuclear_facility_operator": {
                "label": "Nuclear Facility Operator",
                "description": "Tier 1 restricted registration. Full background screening required.",
                "fields": [
                    _f("nrc_license_number", "NRC operating license number"),
                    _f("reactor_type", "Reactor type"),
                    _f("safety_record_summary", "Safety record summary (last 5 years)", "textarea"),
                    _f("security_clearance_on_file", "Security clearance documentation on file?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("nrc_operating_license", "NRC operating license"),
                    CRED("security_clearance", "Facility security clearance documentation"),
                ],
            },
            "fossil_fuel_transitional": {
                "label": "Fossil Fuel (Transitional)",
                "description": "Oil, gas, and coal under the AEDIS sunset clause. Reviewed annually.",
                "fields": [
                    _f("fuel_type", "Primary fuel type", "select", options=["Oil", "Natural gas", "Coal"]),
                    _f("transition_plan_summary", "Transition plan summary", "textarea"),
                    _f("transition_timeline_years", "Planned transition timeline (years)", "number"),
                    _f("renewables_investment_pct", "Share of capex directed to renewables (%)", "number"),
                ],
                "required_credentials": [
                    CRED("sunset_compliance_plan", "AEDIS sunset compliance plan"),
                ],
            },
        },
    },

    # =========================================================================
    "healthcare_medical_facilities": {
        "label": "Healthcare & Medical Facilities",
        "icon": "healthcare",
        "org_types": {

            "hospital_medical_center": {
                "label": "Hospital / Medical Center",
                "description": "Full hospital registration with departmental capabilities and bed count.",
                "fields": [
                    _f("state_hospital_license", "State hospital license number"),
                    _f("joint_commission_accredited", "Joint Commission accredited?", "select", options=["Yes", "No"]),
                    _f("bed_count", "Licensed bed count", "number"),
                    _f("trauma_level", "Trauma center level", "select",
                       options=["Not a trauma center", "Level I", "Level II", "Level III", "Level IV"], required=False),
                    _f("teaching_hospital", "Teaching hospital?", "select", options=["Yes", "No"]),
                    _f("departments", "Departments offered (ER, OR, ICU, OB, oncology, imaging, lab, etc.)", "textarea"),
                    _f("accepted_payer_contracts", "Accepted insurance / payer contracts", "textarea", required=False),
                ],
                "requires_roster": True,
                "roster_label": "Medical staff roster",
                "roster_fields": ROSTER_PHYSICIAN,
                "required_credentials": [
                    CRED("hospital_license", "State hospital license"),
                    CRED("joint_commission_accreditation", "Joint Commission accreditation letter"),
                ],
            },
            "outpatient_primary_care_clinic": {
                "label": "Outpatient / Primary Care Clinic",
                "description": "Primary care, family medicine, internal medicine.",
                "fields": [
                    _f("clinic_license_number", "Clinic license number"),
                    _f("fqhc_status", "Federally Qualified Health Center status?", "select", options=["Yes", "No"], required=False),
                    _f("patients_per_day", "Average patients seen per day", "number"),
                    _f("languages_served", "Languages served", "text", required=False),
                ],
                "requires_roster": True,
                "roster_label": "Provider roster",
                "roster_fields": ROSTER_PHYSICIAN,
                "required_credentials": [
                    CRED("clinic_license", "Clinic license"),
                ],
            },
            "individual_physician": {
                "label": "Individual Physician / Provider",
                "description": "Any licensed medical professional - MD, DO, NP, PA, CRNA, RN, PT, OT. Standalone or affiliated.",
                "is_individual": True,
                "fields": [
                    _f("credential_type", "Credential type", "select",
                       options=["MD", "DO", "NP", "PA", "CRNA", "RN", "PT", "OT", "Other"]),
                    _f("specialty", "Specialty", required=False),
                    _f("state_medical_license", "State medical license number"),
                    _f("license_state", "Licensing state / region"),
                    _f("npi_number", "NPI number"),
                    _f("dea_number", "DEA number (if prescribing controlled substances)", required=False),
                    _f("board_certifications", "Board certifications", "textarea", required=False),
                    _f("affiliated_facility", "Affiliated facility (leave blank if independent)", required=False),
                ],
                "required_credentials": [
                    CRED("state_medical_license", "State medical license"),
                    CRED("malpractice_insurance", "Malpractice insurance certificate"),
                ],
            },
            "specialty_practice": {
                "label": "Specialty Practice",
                "description": "Single or multi-specialty group practice.",
                "fields": [
                    _f("specialty_type", "Specialty", "select", options=[
                        "Cardiology", "Oncology", "Orthopedics", "Neurology", "OB/GYN",
                        "Gastroenterology", "Endocrinology", "Pulmonology", "Other"]),
                    _f("sub_specialty", "Sub-specialty", required=False),
                    _f("procedure_capabilities", "Procedure capabilities", "textarea", required=False),
                ],
                "requires_roster": True,
                "roster_label": "Specialist roster",
                "roster_fields": ROSTER_PHYSICIAN,
                "required_credentials": [
                    CRED("clinic_license", "Practice / clinic license"),
                ],
            },
            "mental_health_facility": {
                "label": "Mental Health Facility / Practice",
                "description": "Inpatient psychiatric, outpatient counseling, substance use disorder treatment.",
                "fields": [
                    _f("behavioral_health_license", "Behavioral health license number"),
                    _f("inpatient_beds", "Inpatient beds (0 if outpatient only)", "number"),
                    _f("crisis_stabilization", "Offers crisis stabilization?", "select", options=["Yes", "No"]),
                ],
                "requires_roster": True,
                "roster_label": "Clinical staff roster",
                "roster_fields": ROSTER_PHYSICIAN,
                "required_credentials": [
                    CRED("behavioral_health_license", "Behavioral health facility license"),
                ],
            },
            "dental_practice": {
                "label": "Dental Practice",
                "description": "General and specialty dentistry.",
                "fields": [
                    _f("dental_license_number", "Dental license number"),
                    _f("specialties_offered", "Specialties offered", "textarea", required=False),
                    _f("xray_certification", "X-ray equipment certification number", required=False),
                ],
                "required_credentials": [
                    CRED("dental_license", "Dental license"),
                ],
            },
            "pharmacy": {
                "label": "Pharmacy",
                "description": "Retail, compounding, specialty, and hospital pharmacy.",
                "fields": [
                    _f("pharmacy_license_number", "State pharmacy license number"),
                    _f("dea_registration_number", "DEA registration number"),
                    _f("compounding_certified", "Compounding certified?", "select", options=["Yes", "No"]),
                    _f("specialty_drugs_handled", "Specialty drug categories handled", "textarea", required=False),
                ],
                "required_credentials": [
                    CRED("pharmacy_license", "State pharmacy license"),
                    CRED("dea_registration", "DEA registration certificate"),
                ],
            },
            "diagnostic_imaging_center": {
                "label": "Diagnostic Imaging Center",
                "description": "Radiology, MRI, CT, ultrasound, nuclear medicine, mammography.",
                "fields": [
                    _f("acr_accredited", "ACR accredited?", "select", options=["Yes", "No"]),
                    _f("equipment_list", "Imaging equipment list", "textarea"),
                    _f("radiation_safety_officer", "Designated radiation safety officer name", required=False),
                ],
                "requires_roster": True,
                "roster_label": "Radiologist roster",
                "roster_fields": ROSTER_PHYSICIAN,
                "required_credentials": [
                    CRED("acr_accreditation", "ACR accreditation"),
                    CRED("radiation_safety_permit", "Radiation safety permit"),
                ],
            },
            "clinical_laboratory": {
                "label": "Clinical Laboratory",
                "description": "Diagnostic testing, pathology, blood bank, microbiology.",
                "fields": [
                    _f("clia_certificate_number", "CLIA certificate number"),
                    _f("cap_accredited", "CAP accredited?", "select", options=["Yes", "No"], required=False),
                    _f("test_menu", "Test menu / capabilities", "textarea"),
                    _f("pathologist_on_staff", "Pathologist on staff?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("clia_certificate", "CLIA certificate"),
                ],
            },
            "rehabilitation_center": {
                "label": "Rehabilitation Center",
                "description": "Physical, occupational, speech, cardiac, and pulmonary rehab.",
                "fields": [
                    _f("rehab_license_number", "Rehabilitation facility license number"),
                    _f("carf_accredited", "CARF accredited?", "select", options=["Yes", "No"], required=False),
                    _f("inpatient_or_outpatient", "Inpatient, outpatient, or both", "select",
                       options=["Inpatient", "Outpatient", "Both"]),
                ],
                "requires_roster": True,
                "roster_label": "Therapist roster",
                "roster_fields": ROSTER_PHYSICIAN,
                "required_credentials": [
                    CRED("rehab_license", "Rehabilitation facility license"),
                ],
            },
            "urgent_care_emergency_center": {
                "label": "Urgent Care / Emergency Center",
                "description": "Walk-in urgent care and freestanding emergency departments.",
                "fields": [
                    _f("ucaoa_accredited", "UCAOA accredited?", "select", options=["Yes", "No"], required=False),
                    _f("hours_of_operation", "Hours of operation"),
                    _f("imaging_on_site", "Imaging available on-site?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("clinic_license", "Facility license"),
                ],
            },
            "long_term_care_skilled_nursing": {
                "label": "Long-Term Care / Skilled Nursing",
                "description": "SNF, assisted living, memory care, hospice.",
                "fields": [
                    _f("cms_certification_number", "CMS certification number"),
                    _f("bed_count", "Bed count", "number"),
                    _f("staffing_ratio", "Staff-to-resident ratio"),
                    _f("survey_history_summary", "Most recent survey history summary", "textarea", required=False),
                ],
                "required_credentials": [
                    CRED("cms_certification", "CMS certification"),
                ],
            },
        },
    },

    # =========================================================================
    "medical_research_bioscience": {
        "label": "Medical Research & Bioscience",
        "icon": "research",
        "org_types": {

            "clinical_research_organization": {
                "label": "Clinical Research Organization (CRO)",
                "description": "Contract research managing clinical trials. IRB, GCP, biosafety.",
                "fields": [
                    _f("irb_ohrp_assurance_number", "IRB / OHRP assurance number"),
                    _f("biosafety_level", "Highest biosafety level handled", "select",
                       options=["BSL-1", "BSL-2", "BSL-3", "BSL-4", "N/A"]),
                    _f("trial_phases", "Trial phases supported", "textarea"),
                ],
                "requires_roster": True,
                "roster_label": "Principal investigators",
                "roster_fields": ROSTER_RESEARCHER,
                "required_credentials": [
                    CRED("irb_assurance", "IRB / OHRP assurance documentation"),
                    CRED("gcp_certification", "GCP certification"),
                ],
            },
            "academic_research_institution": {
                "label": "Academic Research Institution",
                "description": "Universities and independent research institutes conducting AEDIS-funded research.",
                "fields": [
                    _f("institutional_license", "Institutional registration number", required=False),
                    _f("ohrp_number", "OHRP number (if human subjects research)", required=False),
                    _f("research_focus_areas", "Research focus areas", "textarea"),
                ],
                "requires_roster": True,
                "roster_label": "Active research program leads",
                "roster_fields": ROSTER_RESEARCHER,
                "required_credentials": [
                    CRED("irb_registration", "IRB registration"),
                ],
            },
            "pharmaceutical_manufacturer": {
                "label": "Pharmaceutical Manufacturer",
                "description": "Finished drug, API, biologics, biosimilars.",
                "fields": [
                    _f("fda_establishment_number", "FDA establishment registration number"),
                    _f("gmp_certified", "GMP certified?", "select", options=["Yes", "No"]),
                    _f("product_categories", "Product categories", "textarea"),
                    _f("manufacturing_capacity", "Manufacturing capacity (units/year)", "number", required=False),
                ],
                "required_credentials": [
                    CRED("fda_establishment_registration", "FDA establishment registration"),
                    CRED("gmp_certificate", "GMP certificate"),
                ],
            },
            "biotech_drug_developer": {
                "label": "Biotech / Drug Developer",
                "description": "Early-stage pipeline and clinical-stage drug development.",
                "fields": [
                    _f("active_ind_applications", "Active IND applications", "number", required=False),
                    _f("therapeutic_areas", "Therapeutic areas", "textarea"),
                    _f("development_stage", "Lead program development stage", "select",
                       options=["Preclinical", "Phase I", "Phase II", "Phase III", "Approved"]),
                ],
                "required_credentials": [
                    CRED("ind_documentation", "IND application documentation (if applicable)"),
                ],
            },
            "medical_device_manufacturer": {
                "label": "Medical Device Manufacturer",
                "description": "Class I, II, III devices. 510(k)/PMA clearance, ISO 13485.",
                "fields": [
                    _f("fda_clearance_type", "FDA clearance pathway", "select", options=["510(k)", "PMA", "De Novo", "Exempt"]),
                    _f("iso_13485_certified", "ISO 13485 certified?", "select", options=["Yes", "No"]),
                    _f("device_categories", "Device categories", "textarea"),
                    _f("udi_registered", "UDI registered?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("fda_clearance", "FDA clearance / approval letter"),
                    CRED("iso_13485_certificate", "ISO 13485 certificate"),
                ],
            },
            "contract_research_laboratory": {
                "label": "Contract Research Laboratory",
                "description": "Analytical, microbial, stability, toxicology testing for other firms.",
                "fields": [
                    _f("glp_certified", "GLP certified?", "select", options=["Yes", "No"]),
                    _f("test_capabilities", "Test capabilities", "textarea"),
                    _f("accreditation_body", "Accreditation body", required=False),
                ],
                "required_credentials": [
                    CRED("glp_certification", "GLP certification"),
                ],
            },
        },
    },

    # =========================================================================
    "water_environmental_systems": {
        "label": "Water & Environmental Systems",
        "icon": "water",
        "org_types": {

            "municipal_water_utility": {
                "label": "Municipal Water Utility",
                "description": "Water treatment and distribution to communities.",
                "fields": [
                    _f("pws_permit_number", "Public water system (PWS) permit number"),
                    _f("population_served", "Population served", "number"),
                    _f("treatment_processes", "Treatment processes used", "textarea"),
                    _f("operator_certifications", "Operator certifications on file", "textarea"),
                ],
                "required_credentials": [
                    CRED("pws_permit", "Public water system permit"),
                ],
            },
            "wastewater_treatment_operator": {
                "label": "Wastewater Treatment Operator",
                "description": "Municipal and industrial wastewater treatment.",
                "fields": [
                    _f("npdes_permit_number", "NPDES permit number"),
                    _f("mgd_capacity", "Treatment capacity (MGD)", "number"),
                    _f("treatment_level", "Treatment level", "select", options=["Primary", "Secondary", "Tertiary"]),
                    _f("biosolids_class", "Biosolids classification", "select", options=["Class A", "Class B", "N/A"], required=False),
                ],
                "required_credentials": [
                    CRED("npdes_permit", "NPDES permit"),
                ],
            },
            "water_technology_equipment_supplier": {
                "label": "Water Technology & Equipment Supplier",
                "description": "Treatment equipment, membranes, pumps, sensors, digital water management.",
                "fields": [
                    _f("technology_type", "Technology category", "textarea"),
                    _f("nsf_certifications", "NSF certifications held", "text", required=False),
                    _f("install_capacity", "Installation capacity (projects/year)", "number", required=False),
                ],
                "required_credentials": [],
            },
            "desalination_facility_developer": {
                "label": "Desalination Facility / Developer",
                "description": "Seawater and brackish water desalination.",
                "fields": [
                    _f("mgd_capacity", "Capacity (MGD)", "number"),
                    _f("technology_type", "Technology type", "select", options=["Reverse osmosis", "Thermal", "Hybrid"]),
                    _f("brine_disposal_plan", "Brine disposal plan", "textarea"),
                    _f("energy_consumption_kwh_per_m3", "Energy consumption (kWh/m³)", "number", required=False),
                ],
                "required_credentials": [
                    CRED("environmental_permit", "Environmental discharge permit"),
                ],
            },
            "hazardous_waste_environmental_services": {
                "label": "Hazardous Waste & Environmental Services",
                "description": "Hazardous waste collection, transport, treatment, and disposal.",
                "fields": [
                    _f("epa_hazardous_waste_id", "EPA Hazardous Waste ID"),
                    _f("waste_streams_handled", "Waste streams handled", "textarea"),
                    _f("transport_dot_cert", "DOT transport certification number", required=False),
                ],
                "required_credentials": [
                    CRED("epa_hazardous_waste_id_doc", "EPA Hazardous Waste ID documentation"),
                ],
            },
        },
    },

    # =========================================================================
    "mining_resource_extraction": {
        "label": "Mining & Resource Extraction",
        "icon": "mining",
        "org_types": {

            "metal_hardrock_mining": {
                "label": "Metal & Hard Rock Mining",
                "description": "Underground and surface metal mining.",
                "fields": [
                    _f("msha_operator_id", "MSHA operator ID"),
                    _f("commodities", "Commodities extracted", "textarea"),
                    _f("production_tonnage", "Annual production tonnage", "number", required=False),
                    _f("reclamation_bond_amount", "Reclamation bond amount (USD)", "number"),
                ],
                "required_credentials": [
                    CRED("msha_registration", "MSHA operator registration"),
                    CRED("reclamation_bond", "Reclamation bond certificate"),
                ],
            },
            "rare_earth_critical_minerals": {
                "label": "Rare Earth & Critical Minerals",
                "description": "Lithium, rare earth elements, cobalt, nickel, and other AEDIS-priority materials.",
                "fields": [
                    _f("priority_mineral_types", "Priority mineral types", "textarea"),
                    _f("supply_chain_partners", "Known supply chain partners", "textarea", required=False),
                    _f("processing_capability", "On-site processing capability?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("msha_registration", "MSHA operator registration"),
                ],
            },
            "aggregates_industrial_minerals": {
                "label": "Aggregates & Industrial Minerals",
                "description": "Sand, gravel, crushed stone, cement, lime, clay.",
                "fields": [
                    _f("production_capacity", "Production capacity (tons/year)", "number"),
                    _f("delivery_radius_miles", "Delivery radius (miles)", "number", required=False),
                    _f("material_grades", "Material grades offered", "textarea"),
                ],
                "required_credentials": [
                    CRED("mining_permit", "State mining permit"),
                ],
            },
            "mineral_processing_plant": {
                "label": "Mineral Processing Plant",
                "description": "Beneficiation, smelting, refining - separate from mine operation.",
                "fields": [
                    _f("air_quality_permit_number", "Air quality permit number"),
                    _f("processing_throughput", "Processing throughput (tons/day)", "number"),
                    _f("output_materials", "Output materials", "textarea"),
                    _f("tailings_management_plan", "Tailings management plan on file?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("air_quality_permit", "Air quality permit"),
                ],
            },
        },
    },

    # =========================================================================
    "telecommunications_digital_infrastructure": {
        "label": "Telecommunications & Digital Infrastructure",
        "icon": "telecom",
        "org_types": {

            "internet_service_provider": {
                "label": "Internet Service Provider (ISP)",
                "description": "Wired, wireless, fiber, and satellite internet service.",
                "fields": [
                    _f("fcc_registration_number", "FCC registration number"),
                    _f("service_type", "Service type", "select",
                       options=["Fiber", "Cable", "Fixed wireless", "Satellite", "DSL", "Multiple"]),
                    _f("coverage_area_description", "Coverage area description", "textarea"),
                    _f("speed_tiers", "Speed tiers offered", "text"),
                ],
                "required_credentials": [
                    CRED("fcc_registration", "FCC registration"),
                ],
            },
            "fiber_network_builder": {
                "label": "Fiber Network Builder / Installer",
                "description": "Fiber optic construction, underground and aerial.",
                "fields": [
                    _f("route_miles_capacity", "Route-miles capacity per year", "number"),
                    _f("splicing_certified", "Fiber splicing certified?", "select", options=["Yes", "No"]),
                    _f("otdr_testing_capability", "OTDR testing capability?", "select", options=["Yes", "No"]),
                    F_EMPLOYEE_COUNT,
                ],
                "required_credentials": [
                    CRED("contractor_license", "Telecommunications/utility contractor license"),
                ],
            },
            "cell_tower_wireless_infrastructure": {
                "label": "Cell Tower & Wireless Infrastructure",
                "description": "Tower construction, management, and colocation.",
                "fields": [
                    _f("tower_count", "Towers owned/managed", "number"),
                    _f("faa_registration", "FAA registration number (structures over 200ft)", required=False),
                    _f("colocation_capacity", "Colocation capacity (tenants/tower)", "number", required=False),
                    _f("five_g_ready", "5G-ready infrastructure?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("faa_registration_doc", "FAA registration documentation"),
                ],
            },
            "data_center_operator": {
                "label": "Data Center Operator",
                "description": "Colocation, hyperscale, and edge data centers.",
                "fields": [
                    _f("tier_classification", "Tier classification", "select", options=["Tier I", "Tier II", "Tier III", "Tier IV"]),
                    _f("mw_power_capacity", "Power capacity (MW)", "number"),
                    _f("pue_rating", "PUE rating", "number", required=False),
                    _f("cooling_type", "Cooling type", "text", required=False),
                    _f("renewable_pct", "Share of power from renewables (%)", "number", required=False),
                ],
                "required_credentials": [],
            },
            "telecom_equipment_supplier": {
                "label": "Telecom Equipment Supplier",
                "description": "Network hardware, switching, routing, 5G equipment.",
                "fields": [
                    _f("product_categories", "Product categories", "textarea"),
                    _f("fcc_equipment_authorization", "FCC equipment authorization number", required=False),
                    _f("cybersecurity_certifications", "Cybersecurity certifications held", "textarea", required=False),
                ],
                "required_credentials": [],
            },
        },
    },

    # =========================================================================
    "transportation_logistics": {
        "label": "Transportation & Logistics",
        "icon": "logistics",
        "org_types": {

            "freight_cargo_carrier": {
                "label": "Freight & Cargo Carrier",
                "description": "Trucking, rail, air freight, maritime.",
                "fields": [
                    _f("usdot_number", "USDOT number"),
                    _f("fmcsa_authority_number", "FMCSA operating authority number"),
                    _f("fleet_size", "Fleet size", "number"),
                    _f("hazmat_endorsed", "Hazmat endorsed?", "select", options=["Yes", "No"]),
                    _f("primary_lanes", "Primary lanes / routes served", "textarea"),
                ],
                "required_credentials": [
                    CRED("usdot_registration", "USDOT registration"),
                    CRED("fmcsa_authority", "FMCSA operating authority"),
                ],
            },
            "warehousing_distribution": {
                "label": "Warehousing & Distribution",
                "description": "Public warehousing, fulfillment, cold chain.",
                "fields": [
                    _f("sqft_capacity", "Total square footage", "number"),
                    _f("temperature_control", "Temperature-controlled space?", "select", options=["Yes", "No"]),
                    _f("wms_platform", "WMS platform used", required=False),
                    _f("hazmat_storage_certified", "Hazmat storage certified?", "select", options=["Yes", "No"], required=False),
                ],
                "required_credentials": [],
            },
            "port_marine_terminal_operator": {
                "label": "Port & Marine Terminal Operator",
                "description": "Commercial port operations, container and bulk terminals.",
                "fields": [
                    _f("uscg_facility_plan_on_file", "USCG facility security plan on file?", "select", options=["Yes", "No"]),
                    _f("teu_capacity", "TEU capacity (annual)", "number", required=False),
                    _f("crane_inventory", "Crane inventory", "textarea", required=False),
                    _f("twic_program", "TWIC program in place?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("uscg_facility_security_plan", "USCG facility security plan"),
                ],
            },
            "rail_infrastructure_operator": {
                "label": "Rail Infrastructure Operator",
                "description": "Class I, II, III railroads.",
                "fields": [
                    _f("fra_registration_number", "FRA registration number"),
                    _f("track_miles", "Track miles owned/operated", "number"),
                    _f("locomotive_count", "Locomotive count", "number", required=False),
                    _f("hazmat_routes", "Hazmat-rated routes?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("fra_registration", "FRA registration"),
                ],
            },
            "last_mile_urban_delivery": {
                "label": "Last-Mile & Urban Delivery",
                "description": "Final-mile delivery, courier, and urban freight.",
                "fields": [
                    _f("service_zones", "Service zones / cities", "textarea"),
                    _f("fleet_type", "Fleet type", "select", options=["Vans", "Bikes/cargo bikes", "EVs", "Mixed"]),
                    _f("ev_fleet_pct", "Share of fleet that is zero-emission (%)", "number", required=False),
                    _f("volume_capacity", "Daily delivery volume capacity", "number", required=False),
                ],
                "required_credentials": [],
            },
        },
    },

    # =========================================================================
    "food_agricultural_systems": {
        "label": "Food & Agricultural Systems",
        "icon": "agriculture",
        "org_types": {

            "agricultural_producer": {
                "label": "Agricultural Producer",
                "description": "Crop, livestock, aquaculture, greenhouse.",
                "fields": [
                    _f("acreage", "Acreage operated", "number"),
                    _f("commodity_types", "Commodity types", "textarea"),
                    _f("water_rights_held", "Water rights held?", "select", options=["Yes", "No"]),
                    _f("organic_gap_certified", "Organic / GAP certified?", "select", options=["Yes", "No"], required=False),
                ],
                "required_credentials": [],
            },
            "food_processing_manufacturing": {
                "label": "Food Processing & Manufacturing",
                "description": "Processing plants, packaging, canning.",
                "fields": [
                    _f("fda_facility_registration_number", "FDA facility registration number"),
                    _f("haccp_certified", "HACCP certified?", "select", options=["Yes", "No"]),
                    _f("output_capacity", "Output capacity (units/day)", "number", required=False),
                    _f("cold_storage_on_site", "Cold storage on site?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("fda_facility_registration", "FDA facility registration"),
                ],
            },
            "agricultural_input_equipment_supplier": {
                "label": "Agricultural Input & Equipment Supplier",
                "description": "Seeds, fertilizer, pesticides, irrigation equipment, farm machinery.",
                "fields": [
                    _f("product_categories", "Product categories", "textarea"),
                    _f("pesticide_dealer_license", "Pesticide dealer license number", required=False),
                    _f("coverage_area", "Coverage area", "textarea"),
                ],
                "required_credentials": [],
            },
            "irrigation_water_management": {
                "label": "Irrigation & Water Management",
                "description": "Agricultural irrigation systems, water districts, drainage infrastructure.",
                "fields": [
                    _f("water_rights_held", "Water rights held (acre-feet)", "number", required=False),
                    _f("delivery_method", "Delivery method", "select", options=["Drip", "Sprinkler", "Flood", "Canal/district", "Mixed"]),
                    _f("acres_served", "Acres served", "number"),
                ],
                "required_credentials": [],
            },
        },
    },

    # =========================================================================
    "engineering_professional_consulting": {
        "label": "Engineering & Professional Consulting",
        "icon": "engineering",
        "org_types": {

            "engineering_consulting_firm": {
                "label": "Engineering Consulting Firm",
                "description": "Civil, structural, mechanical, electrical, environmental, geotechnical, transportation.",
                "fields": [
                    _f("disciplines", "Disciplines offered", "textarea"),
                    _f("nepa_experience", "NEPA review experience?", "select", options=["Yes", "No"], required=False),
                    _f("software_tools", "Primary software tools", "text", required=False),
                    F_EMPLOYEE_COUNT, F_SERVICE_AREA, F_PROJECT_HISTORY,
                ],
                "requires_roster": True,
                "roster_label": "Licensed professional engineers",
                "roster_fields": ROSTER_PE,
                "required_credentials": [
                    CRED("pe_license", "At least one PE license on file"),
                ],
            },
            "project_management_owners_rep": {
                "label": "Project Management / Owner's Representative",
                "description": "Construction management, owner's rep, cost estimating, scheduling, commissioning.",
                "fields": [
                    _f("pmp_ccm_certified", "PMP / CCM certified?", "select", options=["Yes", "No"]),
                    _f("project_value_history", "Cumulative project value managed (USD)", "number", required=False),
                    _f("software_platforms", "Software platforms used", "text", required=False),
                ],
                "required_credentials": [],
            },
            "qa_testing_inspection": {
                "label": "Quality Assurance / Testing & Inspection",
                "description": "Materials testing, structural inspection, non-destructive testing.",
                "fields": [
                    _f("accreditation_body", "Accreditation body"),
                    _f("test_capabilities", "Test capabilities", "textarea"),
                    _f("lab_equipment", "Lab equipment summary", "textarea", required=False),
                ],
                "required_credentials": [
                    CRED("accreditation_certificate", "Accreditation certificate"),
                ],
            },
            "financial_audit_compliance_services": {
                "label": "Financial Audit & Compliance Services",
                "description": "AEDIS contract auditing, financial verification, fraud detection support.",
                "fields": [
                    _f("cpa_license_number", "CPA license number"),
                    _f("aicpa_member", "AICPA member?", "select", options=["Yes", "No"], required=False),
                    _f("government_audit_experience", "Government / public-sector audit experience?", "select", options=["Yes", "No"]),
                ],
                "required_credentials": [
                    CRED("cpa_license", "CPA license"),
                ],
            },
        },
    },

    # =========================================================================
    # workforce_transition
    # =========================================================================
    # This sector is different from the other 10: it registers PEOPLE seeking
    # AEDIS-funded retraining, not businesses seeking to operate or bid. The
    # dividend a worker actually receives is calculated by
    # aedis_training.calculate_dividend() using the is_displaced and
    # prior_monthly_salary fields captured here - see that module for the
    # two-tier policy (wage replacement for displaced workers, flat living
    # wage for everyone else).
    "workforce_transition": {
        "label": "Workforce Transition / Training Dividend",
        "icon": "training",
        "org_types": {

            "training_applicant": {
                "label": "Worker Training Application",
                "description": "Apply for an AEDIS training track and the Training Dividend that comes with it.",
                "is_individual": True,
                "fields": [
                    _f("desired_track", "Training track", "select",
                       options=[t["name"] for t in _training.TRACKS]),
                    _f("is_displaced", "Were you displaced by AI or automation?", "select",
                       options=["Yes", "No"]),
                    _f("prior_employer", "Most recent employer", required=False,
                       placeholder="Leave blank if not applicable"),
                    _f("prior_job_title", "Most recent job title", required=False),
                    _f("prior_monthly_salary", "Prior gross monthly salary (USD)", "number", required=False,
                       placeholder="Required only if you answered Yes above - this sets your wage-replacement rate"),
                    _f("displacement_date", "Date of job loss", "date", required=False),
                    _f("displacement_cause_detail", "Briefly describe how AI/automation led to the job loss",
                       "textarea", required=False),
                ],
                # Until the displacement credential is verified, the dividend
                # defaults to the living wage regardless of what's typed in
                # prior_monthly_salary - matches calculate_dividend()'s own
                # fallback. The claim unlocks wage replacement only once
                # backed by a document, same evidentiary standard as every
                # other claim in this system.
                "required_credentials": [
                    CRED("identity_document", "Government-issued ID"),
                    CRED("prior_employment_proof",
                         "Proof of prior employment and salary (pay stub, offer letter, or W-2/tax document)",
                         condition=("is_displaced", "Yes")),
                    CRED("displacement_proof",
                         "Proof of AI/automation-related job loss (layoff notice, severance letter, or employer "
                         "communication)",
                         condition=("is_displaced", "Yes")),
                ],
            },
        },
    },

}


def list_sectors():
    """Used by /api/register/sectors - lightweight, no field-level detail."""
    return [
        {
            "key": key,
            "label": sector["label"],
            "icon": sector.get("icon"),
            "org_types": [
                {"key": ok, "label": ov["label"], "description": ov.get("description", ""),
                 "is_individual": ov.get("is_individual", False)}
                for ok, ov in sector["org_types"].items()
            ],
        }
        for key, sector in SECTORS.items()
    ]


def get_schema(sector_key, org_type_key):
    sector = SECTORS.get(sector_key)
    if not sector:
        return None
    org_type = sector["org_types"].get(org_type_key)
    if not org_type:
        return None
    return {
        "sector": sector_key,
        "sector_label": sector["label"],
        "org_type": org_type_key,
        "label": org_type["label"],
        "description": org_type.get("description", ""),
        "is_individual": org_type.get("is_individual", False),
        "fields": org_type["fields"],
        "requires_roster": org_type.get("requires_roster", False),
        "roster_label": org_type.get("roster_label"),
        "roster_fields": org_type.get("roster_fields", []),
        "required_credentials": org_type.get("required_credentials", []),
    }


def validate_submission(sector_key, org_type_key, form_data):
    """Server-side validation against the schema. Returns (ok, errors)."""
    schema = get_schema(sector_key, org_type_key)
    if not schema:
        return False, [f"Unknown sector/org_type combination: {sector_key}/{org_type_key}"]
    errors = []
    for field in schema["fields"]:
        if field["required"] and not str(form_data.get(field["name"], "")).strip():
            errors.append(f"{field['label']} is required.")
    return (len(errors) == 0), errors
