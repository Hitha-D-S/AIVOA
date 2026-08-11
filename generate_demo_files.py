"""
generate_demo_files.py — Creates complaint_sample.pdf and complaint_sample.docx
for the AIVOA demo recording.
Run from the project root: python generate_demo_files.py
"""
import os

DEMO_DIR = os.path.join(os.path.dirname(__file__), "demo-files")
os.makedirs(DEMO_DIR, exist_ok=True)

# ── PDF ──────────────────────────────────────────────────────────────────────
def create_pdf():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

    path = os.path.join(DEMO_DIR, "complaint_sample.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'Title2', parent=styles['Heading1'],
        fontSize=14, textColor=colors.HexColor('#1a1a2e'),
        spaceAfter=6,
    )
    sub_style = ParagraphStyle(
        'Sub', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#555555'),
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        'Body2', parent=styles['Normal'],
        fontSize=10, leading=16,
        textColor=colors.HexColor('#1a1a2e'),
        spaceAfter=8,
    )
    label_style = ParagraphStyle(
        'Label', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#4F8EF7'),
        fontName='Helvetica-Bold',
    )

    story = []

    # Header banner table
    header_data = [[
        Paragraph("AIVOA Pharma QMS", ParagraphStyle('H', parent=styles['Normal'], fontSize=11, fontName='Helvetica-Bold', textColor=colors.white)),
        Paragraph("CUSTOMER COMPLAINT REPORT", ParagraphStyle('H2', parent=styles['Normal'], fontSize=11, fontName='Helvetica-Bold', textColor=colors.white, alignment=2)),
    ]]
    header_table = Table(header_data, colWidths=[9*cm, 9*cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.white),
        ('PADDING', (0,0), (-1,-1), 10),
        ('ROUNDEDCORNERS', [4]),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.5*cm))

    story.append(Paragraph("API Contamination — Batch API-FG-2026-0318", title_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#4F8EF7')))
    story.append(Spacer(1, 0.3*cm))

    # Details table
    details = [
        ["Complainant:", "Ms. Rekha Krishnamurthy, QA Manager"],
        ["Facility:", "SunPharma Formulations Unit, Hyderabad"],
        ["Date of Complaint:", "06 August 2026"],
        ["Product:", "Metformin HCl Tablets 1000 mg (Extended Release)"],
        ["Batch No.:", "API-FG-2026-0318"],
        ["Manufacturing Date:", "January 2026"],
        ["Expiry Date:", "December 2027"],
        ["Qty Affected:", "5,000 tablets (25 kg bulk)"],
    ]
    tbl = Table(details, colWidths=[4.5*cm, 13.5*cm])
    tbl.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (0,-1), colors.HexColor('#4F8EF7')),
        ('TEXTCOLOR', (1,0), (1,-1), colors.HexColor('#1a1a2e')),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f0f4ff')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.HexColor('#f0f4ff'), colors.white]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#c5cbe8')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph("Complaint Description", label_style))
    story.append(Spacer(1, 0.15*cm))
    story.append(Paragraph(
        "During in-process quality control testing of Metformin HCl Extended Release Tablets (Batch API-FG-2026-0318) "
        "at our Hyderabad formulation facility, our QC laboratory detected an unexpected peak in the HPLC assay profile "
        "corresponding to an unknown impurity at 0.23% w/w — significantly exceeding the ICH Q3A limit of 0.10% for "
        "unspecified impurities in oral solid dosage forms. "
        "Initial investigation suggests possible cross-contamination from the preceding batch of Glibenclamide 5 mg "
        "tablets produced on the same granulation equipment line (Line 4B), as the cleaning validation log shows a "
        "deviation flag raised by the line operator on 14 January 2026 that was not formally closed. "
        "We have placed the full batch on quarantine hold and suspended distribution. We request an urgent root cause "
        "investigation, assessment of patient safety risk, and guidance on regulatory notification obligations under "
        "Schedule M of the Drugs and Cosmetics Act.",
        body_style,
    ))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Reported by:", label_style))
    story.append(Paragraph("Ms. Rekha Krishnamurthy (M.Pharm, QA) — rekha.krishnamurthy@sunpharma-hyd.in", sub_style))
    story.append(Spacer(1, 0.3*cm))

    # Severity notice
    sev_data = [["⚠  PRELIMINARY SEVERITY: CRITICAL — Potential patient safety risk. Immediate investigation required."]]
    sev_tbl = Table(sev_data, colWidths=[18*cm])
    sev_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#fff3cd')),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor('#856404')),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('PADDING', (0,0), (-1,-1), 8),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#ffc107')),
    ]))
    story.append(sev_tbl)

    doc.build(story)
    print(f"[OK] PDF created: {path}")


