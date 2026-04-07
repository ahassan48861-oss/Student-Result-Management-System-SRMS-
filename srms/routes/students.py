from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db, Student

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.route('/')
@login_required
def index():
    q = request.args.get('q', '').strip()
    if q:
        students = Student.query.filter(
            (Student.name.ilike(f'%{q}%')) | (Student.roll_number.ilike(f'%{q}%'))
        ).order_by(Student.name).all()
    else:
        students = Student.query.order_by(Student.name).all()
    return render_template('students/index.html', students=students, q=q)

@students_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        roll = request.form.get('roll_number', '').strip()
        if Student.query.filter_by(roll_number=roll).first():
            flash('Roll number already exists!', 'danger')
            return render_template('students/form.html', action='Add', student=None)
        student = Student(
            roll_number   = roll,
            name          = request.form.get('name', '').strip(),
            class_name    = request.form.get('class_name', '').strip(),
            section       = request.form.get('section', '').strip(),
            date_of_birth = request.form.get('date_of_birth', '').strip(),
            contact       = request.form.get('contact', '').strip(),
        )
        db.session.add(student)
        db.session.commit()
        flash(f'Student "{student.name}" added successfully!', 'success')
        return redirect(url_for('students.index'))
    return render_template('students/form.html', action='Add', student=None)

@students_bp.route('/edit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        roll = request.form.get('roll_number', '').strip()
        existing = Student.query.filter_by(roll_number=roll).first()
        if existing and existing.id != student_id:
            flash('Roll number already exists!', 'danger')
            return render_template('students/form.html', action='Edit', student=student)
        student.roll_number   = roll
        student.name          = request.form.get('name', '').strip()
        student.class_name    = request.form.get('class_name', '').strip()
        student.section       = request.form.get('section', '').strip()
        student.date_of_birth = request.form.get('date_of_birth', '').strip()
        student.contact       = request.form.get('contact', '').strip()
        db.session.commit()
        flash(f'Student "{student.name}" updated successfully!', 'success')
        return redirect(url_for('students.index'))
    return render_template('students/form.html', action='Edit', student=student)

@students_bp.route('/delete/<int:student_id>', methods=['POST'])
@login_required
def delete(student_id):
    student = Student.query.get_or_404(student_id)
    name = student.name
    db.session.delete(student)
    db.session.commit()
    flash(f'Student "{name}" deleted.', 'warning')
    return redirect(url_for('students.index'))
