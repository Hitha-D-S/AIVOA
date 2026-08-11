"""
seed.py — Seed the database with 10 realistic pharma complaint records.

Run from the backend/ directory:
  python seed.py

These complaints cover a range of:
  - Products: tablets, capsules, API powders, injectables
  - Categories: discoloration, foreign matter, packaging defects, potency deviation, labeling
  - Severities: Minor, Major, Critical
  - Statuses: Pending Triage, Under Investigation, CAPA Initiated, Closed

The first two records are the official demo scenarios (A and B) from the assignment.
"""
import sys
import os
import json
from datetime import date

# Allow running from backend/ directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models.complaint import Complaint

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

SEED_DATA = [
    # ─────────────── Demo Scenario A (Discoloration - Major) ───────────────
    {
        "complaint_id": "CC-2026-00001",
        "complaint_source": "Pharmacy",
        "customer_name": "Apollo Pharmacy",
        "product_name": "Amoxicillin Capsules",
        "product_strength": "500 mg",
        "batch_lot_number": "AMX240602",
        "affected_quantity": "12 capsules",
        "manufacturing_date": date(2026, 3, 1),
        "expiry_date": date(2028, 2, 28),
        "originating_site_block": "Manufacturing",
        "impacted_npm": "Primary Packaging (Bottle)",
        "complaint_category": "Product Defect - Discoloration",
        "complaint_description": (
            "A complaint was received from Apollo Pharmacy regarding discoloration of capsules "
            "in Amoxicillin Capsules 500 mg, Batch AMX240602. Twelve (12) capsules were reported "
            "as exhibiting abnormal brownish discoloration on the capsule shell, deviating from the "
            "approved pale yellow appearance. The matter has been escalated for quality investigation "
            "and customer replacement."
        ),
        "severity_suggested": "Major",
        "suggested_next_action": "Route to QA Investigation & Issue Replacement",
        "initial_risk_assessment": (
            "Potential moisture ingress or primary packaging seal failure leading to capsule "
            "discoloration. Risk of degraded active ingredient (amoxicillin) affecting therapeutic "
            "efficacy. Batch retention and stability testing warranted. Market impact limited to "
            "single bottle; broader batch review recommended."
        ),
        "root_cause_suggestions": json.dumps([
            "Environmental Control Failure (Humidity/Temperature)",
            "Primary Packaging Integrity Failure",
            "Raw Material Non-Conformance"
        ]),
        "capa_recommendations": json.dumps([
            "Quarantine and retain all units from Batch AMX240602 pending laboratory analysis",
            "Conduct analytical testing on retained samples for potency and degradation products",
            "Review packaging line seal integrity records and environmental monitoring data for the batch",
            "Issue replacement product to Apollo Pharmacy with credit note",
            "Review desiccant specification and primary packaging supplier qualification"
        ]),
        "complaint_summary": (
            "Complaint received from Apollo Pharmacy regarding 12 capsules of Amoxicillin 500 mg "
            "(Batch AMX240602) exhibiting abnormal brownish discoloration. Severity assessed as Major "
            "due to potential patient safety implications of degraded antibiotic product. Recommended "
            "action: immediate QA investigation with batch quarantine and product replacement. Root "
            "cause under investigation; moisture ingress suspected."
        ),
        "ai_risk_tier": "Major",
        "status": "Under Investigation",
    },

    # ─────────────── Demo Scenario B (Foreign Matter - Critical) ───────────────
    {
        "complaint_id": "CC-2026-00002",
        "complaint_source": "Email",
        "customer_name": "ABC Formulations Ltd.",
        "product_name": "Metformin Hydrochloride API",
        "product_strength": "IP/BP Grade",
        "batch_lot_number": "MFH260712A",
        "affected_quantity": "25 kg (1 HDPE Drum)",
        "manufacturing_date": date(2026, 6, 25),
        "expiry_date": None,
        "originating_site_block": "Manufacturing",
        "impacted_npm": "Primary Packaging (HDPE Drum)",
        "complaint_category": "Foreign Matter Contamination",
        "complaint_description": (
            "A complaint was received from ABC Formulations Ltd. via email reporting the discovery of "
            "foreign dark particles inside a sealed HDPE drum of Metformin Hydrochloride API (IP/BP Grade), "
            "Batch MFH260712A, during incoming inspection at the customer's facility. The entire 25 kg drum "
            "contents (1 HDPE drum) are considered suspect. The matter has been escalated as Critical priority "
            "for immediate laboratory investigation and manufacturing record review."
        ),
        "severity_suggested": "Critical",
        "suggested_next_action": "Laboratory investigation & manufacturing record review",
        "initial_risk_assessment": (
            "Discovery of unidentified dark foreign particulate matter in a sealed API drum constitutes "
            "a Critical quality defect with high impact to API quality and patient safety. Potential sources "
            "include equipment corrosion, environmental contamination, or raw material non-conformance. "
            "Immediate quarantine of all remaining batch inventory, regulatory notification assessment, "
            "and comprehensive manufacturing record review are required. Risk to downstream FDF products "
            "manufactured using this API batch is significant."
        ),
        "root_cause_suggestions": json.dumps([
            "Equipment Malfunction/Contamination",
            "Cleaning Validation Failure",
            "Raw Material Non-Conformance"
        ]),
        "capa_recommendations": json.dumps([
            "Immediately quarantine all remaining units of Batch MFH260712A across all distribution channels",
            "Conduct comprehensive laboratory analysis of the foreign particulate matter (SEM-EDX, FTIR)",
            "Review manufacturing batch records, equipment maintenance logs and cleaning validation records",
            "Conduct physical inspection of all manufacturing equipment used for Batch MFH260712A",
            "Notify regulatory affairs team for assessment of reportability under applicable regulations",
            "Issue formal recall notification to all customers supplied with Batch MFH260712A"
        ]),
        "complaint_summary": (
            "Critical complaint received from ABC Formulations Ltd. reporting foreign dark particles in "
            "a sealed 25 kg HDPE drum of Metformin Hydrochloride API (IP/BP Grade), Batch MFH260712A, "
            "detected during incoming inspection. This represents an unacceptable contamination event with "
            "direct API quality impact. Immediate quarantine, laboratory investigation, and regulatory "
            "notification assessment are initiated. Full batch recall under consideration pending "
            "investigation findings."
        ),
        "ai_risk_tier": "Critical",
        "status": "CAPA Initiated",
    },

    # ─────────────────────────────── Seed 3 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00003",
        "complaint_source": "Distributor",
        "customer_name": "MedLine Distributors Pvt. Ltd.",
        "product_name": "Atorvastatin Tablets",
        "product_strength": "20 mg",
        "batch_lot_number": "ATV251101",
        "affected_quantity": "3 blister strips (30 tablets)",
        "manufacturing_date": date(2025, 11, 1),
        "expiry_date": date(2027, 10, 31),
        "originating_site_block": "Packaging",
        "impacted_npm": "Primary Packaging (Blister Pack)",
        "complaint_category": "Packaging Defect",
        "complaint_description": (
            "A complaint was received from MedLine Distributors Pvt. Ltd. regarding 3 blister strips "
            "of Atorvastatin Tablets 20 mg, Batch ATV251101, with defective sealing — the aluminium "
            "foil lidding was found incompletely sealed on multiple pockets, exposing tablets to ambient "
            "conditions. The matter has been escalated for packaging line investigation."
        ),
        "severity_suggested": "Major",
        "suggested_next_action": "Route to QA Investigation & Issue Replacement",
        "initial_risk_assessment": (
            "Incomplete blister seal failure may expose moisture-sensitive atorvastatin tablets to "
            "humidity, risking potency degradation. Regulatory compliance with USP/IP packaging "
            "requirements is compromised. A batch-wide seal integrity study is recommended."
        ),
        "root_cause_suggestions": json.dumps([
            "Process Parameter Deviation",
            "Equipment Malfunction/Contamination",
            "Operator Error / Human Factor"
        ]),
        "capa_recommendations": json.dumps([
            "Quarantine Batch ATV251101 and conduct 100% visual inspection of blister seals",
            "Review packaging line sealing temperature and pressure records for the batch",
            "Conduct accelerated stability testing on retained sealed and unsealed samples",
            "Recalibrate blister sealing equipment and validate sealing parameters",
            "Implement in-process seal integrity testing protocol"
        ]),
        "complaint_summary": (
            "Packaging defect complaint from MedLine Distributors for Atorvastatin 20 mg (Batch "
            "ATV251101): 30 tablets found in blister strips with incomplete aluminium foil seals. "
            "Assessed as Major severity due to product exposure risk. QA investigation and product "
            "quarantine initiated."
        ),
        "ai_risk_tier": "Major",
        "status": "Under Investigation",
    },

    # ─────────────────────────────── Seed 4 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00004",
        "complaint_source": "Phone",
        "customer_name": "City General Hospital Pharmacy",
        "product_name": "Metronidazole Infusion",
        "product_strength": "500 mg / 100 mL",
        "batch_lot_number": "MTR260301B",
        "affected_quantity": "2 infusion bags",
        "manufacturing_date": date(2026, 3, 1),
        "expiry_date": date(2027, 2, 28),
        "originating_site_block": "Manufacturing",
        "impacted_npm": "Primary Packaging (Ampoule/Vial)",
        "complaint_category": "Microbial Contamination",
        "complaint_description": (
            "A complaint was received from City General Hospital Pharmacy via phone reporting visible "
            "turbidity and particulate matter in 2 bags of Metronidazole Infusion 500mg/100mL, "
            "Batch MTR260301B. The bags were found to be turbid upon visual inspection during ward "
            "round dispensing. The matter has been escalated as Critical priority for immediate "
            "sterility investigation."
        ),
        "severity_suggested": "Critical",
        "suggested_next_action": "Initiate Urgent Field Safety Corrective Action",
        "initial_risk_assessment": (
            "Turbidity in a parenteral infusion product is a Critical defect indicating potential "
            "microbial contamination or particulate matter, constituting a direct patient safety risk. "
            "Immediate withdrawal of all units from the batch is required. Sterility testing and "
            "endotoxin analysis of retained samples must be initiated urgently. Regulatory notification "
            "is mandatory under pharmacovigilance obligations."
        ),
        "root_cause_suggestions": json.dumps([
            "Cleaning Validation Failure",
            "Environmental Control Failure (Humidity/Temperature)",
            "Equipment Malfunction/Contamination"
        ]),
        "capa_recommendations": json.dumps([
            "Issue immediate batch recall and market withdrawal for all units of Batch MTR260301B",
            "Conduct sterility testing and endotoxin (LAL) assay on retained samples",
            "Notify regulatory authority under applicable pharmacovigilance regulations",
            "Audit environmental monitoring records and filling area cleanroom qualifications",
            "Review bioburden testing records for the manufacturing run",
            "Conduct comprehensive cleaning validation review for the sterile manufacturing area"
        ]),
        "complaint_summary": (
            "Critical complaint from City General Hospital: 2 bags of Metronidazole Infusion "
            "500mg/100mL (Batch MTR260301B) found turbid during ward dispensing. Potential microbial "
            "contamination represents direct patient safety risk. Urgent field safety corrective action "
            "initiated; batch recall in progress. Regulatory notification filed."
        ),
        "ai_risk_tier": "Critical",
        "status": "CAPA Initiated",
    },

    # ─────────────────────────────── Seed 5 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00005",
        "complaint_source": "Email",
        "customer_name": "Sunrise Pharma Retail Chain",
        "product_name": "Pantoprazole Tablets (Enteric Coated)",
        "product_strength": "40 mg",
        "batch_lot_number": "PAN251205",
        "affected_quantity": "1 bottle (30 tablets)",
        "manufacturing_date": date(2025, 12, 5),
        "expiry_date": date(2027, 11, 30),
        "originating_site_block": "Packaging",
        "impacted_npm": "Container Labels",
        "complaint_category": "Labeling Error",
        "complaint_description": (
            "A complaint was received from Sunrise Pharma Retail Chain via email regarding a mislabeled "
            "bottle of Pantoprazole Tablets EC 40 mg, Batch PAN251205. The printed expiry date on the "
            "label reads 'Nov 2026' whereas the correct expiry per batch documentation is November 2027, "
            "causing patient and dispensing concern. The matter has been escalated for label investigation."
        ),
        "severity_suggested": "Minor",
        "suggested_next_action": "Document & Monitor — No Immediate Action Required",
        "initial_risk_assessment": (
            "Labeling discrepancy (incorrect expiry date printed) is a Minor defect with no direct "
            "patient safety impact as the product is within shelf life. However, regulatory compliance "
            "with labeling requirements may be compromised. A targeted label audit for the batch is "
            "recommended to determine scope."
        ),
        "root_cause_suggestions": json.dumps([
            "Operator Error / Human Factor",
            "Process Parameter Deviation",
            "Raw Material Non-Conformance"
        ]),
        "capa_recommendations": json.dumps([
            "Conduct targeted audit of printed labels from Batch PAN251205 production run",
            "Review labelling line printer settings and QC batch release label verification records",
            "Issue customer clarification letter confirming correct expiry date",
            "Implement enhanced label verification step — second person check on expiry date print",
            "Review label artwork change control procedure"
        ]),
        "complaint_summary": (
            "Minor labeling complaint from Sunrise Pharma Retail: Pantoprazole 40 mg EC tablets "
            "(Batch PAN251205) with incorrect expiry date printed on bottle label (Nov 2026 vs "
            "actual Nov 2027). No patient safety risk; product is within shelf life. Label audit "
            "and customer clarification letter in progress."
        ),
        "ai_risk_tier": "Minor",
        "status": "Closed",
    },

    # ─────────────────────────────── Seed 6 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00006",
        "complaint_source": "Pharmacy",
        "customer_name": "HealthFirst Chemists",
        "product_name": "Ciprofloxacin Tablets",
        "product_strength": "500 mg",
        "batch_lot_number": "CIP260115",
        "affected_quantity": "5 tablets",
        "manufacturing_date": date(2026, 1, 15),
        "expiry_date": date(2028, 1, 14),
        "originating_site_block": "Manufacturing",
        "impacted_npm": "Primary Packaging (Blister Pack)",
        "complaint_category": "Physical Defect",
        "complaint_description": (
            "A complaint was received from HealthFirst Chemists regarding 5 tablets of Ciprofloxacin "
            "500 mg, Batch CIP260115, found with visible chipping and capping defects on the tablet "
            "edges. The tablets appear structurally compromised, with fragments visible within the "
            "blister cavities. The matter has been escalated for tablet compression process review."
        ),
        "severity_suggested": "Major",
        "suggested_next_action": "Route to QA Investigation & Issue Replacement",
        "initial_risk_assessment": (
            "Tablet chipping and capping indicate a compression process or granulation quality issue. "
            "Potential for incorrect dose delivery if tablet fragments are not ingested. "
            "Batch investigation to determine scope and root cause; replacement product to be issued."
        ),
        "root_cause_suggestions": json.dumps([
            "Process Parameter Deviation",
            "Equipment Malfunction/Contamination",
            "Raw Material Non-Conformance"
        ]),
        "capa_recommendations": json.dumps([
            "Conduct visual inspection of retained samples from Batch CIP260115",
            "Review tablet compression machine settings (hardness, friability) for the batch",
            "Conduct friability and hardness testing on retained samples",
            "Investigate granulation moisture content records for the batch",
            "Issue replacement product to HealthFirst Chemists"
        ]),
        "complaint_summary": (
            "Physical defect complaint from HealthFirst Chemists: 5 Ciprofloxacin 500 mg tablets "
            "(Batch CIP260115) with visible chipping and capping defects. Assessed Major. QA "
            "investigation of compression process parameters initiated; customer replacement issued."
        ),
        "ai_risk_tier": "Major",
        "status": "Under Investigation",
    },

    # ─────────────────────────────── Seed 7 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00007",
        "complaint_source": "Distributor",
        "customer_name": "NovaPharm Wholesale Ltd.",
        "product_name": "Amlodipine Besylate API",
        "product_strength": "USP Grade",
        "batch_lot_number": "AML260420",
        "affected_quantity": "10 kg (2 HDPE Drums, 5 kg each)",
        "manufacturing_date": date(2026, 4, 20),
        "expiry_date": date(2028, 4, 19),
        "originating_site_block": "Warehouse/Storage",
        "impacted_npm": "Primary Packaging (HDPE Drum)",
        "complaint_category": "Potency Deviation",
        "complaint_description": (
            "A complaint was received from NovaPharm Wholesale Ltd. reporting out-of-specification "
            "assay results for Amlodipine Besylate API (USP Grade), Batch AML260420. Independent "
            "laboratory testing at the customer's site returned an assay of 96.2% w/w against the "
            "specification of 98.0–102.0%, indicating a potency deviation. Two HDPE drums (10 kg "
            "total) are implicated. The matter has been escalated for API quality investigation."
        ),
        "severity_suggested": "Critical",
        "suggested_next_action": "Laboratory investigation & manufacturing record review",
        "initial_risk_assessment": (
            "Potency deviation of 1.8% below specification limit in an API constitutes a Critical "
            "finding that may render all FDF products manufactured from this batch subpotent. "
            "Comprehensive re-testing using validated methods, storage condition review, and "
            "investigation of synthesis/purification records is required. Regulatory notification "
            "may be triggered depending on investigation findings."
        ),
        "root_cause_suggestions": json.dumps([
            "Storage/Transportation Mishandling",
            "Raw Material Non-Conformance",
            "Process Parameter Deviation"
        ]),
        "capa_recommendations": json.dumps([
            "Quarantine all units of Batch AML260420 and initiate API re-testing using validated assay method",
            "Review storage temperature and humidity records for the implicated drums",
            "Conduct comprehensive stability investigation with accelerated and real-time data review",
            "Notify all customers supplied with Batch AML260420 and issue hold instruction",
            "Conduct supplier audit and review Certificate of Analysis documentation",
            "Initiate regulatory reporting assessment"
        ]),
        "complaint_summary": (
            "Critical potency deviation reported by NovaPharm Wholesale for Amlodipine Besylate "
            "API (Batch AML260420): independent assay of 96.2% vs specification 98.0–102.0%. "
            "10 kg across 2 drums implicated. Full batch quarantine and retesting initiated. "
            "Regulatory notification assessment in progress."
        ),
        "ai_risk_tier": "Critical",
        "status": "CAPA Initiated",
    },

    # ─────────────────────────────── Seed 8 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00008",
        "complaint_source": "Email",
        "customer_name": "PharmaGen Research Laboratories",
        "product_name": "Ibuprofen Tablets",
        "product_strength": "400 mg",
        "batch_lot_number": "IBU260510",
        "affected_quantity": "2 bottles (200 tablets total)",
        "manufacturing_date": date(2026, 5, 10),
        "expiry_date": date(2028, 5, 9),
        "originating_site_block": "Packaging",
        "impacted_npm": "Primary Packaging (Bottle), Secondary Packaging (Carton)",
        "complaint_category": "Foreign Matter Contamination",
        "complaint_description": (
            "A complaint was received from PharmaGen Research Laboratories via email reporting fine "
            "white fibrous foreign material found intermixed with Ibuprofen Tablets 400 mg, Batch "
            "IBU260510, in two sealed bottles (200 tablets total). The foreign material is described "
            "as short white fibres, visible to the naked eye. The matter has been escalated for "
            "immediate laboratory identification of the foreign material."
        ),
        "severity_suggested": "Critical",
        "suggested_next_action": "Laboratory investigation & manufacturing record review",
        "initial_risk_assessment": (
            "Presence of unidentified fibrous foreign material in a finished oral solid dosage product "
            "is a Critical contamination event. The material may originate from garments, filter media, "
            "or packaging materials. Patient ingestion risk exists. Batch quarantine, comprehensive "
            "investigation, and regulatory escalation are mandatory."
        ),
        "root_cause_suggestions": json.dumps([
            "Environmental Control Failure (Humidity/Temperature)",
            "Operator Error / Human Factor",
            "Equipment Malfunction/Contamination"
        ]),
        "capa_recommendations": json.dumps([
            "Quarantine all distributed units of Batch IBU260510",
            "Submit foreign material sample for identification (FTIR, microscopy)",
            "Conduct manufacturing area inspection focusing on filtration equipment and personnel protective equipment",
            "Review environmental monitoring and cleanroom entry records for the batch",
            "Assess need for market recall based on investigation findings"
        ]),
        "complaint_summary": (
            "Critical foreign matter complaint from PharmaGen Research: white fibrous material "
            "found in Ibuprofen 400 mg (Batch IBU260510), 200 tablets across 2 bottles. Source "
            "suspected to be process-related. Batch quarantined; foreign material identification "
            "testing initiated. Regulatory escalation under assessment."
        ),
        "ai_risk_tier": "Critical",
        "status": "Under Investigation",
    },

    # ─────────────────────────────── Seed 9 ────────────────────────────────
    {
        "complaint_id": "CC-2026-00009",
        "complaint_source": "Phone",
        "customer_name": "Zenith Hospital Supply Co.",
        "product_name": "Furosemide Injection",
        "product_strength": "10 mg/mL (2 mL Ampoule)",
        "batch_lot_number": "FUR260201",
        "affected_quantity": "6 ampoules",
        "manufacturing_date": date(2026, 2, 1),
        "expiry_date": date(2027, 1, 31),
        "originating_site_block": "Distribution",
        "impacted_npm": "Primary Packaging (Ampoule/Vial)",
        "complaint_category": "Packaging Defect",
        "complaint_description": (
            "A complaint was received from Zenith Hospital Supply Co. via phone reporting 6 ampoules "
            "of Furosemide Injection 10 mg/mL (2 mL), Batch FUR260201, received with hairline cracks "
            "in the glass ampoule body, noted upon receipt at the hospital store. The ampoules were "
            "sealed and passed visual inspection at the time of dispatch. The damage is likely "
            "transit-related. The matter has been escalated for distribution packaging review."
        ),
        "severity_suggested": "Major",
        "suggested_next_action": "Route to QA Investigation & Issue Replacement",
        "initial_risk_assessment": (
            "Cracked ampoules constitute a sterility breach risk and must not be used. While the "
            "likely cause is distribution mishandling rather than a manufacturing defect, a thorough "
            "transit packaging assessment is required. Replacement product to be dispatched immediately. "
            "Investigation to determine if packaging design changes are warranted."
        ),
        "root_cause_suggestions": json.dumps([
            "Storage/Transportation Mishandling",
            "Primary Packaging Integrity Failure",
            "Process Parameter Deviation"
        ]),
        "capa_recommendations": json.dumps([
            "Issue replacement of 6 ampoules to Zenith Hospital Supply with same-day dispatch",
            "Investigate logistics provider handling records and transit conditions for the shipment",
            "Review secondary packaging (carton + divider) design for ampoule impact protection",
            "Conduct drop-test and vibration simulation on current packaging configuration",
            "Evaluate upgrade to moulded pulp or foam insert for ampoule protection"
        ]),
        "complaint_summary": (
            "Packaging defect complaint from Zenith Hospital Supply: 6 Furosemide Injection ampoules "
            "(Batch FUR260201) with hairline cracks suspected from transit damage. Replacement product "
            "dispatched. Transit packaging investigation initiated to determine if design modifications "
            "are required to prevent recurrence."
        ),
        "ai_risk_tier": "Major",
        "status": "Closed",
    },

    # ─────────────────────────────── Seed 10 ───────────────────────────────
    {
        "complaint_id": "CC-2026-00010",
        "complaint_source": "Email",
        "customer_name": "Eastern Formulations Pvt. Ltd.",
        "product_name": "Cefuroxime Axetil Tablets",
        "product_strength": "500 mg",
        "batch_lot_number": "CEF260618",
        "affected_quantity": "50 tablets (5 blister strips)",
        "manufacturing_date": date(2026, 6, 18),
        "expiry_date": date(2028, 6, 17),
        "originating_site_block": "Manufacturing",
        "impacted_npm": "Primary Packaging (Blister Pack)",
        "complaint_category": "Dissolution Failure",
        "complaint_description": (
            "A complaint was received from Eastern Formulations Pvt. Ltd. via email reporting "
            "dissolution test failure for Cefuroxime Axetil Tablets 500 mg, Batch CEF260618, "
            "identified during the customer's incoming quality control testing. The dissolution "
            "result at 45 minutes was 54% (IP specification: NLT 80%), indicating a significant "
            "dissolution failure. Fifty tablets from 5 blister strips were implicated. The matter "
            "has been escalated for urgent manufacturing process investigation."
        ),
        "severity_suggested": "Critical",
        "suggested_next_action": "Laboratory investigation & manufacturing record review",
        "initial_risk_assessment": (
            "Dissolution failure at 54% against an 80% specification indicates severely compromised "
            "bioavailability that would result in sub-therapeutic drug levels in patients. For an "
            "antibiotic like cefuroxime axetil, this could lead to treatment failure and antimicrobial "
            "resistance risk. Immediate batch quarantine and recall assessment are mandatory. Likely "
            "root causes include granulation binder changes, coating thickness deviation, or "
            "compression force variability."
        ),
        "root_cause_suggestions": json.dumps([
            "Process Parameter Deviation",
            "Raw Material Non-Conformance",
            "Operator Error / Human Factor"
        ]),
        "capa_recommendations": json.dumps([
            "Quarantine all units of Batch CEF260618 and initiate market recall assessment",
            "Conduct dissolution testing on retained samples from multiple points across the batch",
            "Review granulation endpoint (LOD), compression force and coating weight gain records",
            "Investigate raw material (HPMC, MCC) CoA and particle size distribution for the batch",
            "Notify regulatory authority and assess reportability",
            "Review and tighten in-process dissolution testing frequency in SOP"
        ]),
        "complaint_summary": (
            "Critical dissolution failure reported by Eastern Formulations for Cefuroxime Axetil "
            "500 mg (Batch CEF260618): in-house testing showed 54% dissolution vs NLT 80% specification. "
            "Risk of therapeutic failure in patients. Batch quarantined; regulatory notification "
            "assessment in progress. Manufacturing process investigation initiated."
        ),
        "ai_risk_tier": "Critical",
        "status": "Pending Triage",
    },
]


def seed():
    db = SessionLocal()
    try:
        # Check if already seeded
        existing = db.query(Complaint).filter(
            Complaint.complaint_id == "CC-2026-00001"
        ).first()
        if existing:
            print("Database already seeded. Skipping.")
            return

        for data in SEED_DATA:
            complaint = Complaint(**data)
            db.add(complaint)

        db.commit()
        print(f"✅ Successfully seeded {len(SEED_DATA)} complaint records.")
        print("Seeded complaint IDs:")
        for d in SEED_DATA:
            print(f"  • {d['complaint_id']} — {d['customer_name']} — {d['complaint_category']} — {d['severity_suggested']}")

    except Exception as e:
        db.rollback()
        print(f"❌ Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
