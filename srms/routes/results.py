from flask import Blueprint, render_template, make_response
from flask_login import login_required
from models import Student, Subject, Result
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
import io

results_bp = Blueprint('results', __name__, url_prefix='/result')

def build_result_data(student):
    results  = Result.query.filter_by(student_id=student.id).all()
    subjects = {s.id: s for s in Subject.query.all()}
    rows = []
    total_obtained = 0
    total_possible = 0
    total_gp       = 0
    all_pass        = True

    for r in results:
        subj = subjects.get(r.subject_id)
        if not subj:
            continue
        pct = round((r.marks_obtained / subj.total_marks) * 100, 1) if subj.total_marks else 0
        rows.append({
            'subject':  subj.name,
            'obtained': r.marks_obtained,
            'total':    subj.total_marks,
            'pct':      pct,
            'grade':    r.grade,
            'gp':       r.grade_points,
            'status':   r.status,
        })
        total_obtained += r.marks_obtained
        total_possible += subj.total_marks
        total_gp       += r.grade_points
        if r.status == 'Fail':
            all_pass = False

    overall_pct = round((total_obtained / total_possible * 100) if total_possible else 0, 1)
    gpa         = round(total_gp / len(rows), 2) if rows else 0.0
    overall_status = 'PASS' if (all_pass and rows) else 'FAIL'
    return rows, total_obtained, total_possible, overall_pct, gpa, overall_status

@results_bp.route('/<int:student_id>')
@login_required
def view(student_id):
    student = Student.query.get_or_404(student_id)
    rows, obtained, possible, pct, gpa, status = build_result_data(student)
    return render_template('results/view.html',
        student=student, rows=rows,
        obtained=obtained, possible=possible,
        pct=pct, gpa=gpa, status=status
    )

@results_bp.route('/<int:student_id>/pdf')
@login_required
def pdf(student_id):
    student = Student.query.get_or_404(student_id)
    rows, obtained, possible, pct, gpa, status = build_result_data(student)

    buffer = io.BytesIO()
    doc    = SimpleDocTemplate(buffer, pagesize=A4,
                               leftMargin=2*cm, rightMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story  = []

    # ── Header
    title_style = ParagraphStyle('title', fontSize=20, alignment=TA_CENTER,
                                 textColor=colors.HexColor('#1E5FA3'), spaceAfter=4,
                                 fontName='Helvetica-Bold')
    sub_style   = ParagraphStyle('sub', fontSize=11, alignment=TA_CENTER,
                                 textColor=colors.grey, spaceAfter=16)
    story.append(Paragraph("FYP HUB ACADEMY", title_style))
    story.append(Paragraph("Student Result Card", sub_style))

    # ── Student info table
    info = [
        ['Name:',        student.name,        'Roll No:',    student.roll_number],
        ['Class:',       student.class_name,   'Section:',    student.section or '—'],
        ['Date of Birth:',student.date_of_birth or '—', 'Contact:', student.contact or '—'],
    ]
    info_tbl = Table(info, colWidths=[3.5*cm, 6*cm, 3.5*cm, 6*cm])
    info_tbl.setStyle(TableStyle([
        ('FONTNAME',  (0,0),(-1,-1), 'Helvetica'),
        ('FONTSIZE',  (0,0),(-1,-1), 10),
        ('FONTNAME',  (0,0),(0,-1),  'Helvetica-Bold'),
        ('FONTNAME',  (2,0),(2,-1),  'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0),(0,-1),  colors.HexColor('#1E5FA3')),
        ('TEXTCOLOR', (2,0),(2,-1),  colors.HexColor('#1E5FA3')),
        ('BOTTOMPADDING', (0,0),(-1,-1), 6),
    ]))
    story.append(info_tbl)
    story.append(Spacer(1, 0.4*cm))

    # ── Marks table
    header = ['Subject', 'Marks Obtained', 'Total Marks', 'Percentage', 'Grade', 'Status']
    data   = [header]
    for r in rows:
        data.append([
            r['subject'], str(r['obtained']), str(r['total']),
            f"{r['pct']}%", r['grade'], r['status']
        ])

    col_w = [6.5*cm, 3*cm, 3*cm, 3*cm, 2*cm, 2.5*cm]
    marks_tbl = Table(data, colWidths=col_w)
    style = TableStyle([
        ('BACKGROUND',    (0,0), (-1,0),  colors.HexColor('#1E5FA3')),
        ('TEXTCOLOR',     (0,0), (-1,0),  colors.white),
        ('FONTNAME',      (0,0), (-1,0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 9),
        ('ALIGN',         (1,0), (-1,-1), 'CENTER'),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [colors.HexColor('#EBF3FB'), colors.white]),
        ('GRID',          (0,0), (-1,-1), 0.4, colors.HexColor('#CCCCCC')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
    ])
    # Color fail cells red
    for i, r in enumerate(rows, start=1):
        if r['status'] == 'Fail':
            style.add('TEXTCOLOR', (5,i), (5,i), colors.red)
    marks_tbl.setStyle(style)
    story.append(marks_tbl)
    story.append(Spacer(1, 0.5*cm))

    # ── Summary
    status_color = colors.HexColor('#198754') if status == 'PASS' else colors.HexColor('#DC3545')
    summary_data = [
        ['Total Marks Obtained:', f"{obtained} / {possible}",
         'Overall Percentage:', f"{pct}%"],
        ['GPA:', f"{gpa:.2f} / 4.00",
         'Final Result:', status],
    ]
    sum_tbl = Table(summary_data, colWidths=[5*cm, 4*cm, 5*cm, 4*cm])
    sum_tbl.setStyle(TableStyle([
        ('FONTNAME',  (0,0),(-1,-1), 'Helvetica'),
        ('FONTSIZE',  (0,0),(-1,-1), 10),
        ('FONTNAME',  (0,0),(0,-1),  'Helvetica-Bold'),
        ('FONTNAME',  (2,0),(2,-1),  'Helvetica-Bold'),
        ('TEXTCOLOR', (3,1),(3,1),   status_color),
        ('FONTNAME',  (3,1),(3,1),   'Helvetica-Bold'),
        ('FONTSIZE',  (3,1),(3,1),   13),
        ('BOTTOMPADDING', (0,0),(-1,-1), 6),
    ]))
    story.append(sum_tbl)

    doc.build(story)
    buffer.seek(0)
    resp = make_response(buffer.read())
    resp.headers['Content-Type']        = 'application/pdf'
    resp.headers['Content-Disposition'] = f'attachment; filename=Result_{student.roll_number}.pdf'
    return resp