# ── DOCX ─────────────────────────────────────────────────────────────────────
def create_docx():
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    path = os.path.join(DEMO_DIR, "complaint_sample.docx")
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # Title
    title = doc.add_heading("CUSTOMER COMPLAINT REPORT", level=1)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.runs[0]
    run.font.color.rgb = RGBColor(0x1A, 0x23, 0x7E)
    run.font.size = Pt(16)

    sub = doc.add_paragraph("AIVOA Pharma QMS · Complaint Reference: DEMO-DOCX-001")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].font.size = Pt(9)
    sub.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    doc.add_paragraph()

    # Subject line
    subj = doc.add_paragraph()
    subj.add_run("Subject: ").bold = True
    subj.add_run("Packaging Defect — Missing Patient Information Leaflet (PIL)")
    subj.runs[0].font.color.rgb = RGBColor(0x4F, 0x8E, 0xF7)

    doc.add_paragraph()

    # Details table
    table = doc.add_table(rows=8, cols=2)
    table.style = 'Table Grid'
    details = [
        ("Complainant", "Mr. Thomas Varghese, Logistics Manager"),
        ("Facility", "Apollo Pharmacy Distribution Hub, Chennai"),
        ("Complaint Date", "07 August 2026"),
        ("Product", "Atorvastatin Calcium Tablets 40 mg"),
        ("Batch / Lot No.", "ATR-MFG-0826-112"),
        ("Manufacturing Date", "February 2026"),
        ("Expiry Date", "January 2028"),
        ("Quantity Affected", "450 retail cartons (5,400 tablets)"),
    ]
    for i, (label, value) in enumerate(details):
        row = table.rows[i]
        row.cells[0].text = label
        row.cells[1].text = value
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0x4F, 0x8E, 0xF7)
        for cell in row.cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9)

    doc.add_paragraph()

    # Complaint body
    h = doc.add_heading("Complaint Description", level=2)
    h.runs[0].font.color.rgb = RGBColor(0x1A, 0x23, 0x7E)

    body = doc.add_paragraph(
        "During routine stock replenishment checks at our Chennai distribution hub on 07 August 2026, "
        "our team identified that 450 retail cartons of Atorvastatin Calcium Tablets 40 mg (Batch ATR-MFG-0826-112) "
        "were received without the mandatory Patient Information Leaflet (PIL) enclosed inside the secondary packaging. "
        "The PIL is a regulatory requirement under Schedule D of the Drugs and Cosmetics Rules 1945 and its omission "
        "constitutes a labelling and packaging non-conformance. "
        "A sample check of 30 cartons confirmed 100% PIL absence in this batch. The cartons are otherwise sealed "
        "correctly with intact tamper-evident strips, and no physical damage or contamination has been observed. "
        "We request the manufacturer to investigate the root cause of the PIL omission at the packaging line, "
        "arrange for replacement of affected stock, and provide a formal CAPA report. "
        "All 450 cartons have been held at our facility pending resolution and have not been distributed to retail outlets."
    )
    body.runs[0].font.size = Pt(10)

    doc.add_paragraph()

    # Signature
    sig = doc.add_paragraph()
    sig.add_run("Reported by: ").bold = True
    sig.add_run("Mr. Thomas Varghese (B.Pharm) | Logistics & QA Compliance, Apollo Pharmacy Chennai")
    sig.runs[0].font.size = Pt(9)
    sig.runs[1].font.size = Pt(9)

    contact = doc.add_paragraph()
    contact.add_run("Contact: ").bold = True
    contact.add_run("t.varghese@apollopharma-chn.in | +91-44-9988-7766")
    contact.runs[0].font.size = Pt(9)
    contact.runs[1].font.size = Pt(9)

    doc.add_paragraph()

    # Footer note
    note = doc.add_paragraph(
        "Note: This complaint has been flagged as MAJOR severity per WHO GMP Guidelines. "
        "A formal response and CAPA submission is expected within 10 working days."
    )
    note.runs[0].font.size = Pt(8)
    note.runs[0].font.italic = True
    note.runs[0].font.color.rgb = RGBColor(0x85, 0x64, 0x04)

    doc.save(path)
    print(f"[OK] DOCX created: {path}")


if __name__ == "__main__":
    print("Generating demo complaint files...")
    create_pdf()
    create_docx()
    print("\n[DONE] All demo files ready in demo-files/")
