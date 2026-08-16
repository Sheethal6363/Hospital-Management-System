from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db
from models.prescription import Prescription, PrescriptionItem
from models.patient import Patient
from models.doctor import Doctor
from models.medical_record import MedicalRecord
from utils.decorators import role_required, doctor_required, staff_required
from utils.helpers import generate_prescription_id

prescriptions_bp = Blueprint('prescriptions', __name__, url_prefix='/prescriptions')

@prescriptions_bp.route('/')
@login_required
def index():
    pres_query = Prescription.query

    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            pres_query = pres_query.filter_by(patient_id=patient.id)
        else:
            pres_query = pres_query.filter_by(patient_id=-1)
    elif current_user.is_doctor():
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if doctor and not request.args.get('all'):
            pres_query = pres_query.filter_by(doctor_id=doctor.id)

    prescriptions = pres_query.order_by(Prescription.prescription_date.desc()).all()
    return render_template('prescriptions/index.html', prescriptions=prescriptions)


@prescriptions_bp.route('/<int:id>')
@login_required
def detail(id):
    prescription = Prescription.query.get_or_404(id)

    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or prescription.patient_id != patient.id:
            flash('Access Denied.', 'danger')
            return abort(403)

    return render_template('prescriptions/detail.html', prescription=prescription)


@prescriptions_bp.route('/add', methods=['GET', 'POST'])
@login_required
@doctor_required
def add():
    patient_id = request.args.get('patient_id', type=int)
    medical_record_id = request.args.get('medical_record_id', type=int)

    patients = Patient.query.order_by(Patient.name.asc()).all()
    doctors = Doctor.query.filter_by(is_active=True).all()
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        pat_id = request.form.get('patient_id', type=int)
        doc_id = request.form.get('doctor_id', type=int) or (current_doctor.id if current_doctor else None)
        med_rec_id = request.form.get('medical_record_id', type=int)
        diagnosis = request.form.get('diagnosis', '').strip()
        instructions = request.form.get('instructions', '').strip()

        # Dynamic array of medicines
        medicines = request.form.getlist('medicine[]')
        dosages = request.form.getlist('dosage[]')
        frequencies = request.form.getlist('frequency[]')
        durations = request.form.getlist('duration[]')
        item_instructions = request.form.getlist('item_instructions[]')

        if not pat_id or not doc_id:
            flash('Patient and Doctor selections are required.', 'danger')
            return redirect(url_for('prescriptions.add'))

        pres_id = generate_prescription_id()

        prescription = Prescription(
            prescription_id=pres_id,
            patient_id=pat_id,
            doctor_id=doc_id,
            medical_record_id=med_rec_id,
            prescription_date=datetime.utcnow().date(),
            diagnosis=diagnosis,
            instructions=instructions
        )

        db.session.add(prescription)
        db.session.flush()  # get prescription.id

        # Insert prescription items
        for i in range(len(medicines)):
            med_name = medicines[i].strip() if i < len(medicines) else ''
            if med_name:
                item = PrescriptionItem(
                    prescription_id=prescription.id,
                    medicine=med_name,
                    dosage=dosages[i].strip() if i < len(dosages) else '1 tablet',
                    frequency=frequencies[i].strip() if i < len(frequencies) else 'Twice daily',
                    duration=durations[i].strip() if i < len(durations) else '5 days',
                    instructions=item_instructions[i].strip() if i < len(item_instructions) else ''
                )
                db.session.add(item)

        db.session.commit()
        flash(f'Prescription ({prescription.prescription_id}) created successfully!', 'success')
        return redirect(url_for('prescriptions.detail', id=prescription.id))

    return render_template(
        'prescriptions/form.html',
        patients=patients,
        doctors=doctors,
        selected_patient_id=patient_id,
        selected_medical_record_id=medical_record_id,
        current_doctor=current_doctor
    )
