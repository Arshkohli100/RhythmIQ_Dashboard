from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import black, blue, red, Color, white, lightgrey
from reportlab.lib import units
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

BLUE_COLOR = Color(31/255, 58/255, 151/255) 
BOX_COLOR = Color(245/255, 245/255, 245/255)

def create_pdf_report(report_data, filename="ECG_Report.pdf"):
    # --- REGISTER HINDI FONT ---
    try:
        font_path = os.path.join(os.path.dirname(__file__), "Hindi.ttf")
        if os.path.exists(font_path):
            pdfmetrics.registerFont(TTFont('Hindi', font_path))
            hindi_font = 'Hindi'
        else:
            print("Warning: Hindi.ttf not found. Hindi text will not render correctly.")
            hindi_font = 'Helvetica'
    except:
        hindi_font = 'Helvetica'

    doc = SimpleDocTemplate(filename, pagesize=A4, 
                            leftMargin=15*units.mm, rightMargin=15*units.mm,
                            topMargin=15*units.mm, bottomMargin=15*units.mm)
    
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='MainTitle', fontSize=22, fontName='Helvetica-Bold', textColor=BLUE_COLOR, spaceAfter=15))
    styles.add(ParagraphStyle(name='SectionHead', fontSize=14, fontName='Helvetica-Bold', textColor=black, spaceBefore=10, spaceAfter=5))
    styles.add(ParagraphStyle(name='Feature', fontSize=10, fontName='Helvetica', textColor=black, leftIndent=5, leading=12))
    styles.add(ParagraphStyle(name='WarningText', fontSize=10, fontName='Helvetica-Bold', textColor=red))
    styles.add(ParagraphStyle(name='SmallItalic', fontSize=9, fontName='Helvetica-Oblique', textColor=black))
    styles.add(ParagraphStyle(name='HindiText', fontSize=12, fontName=hindi_font, textColor=black, leading=14))

    Story = []

    # Header
    Story.append(Paragraph("RhythmIQ: Clinical ECG Analysis", styles['MainTitle']))
    p_data = [
        ['Patient Name:', report_data.get('patient_name', 'N/A'), 'Patient ID:', report_data.get('patient_id', 'N/A')],
        ['Age/Gender:', f"{report_data.get('patient_age')} / {report_data.get('patient_gender')}", 'Date:', report_data.get('report_date')]
    ]
    t_info = Table(p_data, colWidths=[30*units.mm, 60*units.mm, 30*units.mm, 60*units.mm])
    t_info.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'), ('FONTSIZE', (0,0), (-1,-1), 10), ('TEXTCOLOR', (0,0), (0,-1), BLUE_COLOR), ('LINEBELOW', (0,0), (-1,-1), 1, lightgrey)
    ]))
    Story.append(t_info)
    Story.append(Spacer(1, 15))

    # Diagnosis
    Story.append(Paragraph(f"Interpretation: {report_data.get('primary_rhythm')}", styles['SectionHead']))
    
    # Vitals Table
    v_data = [
        ['Heart Rate', 'PR Interval', 'QRS Duration', 'QT / QTc'],
        [f"{report_data.get('HR_bpm')} bpm", f"{report_data.get('PR_ms')} ms", f"{report_data.get('QRS_ms')} ms", f"- / {report_data.get('QTc_ms')} ms"],
        ['P / QRS / T Axis', 'RV5 / SV1', 'RV5 + SV1', 'Interpretation'],
        [f"{report_data.get('p_axis')}/{report_data.get('Axis_deg')}/{report_data.get('t_axis')}°", 
         f"{report_data.get('rv5')} / {report_data.get('sv1')} mV", 
         f"{report_data.get('rv5_sv1_sum')} mV", 
         "Normal" if "Normal" in str(report_data.get('features_list')) else "Abnormal"]
    ]
    t_vitals = Table(v_data, colWidths=[45*units.mm]*4)
    t_vitals.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('BACKGROUND', (0,0), (-1,0), BLUE_COLOR), 
        ('TEXTCOLOR', (0,0), (-1,0), white), ('BACKGROUND', (0,2), (-1,2), lightgrey), ('GRID', (0,0), (-1,-1), 0.5, black)
    ]))
    Story.append(t_vitals)
    Story.append(Spacer(1, 15))

    # Waveform Image
    plot_path = report_data.get('plot_image_path')
    if plot_path and os.path.exists(plot_path):
        Story.append(Paragraph("ECG WAVEFORM ANALYSIS", styles['SectionHead']))
        im = Image(plot_path, width=170*units.mm, height=85*units.mm)
        Story.append(im)
        Story.append(Spacer(1, 10))

    # Features
    Story.append(Paragraph("FEATURES OF THIS ECG", styles['SectionHead']))
    for feat in report_data.get('features_list', []):
        Story.append(Paragraph(f"• {feat}", styles['Feature']))
    
    # Causes
    if report_data.get('causes_box'):
        for title, items in report_data['causes_box'].items():
            Story.append(Paragraph(f"Potential Etiologies: {title}", styles['WarningText']))
            for item in items: Story.append(Paragraph(f"- {item}", styles['Feature']))
            Story.append(Spacer(1, 5))

    # Note
    Story.append(Spacer(1, 15))
    note_str = "<b>CLINICAL NOTE:</b> " + " ".join(report_data.get('clinical_notes', []))
    Story.append(Paragraph(note_str, styles['Feature']))

    # --- HINDI REGIONAL SUMMARY ---
    Story.append(Spacer(1, 20))
    Story.append(Paragraph("Regional Summary (Hindi)", styles['SectionHead']))
    
    hindi = report_data.get('hindi_summary', {})
    if hindi:
        h_text = f"<b>निदान:</b> {hindi.get('diagnosis', '')}<br/>"
        h_text += "<b>निष्कर्ष:</b><br/>"
        for item in hindi.get('findings', []):
            h_text += f"• {item}<br/>"
        h_text += f"<br/><b>नोट:</b> {hindi.get('note', '')}"
        
        # Render Hindi text in a box
        t_hindi = Table([[Paragraph(h_text, styles['HindiText'])]], colWidths=[180*units.mm])
        t_hindi.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), Color(255/255, 250/255, 240/255)), 
            ('BOX', (0,0), (-1,-1), 0.5, Color(255/255, 165/255, 0/255)), 
            ('PADDING', (0,0), (-1,-1), 10)
        ]))
        Story.append(t_hindi)
    # -----------------------------

    try: doc.build(Story)
    except Exception as e: print(f"PDF Error: {e}")