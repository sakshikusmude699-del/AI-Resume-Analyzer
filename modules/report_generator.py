# modules/report_generator.py
# Generates a downloadable PDF analysis report using ReportLab

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
from datetime import datetime


# ── Color palette ──────────────────────────────────────────────────────────
PURPLE      = colors.HexColor('#6C63FF')
CYAN        = colors.HexColor('#4CC9F0')
GREEN       = colors.HexColor('#00C896')
YELLOW      = colors.HexColor('#FFB700')
RED         = colors.HexColor('#FF6B6B')
DARK_BG     = colors.HexColor('#0D1117')
CARD_BG     = colors.HexColor('#161B22')
TEXT_MAIN   = colors.HexColor('#E0E0E0')
TEXT_MUTED  = colors.HexColor('#8B949E')
WHITE       = colors.white
BLACK       = colors.HexColor('#0D1117')


def _score_color(score: float):
    if score >= 70: return GREEN
    if score >= 40: return YELLOW
    return RED


def _score_label(score: float) -> str:
    if score >= 70: return "Excellent"
    if score >= 40: return "Average"
    return "Poor"


def generate_pdf_report(
    resume_filename: str,
    contact_info: dict,
    ats_result: dict,
    match_percentage: float,
    resume_skills: list,
    job_skills: list,
    matched_skills: list,
    missing_skills: list,
    sections: dict,
    recommendations: list,
    resume_summary: str,
    word_count: int,
) -> bytes:
    """
    Build and return a styled PDF report as bytes.

    Returns:
        PDF file as bytes (ready for st.download_button)
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
        title="AI Resume Analysis Report"
    )

    styles = getSampleStyleSheet()
    story = []

    # ── Helper styles ──────────────────────────────────────────────────────
    def H1(text):
        s = ParagraphStyle('h1', fontSize=22, textColor=WHITE, spaceAfter=6,
                           fontName='Helvetica-Bold', alignment=TA_CENTER)
        return Paragraph(text, s)

    def H2(text):
        s = ParagraphStyle('h2', fontSize=13, textColor=PURPLE, spaceAfter=4,
                           spaceBefore=14, fontName='Helvetica-Bold')
        return Paragraph(text, s)

    def Body(text, color=None):
        s = ParagraphStyle('body', fontSize=9, textColor=color or TEXT_MAIN,
                           spaceAfter=3, leading=14, fontName='Helvetica')
        return Paragraph(text, s)

    def Small(text, color=None):
        s = ParagraphStyle('small', fontSize=8, textColor=color or TEXT_MUTED,
                           spaceAfter=2, fontName='Helvetica')
        return Paragraph(text, s)

    def HR():
        return HRFlowable(width="100%", thickness=0.5,
                          color=colors.HexColor('#30363D'), spaceAfter=8, spaceBefore=4)

    # ── HEADER BANNER ──────────────────────────────────────────────────────
    header_data = [[
        Paragraph('<font color="#FFFFFF"><b>⚡ AI Resume Analyzer</b></font><br/>'
                  '<font color="#8B949E" size="9">ATS Compatibility Report</font>',
                  ParagraphStyle('hdr', fontSize=16, fontName='Helvetica-Bold',
                                 textColor=WHITE, leading=22)),
        Paragraph(f'<font color="#8B949E" size="8">Generated: {datetime.now().strftime("%d %b %Y, %I:%M %p")}</font>',
                  ParagraphStyle('date', fontSize=8, textColor=TEXT_MUTED,
                                 alignment=1, fontName='Helvetica'))
    ]]
    header_table = Table(header_data, colWidths=[12*cm, 5*cm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), DARK_BG),
        ('ROWPADDING', (0,0), (-1,-1), 14),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROUNDEDCORNERS', [8]),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 14))

    # ── RESUME FILE NAME ───────────────────────────────────────────────────
    story.append(Body(f'📄  <b>Resume:</b>  {resume_filename}', TEXT_MUTED))
    story.append(HR())

    # ── SCORE SUMMARY ROW ─────────────────────────────────────────────────
    ats_score = ats_result["ats_score"]
    sc = _score_color(ats_score)

    score_data = [
        [
            Paragraph(f'<font color="{sc.hexval()}" size="26"><b>{ats_score}</b></font>'
                      f'<font color="#8B949E" size="10">/100</font>',
                      ParagraphStyle('sc', fontSize=26, fontName='Helvetica-Bold',
                                     alignment=TA_CENTER)),
            Paragraph(f'<font color="#4CC9F0" size="22"><b>{match_percentage:.1f}%</b></font>',
                      ParagraphStyle('mc', fontSize=22, fontName='Helvetica-Bold',
                                     alignment=TA_CENTER)),
            Paragraph(f'<font color="#00C896" size="22"><b>{len(matched_skills)}</b></font>',
                      ParagraphStyle('ms', fontSize=22, fontName='Helvetica-Bold',
                                     alignment=TA_CENTER)),
            Paragraph(f'<font color="#FF6B6B" size="22"><b>{len(missing_skills)}</b></font>',
                      ParagraphStyle('mis', fontSize=22, fontName='Helvetica-Bold',
                                     alignment=TA_CENTER)),
        ],
        [
            Small('ATS Score', TEXT_MUTED),
            Small('Job Match', TEXT_MUTED),
            Small('Skills Matched', TEXT_MUTED),
            Small('Skills Missing', TEXT_MUTED),
        ]
    ]
    # Center each small label
    for cell in score_data[1]:
        cell.style.alignment = TA_CENTER

    score_table = Table(score_data, colWidths=[4.25*cm]*4)
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
        ('ROWPADDING', (0,0), (-1,-1), 10),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEAFTER', (0,0), (2,1), 0.5, colors.HexColor('#30363D')),
        ('ROUNDEDCORNERS', [6]),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 14))

    # ── ATS SCORE BREAKDOWN ───────────────────────────────────────────────
    story.append(H2('ATS Score Breakdown'))
    comp_data = [['Component', 'Weight', 'Your Score', 'Points']]
    weight_map = {
        'Skills Match': 0.40, 'Keyword Density': 0.20,
        'Experience': 0.20,   'Projects': 0.10, 'Education': 0.10
    }
    for label, pts in ats_result['components'].items():
        clean = label.split(' (')[0]
        w = weight_map.get(clean, 0.20)
        raw = round(pts / w, 1) if w else 0
        comp_data.append([clean, f'{int(w*100)}%', f'{raw}/100', f'{pts:.1f} pts'])

    comp_table = Table(comp_data, colWidths=[7*cm, 2.5*cm, 3.5*cm, 4*cm])
    comp_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PURPLE),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,1), (-1,-1), CARD_BG),
        ('TEXTCOLOR', (0,1), (-1,-1), TEXT_MAIN),
        ('ROWPADDING', (0,0), (-1,-1), 7),
        ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#30363D')),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(comp_table)
    story.append(Spacer(1, 10))

    # ── CONTACT INFO ──────────────────────────────────────────────────────
    story.append(H2('Candidate Information'))
    contact_data = [
        ['Name', contact_info.get('name', 'N/A')],
        ['Email', contact_info.get('email', 'N/A')],
        ['Phone', contact_info.get('phone', 'N/A')],
        ['LinkedIn', contact_info.get('linkedin', 'N/A')],
        ['Word Count', str(word_count)],
    ]
    contact_table = Table(contact_data, colWidths=[4*cm, 13*cm])
    contact_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#161B22')),
        ('BACKGROUND', (1,0), (1,-1), CARD_BG),
        ('TEXTCOLOR', (0,0), (0,-1), TEXT_MUTED),
        ('TEXTCOLOR', (1,0), (1,-1), TEXT_MAIN),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('ROWPADDING', (0,0), (-1,-1), 7),
        ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#30363D')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(contact_table)
    story.append(Spacer(1, 10))

    # ── SECTION DETECTION ─────────────────────────────────────────────────
    story.append(H2('Resume Sections Detected'))
    section_labels = {
        'summary': 'Professional Summary', 'experience': 'Work Experience',
        'education': 'Education',          'skills': 'Skills Section',
        'projects': 'Projects',            'certifications': 'Certifications',
    }
    sec_data = [['Section', 'Status']]
    for key, lbl in section_labels.items():
        found = sections.get(key, False)
        status = '✓  Present' if found else '✗  Not detected'
        sec_data.append([lbl, status])

    sec_table = Table(sec_data, colWidths=[10*cm, 7*cm])
    sec_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PURPLE),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,1), (-1,-1), CARD_BG),
        ('TEXTCOLOR', (0,1), (-1,-1), TEXT_MAIN),
        ('ROWPADDING', (0,0), (-1,-1), 7),
        ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#30363D')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(sec_table)
    story.append(Spacer(1, 10))

    # ── SKILL ANALYSIS ────────────────────────────────────────────────────
    story.append(H2('Skill Analysis'))

    # Matched skills
    story.append(Body(f'<b><font color="#00C896">✓ Matched Skills ({len(matched_skills)})</font></b>'))
    if matched_skills:
        story.append(Body('  ·  '.join(matched_skills)))
    else:
        story.append(Small('No matching skills found.', RED))
    story.append(Spacer(1, 6))

    # Missing skills
    story.append(Body(f'<b><font color="#FF6B6B">✗ Missing Skills ({len(missing_skills)})</font></b>'))
    if missing_skills:
        story.append(Body('  ·  '.join(missing_skills)))
    else:
        story.append(Small('No skill gaps — great coverage!', GREEN))
    story.append(Spacer(1, 6))

    # All resume skills
    story.append(Body(f'<b><font color="#a78bfa">All Resume Skills ({len(resume_skills)})</font></b>'))
    if resume_skills:
        story.append(Body('  ·  '.join(resume_skills)))
    story.append(Spacer(1, 10))

    # ── RESUME SUMMARY ────────────────────────────────────────────────────
    story.append(H2('AI-Generated Resume Summary'))
    summary_table = Table([[Body(f'<i>{resume_summary}</i>', TEXT_MAIN)]],
                          colWidths=[17*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
        ('LEFTPADDING', (0,0), (-1,-1), 14),
        ('RIGHTPADDING', (0,0), (-1,-1), 14),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('LINEAFTER', (0,0), (0,-1), 3, PURPLE),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 10))

    # ── RECOMMENDATIONS ───────────────────────────────────────────────────
    story.append(H2(f'Recommendations ({len(recommendations)})'))
    priority_colors = {
        'Critical': RED, 'High': YELLOW, 'Medium': CYAN, 'Low': GREEN
    }
    for rec in recommendations:
        pc = priority_colors.get(rec['priority'], CYAN)
        rec_data = [[
            Paragraph(f'<font color="{pc.hexval()}"><b>{rec["icon"]} {rec["priority"].upper()}</b></font>  '
                      f'<b>{rec["title"]}</b>',
                      ParagraphStyle('rt', fontSize=9, fontName='Helvetica-Bold',
                                     textColor=TEXT_MAIN, spaceAfter=4)),
        ], [
            Body(rec['description'], TEXT_MUTED)
        ]]
        rec_table = Table(rec_data, colWidths=[17*cm])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
            ('LEFTPADDING', (0,0), (-1,-1), 12),
            ('RIGHTPADDING', (0,0), (-1,-1), 12),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LINEAFTER', (0,0), (0,-1), 3, pc),
            ('ROUNDEDCORNERS', [4]),
        ]))
        story.append(rec_table)
        story.append(Spacer(1, 5))

    # ── FOOTER ────────────────────────────────────────────────────────────
    story.append(Spacer(1, 14))
    story.append(HR())
    story.append(Small(
        'Generated by ⚡ AI Resume Analyzer · For informational purposes only · '
        'Results vary based on actual ATS system configurations.',
        TEXT_MUTED
    ))

    doc.build(story)
    return buffer.getvalue()
