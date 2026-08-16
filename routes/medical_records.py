from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db
from models.medical_record import MedicalRecord
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from utils.decorators import role_required, doctor_required, staff_required

medical_records_bp = Blueprint('medical_records', __name__, url_prefix='/medical-records')

@medical_records_bp.route('/')
@login_required
def index():
    patient_id_filter = request.args.get('patient_id', type=int)

    records_query = MedicalRecord.query

    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            records_query = records_query.filter_by(patient_id=patient.id)
        else:
            records_query = records_query.filter_by(patient_id=-1)
    elif current_user.is_doctor():
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if doctor and not request.args.get('all'):
            records_query = records_query.filter_by(doctor_id=doctor.id)

    if patient_id_filter:
        records_query = records_query.filter_by(patient_id=patient_id_filter)

    records = records_query.order_by(MedicalRecord.visit_date.desc()).all()
    patients = Patient.query.all() if not current_user.is_patient() else []

    return render_template('medical_records/index.html', records=records, patients=patients, patient_id_filter=patient_id_filter)


@medical_records_bp.route('/add', methods=['GET', 'POST'])
@login_required
@doctor_required
def add():
    patient_id = request.args.get('patient_id', type=int)
    appointment_id = request.args.get('appointment_id', type=int)

    patients = Patient.query.order_by(Patient.name.asc()).all()
    doctors = Doctor.query.filter_by(is_active=True).all()

    # Pre-select doctor if current_user is Doctor
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        pat_id = request.form.get('patient_id', type=int)
        doc_id = request.form.get('doctor_id', type=int) or (current_doctor.id if current_doctor else None)
        app_id = request.form.get('appointment_id', type=int)
        visit_date_str = request.form.get('visit_date')
        symptoms = request.form.get('symptoms', '').strip()
        diagnosis = request.form.get('diagnosis', '').strip()
        treatment = request.form.get('treatment', '').strip()
        notes = request.form.get('notes', '').strip()
        follow_up_str = request.form.get('follow_up_date')

        if not pat_id or not doc_id or not symptoms or not diagnosis or not treatment:
            flash('Patient, Doctor, Symptoms, Diagnosis, and Treatment are required.', 'danger')
            return redirect(url_for('medical_records.add', patient_id=pat_id, appointment_id=app_id))

        visit_date = datetime.utcnow().date()
        if visit_date_str:
            try:
                visit_date = datetime.strptime(visit_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        follow_up_date = None
        if follow_up_str:
            try:
                follow_up_date = datetime.strptime(follow_up_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        record = MedicalRecord(
            patient_id=pat_id,
            doctor_id=doc_id,
            appointment_id=app_id,
            visit_date=visit_date,
            symptoms=symptoms,
            diagnosis=diagnosis,
            treatment=treatment,
            notes=notes,
            follow_up_date=follow_up_date
        )

        db.session.add(record)

        # Mark appointment completed if linked
        if app_id:
            appointment = Appointment.query.get(app_id)
            if appointment:
                appointment.status = 'Completed'

        db.session.commit()

        flash('Medical record added successfully!', 'success')
        return redirect(url_for('patients.detail', id=pat_id))

    return render_template(
        'medical_records/form.html',
        record=None,
        patients=patients,
        doctors=doctors,
        selected_patient_id=patient_id,
        selected_appointment_id=appointment_id,
        current_doctor=current_doctor
    )
