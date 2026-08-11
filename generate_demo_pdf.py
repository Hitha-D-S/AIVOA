"""
generate_demo_pdf.py — Generate a realistic PDF complaint report for demo Scenario B.

Run from the AIVOA root directory:
  cd backend
  python ../generate_demo_pdf.py

Requires: reportlab (included in requirements.txt)
Output:   ../demo_documents/scenario_b_api_contamination.pdf
"""
import os
import sys

# Adjust path if needed
script_dir = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(script_dir, "demo_documents", "scenario_b_api_contamination.pdf")

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
except ImportError:
    print("ERROR: reportlab not installed. Run: pip install reportlab")
    sys.exit(1)

os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Colors
DARK_BLUE   = colors.HexColor('#1E3A6E')
MEDIUM_BLUE = colors.HexColor('#2563EB')
LIGHT_GREY  = colors.HexColor('#F1F5F9')
RED         = colors.HexColor('#DC2626')
TEXT_COLOR  = colors.HexColor('#1E293B')

# Styles
styles = getSampleStyleSheet()

header_style = ParagraphStyle(
    'Header', parent=styles['Normal'],
    fontName='Helvetica-Bold', fontSize=11,
    textColor=DARK_BLUE, spaceAfter=2,
)

company_style = ParagraphStyle(
    'Company', parent=styles['Normal'],
    fontName='Helvetica-Bold', fontSize=14,
    textColor=DARK_BLUE, spaceAfter=4,
)

title_style = ParagraphStyle(
    'Title', parent=styles['Normal'],
    fontName='Helvetica-Bold', fontSize=12,
    textColor=colors.white, alignment=TA_CENTER,
    spaceAfter=0,
)

normal_style = ParagraphStyle(
    'Body', parent=styles['Normal'],
    fontName='Helvetica', fontSize=9,
    textColor=TEXT_COLOR, spaceAfter=4, leading=13,
)

bold_style = ParagraphStyle(
    'Bold', parent=normal_style,
    fontName='Helvetica-Bold',
)

section_style = ParagraphStyle(
    'Section', parent=styles['Normal'],
    fontName='Helvetica-Bold', fontSize=10,
    textColor=DARK_BLUE, spaceBefore=10, spaceAfter=4,
)

small_style = ParagraphStyle(
    'Small', parent=normal_style,
    fontSize=8, textColor=colors.HexColor('#64748B'),
)

