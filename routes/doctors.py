from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db
from models.doctor import Doctor
from models.appointment import Appointment
from utils.decorators import role_required, admin_required, staff_required
from utils.helpers import generate_doctor_id

doctors_bp = Blueprint('doctors', __name__, url_prefix='/doctors')

SPECIALIZATIONS = [
    'General Medicine',
    'Cardiology',
    'Neurology',
    'Orthopedics',
    'Pediatrics',
    'Dermatology',
    'Gynecology',
    'ENT',
    'Dentistry'
]

@doctors_bp.route('/')
@login_required
def index():
    query = request.args.get('q', '').strip()
    specialization_filter = request.args.get('specialization', '').strip()

    doctors_query = Doctor.query

    if query:
        search = f"%{query}%"
        doctors_query = doctors_query.filter(
            (Doctor.name.ilike(search)) |
            (Doctor.doctor_id.ilike(search)) |
            (Doctor.specialization.ilike(search)) |
            (Doctor.qualification.ilike(search))
        )

    if specialization_filter:
        doctors_query = doctors_query.filter_by(specialization=specialization_filter)

    doctors = doctors_query.order_by(Doctor.name.asc()).all()

    return render_template(
        'doctors/index.html',
        doctors=doctors,
        specializations=SPECIALIZATIONS,
        query=query,
        specialization_filter=specialization_filter
    )


@doctors_bp.route('/<int:id>')
@login_required
def detail(id):
    doctor = Doctor.query.get_or_404(id)
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).order_by(Appointment.appointment_date.desc()).all()
    return render_template('doctors/detail.html', doctor=doctor, appointments=appointments)


@doctors_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        specialization = request.form.get('specialization')
        qualification = request.form.get('qualification', '').strip()
        experience = request.form.get('experience', 0, type=int)
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        consultation_fee = request.form.get('consultation_fee', 0.0, type=float)
        availability = request.form.get('availability', 'Mon-Fri 09:00 AM - 05:00 PM').strip()
        joining_date_str = request.form.get('joining_date')

        if not name or not specialization or not qualification or not phone or not email:
            flash('Please fill in all required doctor details.', 'danger')
            return redirect(url_for('doctors.add'))

        joining_date = datetime.utcnow().date()
        if joining_date_str:
            try:
                joining_date = datetime.strptime(joining_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        doctor_id = generate_doctor_id()

        doctor = Doctor(
            doctor_id=doctor_id,
            name=name,
            specialization=specialization,
            qualification=qualification,
            experience=experience,
            phone=phone,
            email=email,
            consultation_fee=consultation_fee,
            availability=availability,
            joining_date=joining_date
        )

        db.session.add(doctor)
        db.session.commit()

        flash(f'Doctor Dr. {doctor.name} ({doctor.doctor_id}) added successfully!', 'success')
        return redirect(url_for('doctors.detail', id=doctor.id))

    return render_template('doctors/form.html', doctor=None, specializations=SPECIALIZATIONS)


@doctors_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    doctor = Doctor.query.get_or_404(id)

    # Permission check: Admin or the doctor themselves
    if not current_user.is_admin():
        if not (current_user.is_doctor() and doctor.user_id == current_user.id):
            flash('Access Denied: You cannot edit this doctor profile.', 'danger')
            return abort(403)

    if request.method == 'POST':
        doctor.name = request.form.get('name', '').strip()
        doctor.specialization = request.form.get('specialization')
        doctor.qualification = request.form.get('qualification', '').strip()
        doctor.experience = request.form.get('experience', 0, type=int)
        doctor.phone = request.form.get('phone', '').strip()
        doctor.email = request.form.get('email', '').strip()
        doctor.consultation_fee = request.form.get('consultation_fee', 0.0, type=float)
        doctor.availability = request.form.get('availability', '').strip()
        doctor.is_active = True if request.form.get('is_active') else False

        db.session.commit()
        flash('Doctor profile updated successfully!', 'success')
        return redirect(url_for('doctors.detail', id=doctor.id))

    return render_template('doctors/form.html', doctor=doctor, specializations=SPECIALIZATIONS)


@doctors_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete(id):
    doctor = Doctor.query.get_or_404(id)
    name = doctor.name
    db.session.delete(doctor)
    db.session.commit()
    flash(f'Doctor Dr. {name} deleted successfully.', 'info')
    return redirect(url_for('doctors.index'))
