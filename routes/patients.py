from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db
from models.patient import Patient
from models.appointment import Appointment
from models.medical_record import MedicalRecord
from models.prescription import Prescription
from models.billing import Bill
from utils.decorators import role_required, admin_required, staff_required
from utils.helpers import generate_patient_id

patients_bp = Blueprint('patients', __name__, url_prefix='/patients')

@patients_bp.route('/')
@login_required
def index():
    if current_user.is_patient():
        # Redirect patient directly to their own profile
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            return redirect(url_for('patients.detail', id=patient.id))
        else:
            flash('Patient profile not found.', 'danger')
            return redirect(url_for('dashboard.index'))

    query = request.args.get('q', '').strip()
    gender_filter = request.args.get('gender', '').strip()
    blood_group_filter = request.args.get('blood_group', '').strip()

    patients_query = Patient.query

    if query:
        search = f"%{query}%"
        patients_query = patients_query.filter(
            (Patient.name.ilike(search)) |
            (Patient.patient_id.ilike(search)) |
            (Patient.phone.ilike(search)) |
            (Patient.email.ilike(search))
        )

    if gender_filter:
        patients_query = patients_query.filter_by(gender=gender_filter)

    if blood_group_filter:
        patients_query = patients_query.filter_by(blood_group=blood_group_filter)

    patients = patients_query.order_by(Patient.created_at.desc()).all()

    return render_template('patients/index.html', patients=patients, query=query, gender_filter=gender_filter, blood_group_filter=blood_group_filter)


@patients_bp.route('/<int:id>')
@login_required
def detail(id):
    patient = Patient.query.get_or_404(id)

    # Privacy check: If user is patient, ensure they can only view their own profile
    if current_user.is_patient():
        if patient.user_id != current_user.id:
            flash('Access Denied: You can only view your own patient profile.', 'danger')
            return abort(403)

    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
    medical_records = MedicalRecord.query.filter_by(patient_id=patient.id).order_by(MedicalRecord.visit_date.desc()).all()
    prescriptions = Prescription.query.filter_by(patient_id=patient.id).order_by(Prescription.prescription_date.desc()).all()
    bills = Bill.query.filter_by(patient_id=patient.id).order_by(Bill.invoice_date.desc()).all()

    return render_template(
        'patients/detail.html',
        patient=patient,
        appointments=appointments,
        medical_records=medical_records,
        prescriptions=prescriptions,
        bills=bills
    )


@patients_bp.route('/add', methods=['GET', 'POST'])
@login_required
@staff_required
def add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        dob_str = request.form.get('date_of_birth')
        gender = request.form.get('gender')
        blood_group = request.form.get('blood_group')
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        address = request.form.get('address', '').strip()
        emergency_contact = request.form.get('emergency_contact', '').strip()
        emergency_phone = request.form.get('emergency_phone', '').strip()
        medical_conditions = request.form.get('medical_conditions', '').strip()
        allergies = request.form.get('allergies', '').strip()

        if not name or not dob_str or not gender or not phone:
            flash('Name, Date of Birth, Gender, and Phone are required.', 'danger')
            return redirect(url_for('patients.add'))

        try:
            date_of_birth = datetime.strptime(dob_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date of birth format.', 'danger')
            return redirect(url_for('patients.add'))

        patient_id = generate_patient_id()

        patient = Patient(
            patient_id=patient_id,
            name=name,
            date_of_birth=date_of_birth,
            gender=gender,
            blood_group=blood_group,
            phone=phone,
            email=email,
            address=address,
            emergency_contact=emergency_contact,
            emergency_phone=emergency_phone,
            medical_conditions=medical_conditions,
            allergies=allergies
        )

        db.session.add(patient)
        db.session.commit()

        flash(f'Patient {patient.name} ({patient.patient_id}) added successfully!', 'success')
        return redirect(url_for('patients.detail', id=patient.id))

    return render_template('patients/form.html', patient=None)


@patients_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@staff_required
def edit(id):
    patient = Patient.query.get_or_404(id)

    if request.method == 'POST':
        patient.name = request.form.get('name', '').strip()
        dob_str = request.form.get('date_of_birth')
        patient.gender = request.form.get('gender')
        patient.blood_group = request.form.get('blood_group')
        patient.phone = request.form.get('phone', '').strip()
        patient.email = request.form.get('email', '').strip()
        patient.address = request.form.get('address', '').strip()
        patient.emergency_contact = request.form.get('emergency_contact', '').strip()
        patient.emergency_phone = request.form.get('emergency_phone', '').strip()
        patient.medical_conditions = request.form.get('medical_conditions', '').strip()
        patient.allergies = request.form.get('allergies', '').strip()

        if dob_str:
            try:
                patient.date_of_birth = datetime.strptime(dob_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date of birth format.', 'danger')

        db.session.commit()
        flash('Patient updated successfully!', 'success')
        return redirect(url_for('patients.detail', id=patient.id))

    return render_template('patients/form.html', patient=patient)


@patients_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete(id):
    patient = Patient.query.get_or_404(id)
    name = patient.name
    db.session.delete(patient)
    db.session.commit()
    flash(f'Patient {name} deleted successfully.', 'info')
    return redirect(url_for('patients.index'))