def build():
    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=25*mm, rightMargin=25*mm,
        topMargin=20*mm, bottomMargin=20*mm,
    )

    story = []

    # ── Letterhead ──
    story.append(Paragraph("ABC FORMULATIONS LTD.", company_style))
    story.append(Paragraph(
        "Unit 7, Phase II Industrial Estate, Taloja, Navi Mumbai - 410208",
        small_style
    ))
    story.append(Paragraph(
        "Tel: +91 22 6789 1234 | quality@abcformulations.com | www.abcformulations.com",
        small_style
    ))
    story.append(Spacer(1, 4*mm))
    story.append(HRFlowable(width="100%", thickness=2, color=DARK_BLUE))
    story.append(Spacer(1, 3*mm))

    # ── Document title banner ──
    title_table = Table(
        [[Paragraph("FORMAL QUALITY COMPLAINT REPORT", title_style)]],
        colWidths=['100%'], rowHeights=[20]
    )
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), MEDIUM_BLUE),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROUNDEDCORNERS', [3, 3, 3, 3]),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 5*mm))

    # ── Reference block ──
    ref_data = [
        ["Complaint Reference:", "CC-2026-00154 (Internal: ABC-QC-2026-0089)"],
        ["Date of Complaint:",   "30 July 2026"],
        ["Date of Incident:",    "28 July 2026"],
        ["Priority:",            "CRITICAL"],
    ]
    ref_table = Table(ref_data, colWidths=[55*mm, None])
    ref_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (0,-1), DARK_BLUE),
        ('TEXTCOLOR', (1,3), (1,3), RED),
        ('FONTNAME', (1,3), (1,3), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [LIGHT_GREY, colors.white]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(ref_table)
    story.append(Spacer(1, 5*mm))

    # ── Section 1: Complainant ──
    story.append(Paragraph("1. COMPLAINANT DETAILS", section_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1')))
    story.append(Spacer(1, 2*mm))
    complainant_data = [
        ["Company:", "ABC Formulations Ltd."],
        ["Contact Person:", "Dr. Sunita Mehta, Head of Quality Control"],
        ["Email:", "s.mehta@abcformulations.com"],
        ["Telephone:", "+91 22 6789 1235"],
        ["Address:", "Unit 7, Phase II Industrial Estate, Taloja, Navi Mumbai - 410208"],
    ]
    ct = Table(complainant_data, colWidths=[50*mm, None])
    ct.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(ct)
    story.append(Spacer(1, 4*mm))

    # ── Section 2: Product Details ──
    story.append(Paragraph("2. PRODUCT / BATCH DETAILS", section_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1')))
    story.append(Spacer(1, 2*mm))
    product_data = [
        ["Product Name:", "Metformin Hydrochloride Active Pharmaceutical Ingredient"],
        ["Grade / Specification:", "IP / BP Grade"],
        ["Manufacturer:", "AIVOA Pharmaceutical Manufacturing Pvt. Ltd."],
        ["Batch / Lot Number:", "MFH260712A"],
        ["Invoice Number:", "INV-2026-04521"],
        ["Date of Manufacture:", "25 June 2026"],
        ["Date of Receipt:", "22 July 2026"],
        ["Quantity Received:", "25 kg in 1 HDPE Drum (Drum Serial: D-00421)"],
        ["CoA Reference:", "CoA-MFH260712A-V1"],
    ]
    pt = Table(product_data, colWidths=[55*mm, None])
    pt.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (1,3), (1,3), 'Helvetica-Bold'),
        ('TEXTCOLOR', (1,3), (1,3), MEDIUM_BLUE),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [LIGHT_GREY, colors.white]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(pt)
    story.append(Spacer(1, 4*mm))

    # ── Section 3: Complaint Description ──
    story.append(Paragraph("3. NATURE OF COMPLAINT", section_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1')))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        "During routine <b>incoming quality control inspection</b> of the above batch on 28 July 2026, "
        "our quality control analyst observed the presence of <b>foreign dark particles</b> intermixed "
        "within the API material inside the sealed HDPE drum.",
        normal_style
    ))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph("<b>Description of Foreign Matter Observed:</b>", bold_style))

    fm_data = [
        ["Appearance:", "Small dark-coloured irregular particles, approximately 0.5 – 2 mm in size"],
        ["Distribution:", "Scattered throughout the material; not localised to one region of the drum"],
        ["Estimated Count:", "Approximately 15–20 discrete particles visible upon initial inspection"],
        ["Drum Condition:", "HDPE drum factory seal was found intact upon receipt; no transit damage observed"],
    ]
    fmt = Table(fm_data, colWidths=[45*mm, None])
    fmt.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FEF2F2')),
        ('TEXTCOLOR', (0,0), (-1,-1), TEXT_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('BOX', (0,0), (-1,-1), 0.5, RED),
        ('LINEBELOW', (0,0), (-1,-2), 0.3, colors.HexColor('#FECACA')),
    ]))
    story.append(fmt)
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph(
        "The quality control team immediately quarantined the drum and retained representative samples "
        "for internal analytical testing. <b>No material from this batch has been used in any "
        "manufacturing process.</b>",
        normal_style
    ))
    story.append(Spacer(1, 4*mm))

    # ── Section 4: Impact ──
    story.append(Paragraph("4. IMPACT ASSESSMENT", section_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1')))
    story.append(Spacer(1, 2*mm))
    impact_items = [
        "The entire 25 kg consignment (1 HDPE Drum, Batch MFH260712A) has been quarantined.",
        "All related manufacturing processes have been placed on hold pending resolution.",
        "Our Regulatory Affairs department has been notified of this critical defect.",
        "This is classified as a CRITICAL quality defect with direct patient safety implications.",
    ]
    for item in impact_items:
        story.append(Paragraph(f"• {item}", normal_style))
    story.append(Spacer(1, 4*mm))

    # ── Section 5: Requested Actions ──
    story.append(Paragraph("5. REQUESTED CORRECTIVE ACTIONS", section_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CBD5E1')))
    story.append(Spacer(1, 2*mm))
    actions = [
        "Acknowledge this complaint in writing within 2 business days.",
        "Conduct a comprehensive investigation into the source of the foreign particulate matter.",
        "Provide a preliminary root cause assessment within 10 business days.",
        "Advise on the formal disposition of Batch MFH260712A.",
        "Issue a full CAPA (Corrective and Preventive Action) report upon investigation completion.",
        "Confirm whether other customer batches from the same manufacturing campaign are affected.",
    ]
    for i, action in enumerate(actions, 1):
        story.append(Paragraph(f"{i}. {action}", normal_style))
    story.append(Spacer(1, 6*mm))

    # ── Signature ──
    story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("<b>Dr. Sunita Mehta</b>", normal_style))
    story.append(Paragraph("Head of Quality Control | ABC Formulations Ltd.", normal_style))
    story.append(Paragraph("Date: 30 July 2026", small_style))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        "This document is a formal quality complaint under the supplier agreement. "
        "All information is confidential.",
        small_style
    ))

    doc.build(story)
    print(f"[SUCCESS] PDF generated: {output_path}")


if __name__ == "__main__":
    build()
