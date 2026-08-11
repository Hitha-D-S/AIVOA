"""
generate_demo_docx.py — Creates a Word document (.docx) complaint for demo purposes.
Scenario C: Tablet hardness deviation complaint from a hospital pharmacy.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_docx_complaint():
    doc = Document()

    # Title
    title = doc.add_heading('HOSPITAL PHARMACY QUALITY COMPLAINT', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph('')

    # Header info table
    table = doc.add_table(rows=6, cols=2)
    table.style = 'Table Grid'
    headers = [
        ('Complaint Reference:', 'HP-QC-2026-0312'),
        ('Date of Complaint:', '05 August 2026'),
        ('Submitted By:', 'City General Hospital – Pharmacy Department'),
        ('Contact Person:', 'Ms. Priya Sharma, Chief Pharmacist'),
        ('Email:', 'pharmacy@citygeneralhospital.org'),
        ('Phone:', '+91 44 2819 7600'),
    ]
    for i, (label, value) in enumerate(headers):
        row = table.rows[i]
        row.cells[0].text = label
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[1].text = value

    doc.add_paragraph('')

    # Subject
    subj = doc.add_heading('SUBJECT: Tablet Hardness Deviation & Friability Issue — Metoprolol Succinate SR 50mg', level=2)

    doc.add_paragraph('')

    # Section 1
    doc.add_heading('1. PRODUCT INFORMATION', level=3)
    prod_table = doc.add_table(rows=8, cols=2)
    prod_table.style = 'Table Grid'
    prod_info = [
        ('Product Name:', 'Metoprolol Succinate Extended-Release Tablets'),
        ('Strength:', '50 mg'),
        ('Batch / Lot Number:', 'MTS260718B'),
        ('Manufacturing Date:', 'July 2026'),
        ('Expiry Date:', 'June 2028'),
        ('Quantity Affected:', '500 tablets (10 blister packs × 50 tablets)'),
        ('Manufacturer:', 'AIVOA Pharmaceutical Manufacturing Pvt. Ltd.'),
        ('Date of Receipt:', '01 August 2026'),
    ]
    for i, (label, value) in enumerate(prod_info):
        row = prod_table.rows[i]
        row.cells[0].text = label
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[1].text = value

    doc.add_paragraph('')

    # Section 2
    doc.add_heading('2. NATURE OF COMPLAINT', level=3)
    doc.add_paragraph(
        'During routine dispensing at our hospital pharmacy, nursing staff reported that '
        'Metoprolol Succinate SR 50mg tablets from Batch MTS260718B were crumbling or breaking '
        'spontaneously when removed from blister packs. This is highly unusual for a sustained-release tablet, '
        'which should have sufficient hardness to maintain its extended-release matrix integrity.'
    )
    doc.add_paragraph(
        'Our pharmacist inspected 5 blister packs from the batch and observed the following:'
    )

    # Bullet points
    observations = [
        'Approximately 30% of tablets showed visible cracks along the tablet edge.',
        'Several tablets crumbled partially when pressed lightly with a finger.',
        'No visible signs of moisture damage or improper storage were found.',
        'Blister pack seals were intact on all affected packs.',
        'The lot was stored at 25°C / 60% RH as per label instructions.',
    ]
    for obs in observations:
        p = doc.add_paragraph(obs, style='List Bullet')

    doc.add_paragraph('')

    # Section 3
    doc.add_heading('3. PATIENT SAFETY CONCERN', level=3)
    doc.add_paragraph(
        'Metoprolol Succinate SR is a critical cardiac medication used for hypertension and heart failure management. '
        'A friable or broken sustained-release tablet poses a MAJOR patient safety risk because:'
    )
    risks = [
        'A crushed SR tablet releases the full dose immediately (dose dumping), risking acute hypotension.',
        'Patients may unknowingly ingest broken tablets believing the medication is functioning correctly.',
        'We have flagged this with our cardiology department and placed the batch on hold.',
    ]
    for risk in risks:
        doc.add_paragraph(risk, style='List Bullet')

    doc.add_paragraph('')

    # Section 4
    doc.add_heading('4. COMPLAINT CATEGORY', level=3)
    doc.add_paragraph('Category: Physical Defect — Tablet Hardness / Friability Deviation')
    doc.add_paragraph('Severity Assessment (Preliminary): MAJOR')

    doc.add_paragraph('')

    # Section 5
    doc.add_heading('5. REQUESTED ACTIONS', level=3)
    actions = [
        'Immediate acknowledgement of this complaint within 24 hours.',
        'Root cause investigation into the tablet hardness deviation.',
        'Batch recall consideration if investigation confirms systematic defect.',
        'Replacement supply of an alternate batch of Metoprolol Succinate SR 50mg.',
        'CAPA report within 15 business days.',
    ]
    for i, action in enumerate(actions, 1):
        doc.add_paragraph(f'{i}. {action}')

    doc.add_paragraph('')

    # Section 6
    doc.add_heading('6. REGULATORY CONTEXT', level=3)
    doc.add_paragraph(
        'This complaint is being documented in accordance with our hospital\'s pharmacovigilance obligations '
        'and will be reported to CDSCO (Central Drugs Standard Control Organisation) if investigation '
        'confirms a systematic manufacturing defect.'
    )

    doc.add_paragraph('')

    # Signature
    doc.add_paragraph('─' * 60)
    doc.add_paragraph('Signed,')
    doc.add_paragraph('')
    sig = doc.add_paragraph('Ms. Priya Sharma')
    sig.runs[0].bold = True
    doc.add_paragraph('Chief Pharmacist')
    doc.add_paragraph('City General Hospital')
    doc.add_paragraph('Chennai – 600010')
    doc.add_paragraph('Date: 05 August 2026')

    output_path = os.path.join(
        os.path.dirname(__file__),
        'demo_documents',
        'scenario_c_hospital_tablet_hardness.docx'
    )
    doc.save(output_path)
    print(f'DOCX complaint saved: {output_path}')


if __name__ == '__main__':
    create_docx_complaint()
