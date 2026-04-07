from flask import Blueprint, render_template
from flask_login import login_required
from models import Student, Subject, Result

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    total_students = Student.query.count()
    total_subjects = Subject.query.count()
    total_results  = Result.query.count()
    pass_count     = Result.query.filter_by(status='Pass').count()
    pass_rate      = round((pass_count / total_results * 100) if total_results else 0, 1)
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    return render_template('dashboard.html',
        total_students=total_students,
        total_subjects=total_subjects,
        total_results=total_results,
        pass_rate=pass_rate,
        recent_students=recent_students
    )
