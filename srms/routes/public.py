from flask import Blueprint, render_template, request
from models import Student, Subject, Result

public_bp = Blueprint('public', __name__, url_prefix='/check')

def build_result_data(student):
    results  = Result.query.filter_by(student_id=student.id).all()
    subjects = {s.id: s for s in Subject.query.all()}
    rows = []
    total_obtained = 0
    total_possible = 0
    total_gp       = 0
    all_pass       = True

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

    overall_pct    = round((total_obtained / total_possible * 100) if total_possible else 0, 1)
    gpa            = round(total_gp / len(rows), 2) if rows else 0.0
    overall_status = 'PASS' if (all_pass and rows) else 'FAIL'
    return rows, total_obtained, total_possible, overall_pct, gpa, overall_status

@public_bp.route('/', methods=['GET', 'POST'])
def index():
    student = None
    rows    = []
    obtained = possible = pct = gpa = 0
    overall_status = None
    error   = None
    searched = False

    if request.method == 'POST':
        roll = request.form.get('roll_number', '').strip()
        searched = True
        if roll:
            student = Student.query.filter_by(roll_number=roll).first()
            if student:
                rows, obtained, possible, pct, gpa, overall_status = build_result_data(student)
                if not rows:
                    error = 'Results have not been entered yet for this student.'
                    student = None
            else:
                error = f'No student found with roll number "{roll}". Please check and try again.'
        else:
            error = 'Please enter a roll number.'

    return render_template('public/check.html',
        student=student, rows=rows,
        obtained=obtained, possible=possible,
        pct=pct, gpa=gpa, overall_status=overall_status,
        error=error, searched=searched
    )
