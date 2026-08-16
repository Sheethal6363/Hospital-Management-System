from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db
from models.appointment import Appointment
from models.patient import Patient
from models.doctor import Doctor
from utils.decorators import role_required, staff_required
from utils.helpers import generate_appointment_id

appointments_bp = Blueprint('appointments', __name__, url_prefix='/appointments')

STATUSES = ['Scheduled', 'Confirmed', 'Completed', 'Cancelled', 'No Show']
TIME_SLOTS = [
    '09:00 AM', '09:30 AM', '10:00 AM', '10:30 AM', '11:00 AM', '11:30 AM',
    '12:00 PM', '12:30 PM', '02:00 PM', '02:30 PM', '03:00 PM', '03:30 PM',
    '04:00 PM', '04:30 PM', '05:00 PM'
]

@appointments_bp.route('/')
@login_required
def index():
    date_filter = request.args.get('date', '').strip()
    doctor_filter = request.args.get('doctor_id', type=int)
    patient_filter = request.args.get('patient_id', type=int)
    status_filter = request.args.get('status', '').strip()
    query_search = request.args.get('q', '').strip()

    app_query = Appointment.query

    # Privacy constraint for Patient users
    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            app_query = app_query.filter_by(patient_id=patient.id)
        else:
            app_query = app_query.filter_by(patient_id=-1)
    elif current_user.is_doctor():
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if doctor and not request.args.get('all'):
            app_query = app_query.filter_by(doctor_id=doctor.id)

    if date_filter:
        try:
            parsed_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            app_query = app_query.filter_by(appointment_date=parsed_date)
        except ValueError:
            pass

    if doctor_filter:
        app_query = app_query.filter_by(doctor_id=doctor_filter)

    if patient_filter:
        app_query = app_query.filter_by(patient_id=patient_filter)

    if status_filter and status_filter in STATUSES:
        app_query = app_query.filter_by(status=status_filter)

    if query_search:
        search = f"%{query_search}%"
        app_query = app_query.join(Patient).filter(
            (Patient.name.ilike(search)) |
            (Patient.patient_id.ilike(search)) |
            (Appointment.appointment_id.ilike(search)) |
            (Appointment.reason.ilike(search))
        )

    appointments = app_query.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.asc()).all()
    doctors = Doctor.query.filter_by(is_active=True).all()
    patients = Patient.query.all() if not current_user.is_patient() else []

    return render_template(
        'appointments/index.html',
        appointments=appointments,
        doctors=doctors,
        patients=patients,
        statuses=STATUSES,
        time_slots=TIME_SLOTS,
        date_filter=date_filter,
        doctor_filter=doctor_filter,
        status_filter=status_filter,
        query_search=query_search
    )


@appointments_bp.route('/book', methods=['GET', 'POST'])
@login_required
def book():
    patients = []
    current_patient = None

    if current_user.is_patient():
        current_patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not current_patient:
            flash('Please complete your patient profile before booking an appointment.', 'warning')
            return redirect(url_for('dashboard.index'))
    else:
        patients = Patient.query.order_by(Patient.name.asc()).all()

    doctors = Doctor.query.filter_by(is_active=True).order_by(Doctor.name.asc()).all()

    if request.method == 'POST':
        if current_user.is_patient():
            patient_id = current_patient.id
        else:
            patient_id = request.form.get('patient_id', type=int)

        doctor_id = request.form.get('doctor_id', type=int)
        app_date_str = request.form.get('appointment_date')
        app_time = request.form.get('appointment_time')
        reason = request.form.get('reason', '').strip()
        notes = request.form.get('notes', '').strip()

        if not patient_id or not doctor_id or not app_date_str or not app_time:
            flash('Please fill in all required appointment fields.', 'danger')
            return redirect(url_for('appointments.book'))

        try:
            appointment_date = datetime.strptime(app_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid appointment date format.', 'danger')
            return redirect(url_for('appointments.book'))

        # Check for Double-Booking Conflict
        existing_conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == appointment_date,
            Appointment.appointment_time == app_time,
            Appointment.status.in_(['Scheduled', 'Confirmed'])
        ).first()

        if existing_conflict:
            flash('Conflict Error: The selected doctor already has an appointment scheduled at this date and time slot. Please choose another time or date.', 'danger')
            return render_template(
                'appointments/form.html',
                appointment=None,
                patients=patients,
                doctors=doctors,
                time_slots=TIME_SLOTS,
                current_patient=current_patient
            )

        app_id = generate_appointment_id()
        appointment = Appointment(
            appointment_id=app_id,
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=app_time,
            reason=reason,
            notes=notes,
            status='Scheduled'
        )

        db.session.add(appointment)
        db.session.commit()

        flash(f'Appointment ({appointment.appointment_id}) booked successfully!', 'success')
        return redirect(url_for('appointments.index'))

    return render_template(
        'appointments/form.html',
        appointment=None,
        patients=patients,
        doctors=doctors,
        time_slots=TIME_SLOTS,
        current_patient=current_patient
    )


@appointments_bp.route('/status/<int:id>', methods=['POST'])
@login_required
@staff_required
def update_status(id):
    appointment = Appointment.query.get_or_404(id)
    new_status = request.form.get('status')
    if new_status in STATUSES:
        appointment.status = new_status
        db.session.commit()
        flash(f'Appointment {appointment.appointment_id} status updated to {new_status}.', 'success')
    else:
        flash('Invalid status provided.', 'danger')
    return redirect(url_for('appointments.index'))


@appointments_bp.route('/reschedule/<int:id>', methods=['GET', 'POST'])
@login_required
def reschedule(id):
    appointment = Appointment.query.get_or_404(id)

    # Privacy check
    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or appointment.patient_id != patient.id:
            flash('Access Denied.', 'danger')
            return abort(403)

    doctors = Doctor.query.filter_by(is_active=True).all()
    patients = Patient.query.all() if not current_user.is_patient() else []

    if request.method == 'POST':
        app_date_str = request.form.get('appointment_date')
        app_time = request.form.get('appointment_time')
        doctor_id = request.form.get('doctor_id', type=int) or appointment.doctor_id
        reason = request.form.get('reason', '').strip()

        try:
            new_date = datetime.strptime(app_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date.', 'danger')
            return redirect(url_for('appointments.reschedule', id=id))

        # Check conflict (excluding current appointment)
        conflict = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == new_date,
            Appointment.appointment_time == app_time,
            Appointment.id != appointment.id,
            Appointment.status.in_(['Scheduled', 'Confirmed'])
        ).first()

        if conflict:
            flash('Conflict Error: The doctor is already booked at that date and time slot.', 'danger')
            return redirect(url_for('appointments.reschedule', id=id))

        appointment.doctor_id = doctor_id
        appointment.appointment_date = new_date
        appointment.appointment_time = app_time
        if reason:
            appointment.reason = reason
        appointment.status = 'Scheduled'

        db.session.commit()
        flash('Appointment rescheduled successfully!', 'success')
        return redirect(url_for('appointments.index'))

    return render_template(
        'appointments/form.html',
        appointment=appointment,
        patients=patients,
        doctors=doctors,
        time_slots=TIME_SLOTS,
        current_patient=None
    )


@appointments_bp.route('/cancel/<int:id>', methods=['POST'])
@login_required
def cancel(id):
    appointment = Appointment.query.get_or_404(id)
    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or appointment.patient_id != patient.id:
            flash('Access Denied.', 'danger')
            return abort(403)

    appointment.status = 'Cancelled'
    db.session.commit()
    flash(f'Appointment {appointment.appointment_id} cancelled.', 'info')
    return redirect(url_for('appointments.index'))
