from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db, Subject

subjects_bp = Blueprint('subjects', __name__, url_prefix='/subjects')

@subjects_bp.route('/')
@login_required
def index():
    subjects = Subject.query.order_by(Subject.name).all()
    return render_template('subjects/index.html', subjects=subjects)

@subjects_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        total = int(request.form.get('total_marks', 0))
        passing = int(request.form.get('pass_marks', 0))
        if passing > total:
            flash('Pass marks cannot exceed total marks!', 'danger')
            return render_template('subjects/form.html', action='Add', subject=None)
        subject = Subject(
            name        = request.form.get('name', '').strip(),
            total_marks = total,
            pass_marks  = passing,
        )
        db.session.add(subject)
        db.session.commit()
        flash(f'Subject "{subject.name}" added!', 'success')
        return redirect(url_for('subjects.index'))
    return render_template('subjects/form.html', action='Add', subject=None)

@subjects_bp.route('/edit/<int:subject_id>', methods=['GET', 'POST'])
@login_required
def edit(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if request.method == 'POST':
        total = int(request.form.get('total_marks', 0))
        passing = int(request.form.get('pass_marks', 0))
        if passing > total:
            flash('Pass marks cannot exceed total marks!', 'danger')
            return render_template('subjects/form.html', action='Edit', subject=subject)
        subject.name        = request.form.get('name', '').strip()
        subject.total_marks = total
        subject.pass_marks  = passing
        db.session.commit()
        flash(f'Subject "{subject.name}" updated!', 'success')
        return redirect(url_for('subjects.index'))
    return render_template('subjects/form.html', action='Edit', subject=subject)

@subjects_bp.route('/delete/<int:subject_id>', methods=['POST'])
@login_required
def delete(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    name = subject.name
    db.session.delete(subject)
    db.session.commit()
    flash(f'Subject "{name}" deleted.', 'warning')
    return redirect(url_for('subjects.index'))
