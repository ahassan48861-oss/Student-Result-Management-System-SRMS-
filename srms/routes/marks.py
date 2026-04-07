from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db, Student, Subject, Result
from utils import calculate_grade

marks_bp = Blueprint('marks', __name__, url_prefix='/marks')

@marks_bp.route('/enter/<int:student_id>', methods=['GET', 'POST'])
@login_required
def enter(student_id):
    student  = Student.query.get_or_404(student_id)
    subjects = Subject.query.order_by(Subject.name).all()

    # Build dict of existing results: subject_id -> Result
    existing = {r.subject_id: r for r in student.results}

    if request.method == 'POST':
        for subject in subjects:
            raw = request.form.get(f'marks_{subject.id}', '').strip()
            if raw == '':
                continue
            marks = int(raw)
            if marks < 0 or marks > subject.total_marks:
                flash(f'Marks for {subject.name} must be between 0 and {subject.total_marks}!', 'danger')
                return render_template('marks/enter.html', student=student, subjects=subjects, existing=existing)

            pct   = (marks / subject.total_marks) * 100
            grade, gp, status = calculate_grade(pct)

            # also honour pass_marks threshold
            if marks < subject.pass_marks:
                grade, gp, status = 'F', 0.0, 'Fail'

            if subject.id in existing:
                r = existing[subject.id]
                r.marks_obtained = marks
                r.grade          = grade
                r.grade_points   = gp
                r.status         = status
            else:
                r = Result(
                    student_id=student_id, subject_id=subject.id,
                    marks_obtained=marks, grade=grade,
                    grade_points=gp, status=status
                )
                db.session.add(r)

        db.session.commit()
        flash('Marks saved successfully!', 'success')
        return redirect(url_for('results.view', student_id=student_id))

    return render_template('marks/enter.html', student=student, subjects=subjects, existing=existing)
