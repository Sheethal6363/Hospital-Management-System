from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.billing import Bill
from models.medical_record import MedicalRecord
from sqlalchemy import func

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/patients')
@login_required
def get_patients():
    query = request.args.get('q', '').strip()
    patients_query = Patient.query
    if query:
        search = f"%{query}%"
        patients_query = patients_query.filter(
            (Patient.name.ilike(search)) |
            (Patient.patient_id.ilike(search)) |
            (Patient.phone.ilike(search))
        )
    patients = patients_query.limit(20).all()
    return jsonify([{
        'id': p.id,
        'patient_id': p.patient_id,
        'name': p.name,
        'phone': p.phone,
        'gender': p.gender,
        'age': p.age,
        'blood_group': p.blood_group
    } for p in patients])


@api_bp.route('/doctors')
@login_required
def get_doctors():
    specialization = request.args.get('specialization', '').strip()
    doctors_query = Doctor.query.filter_by(is_active=True)
    if specialization:
        doctors_query = doctors_query.filter_by(specialization=specialization)
    doctors = doctors_query.all()
    return jsonify([{
        'id': d.id,
        'doctor_id': d.doctor_id,
        'name': d.name,
        'specialization': d.specialization,
        'qualification': d.qualification,
        'fee': d.consultation_fee,
        'availability': d.availability
    } for d in doctors])


@api_bp.route('/patients/<int:id>')
@login_required
def get_patient_detail(id):
    patient = Patient.query.get_or_404(id)
    if current_user.is_patient() and patient.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    return jsonify({
        'id': patient.id,
        'patient_id': patient.patient_id,
        'name': patient.name,
        'date_of_birth': patient.date_of_birth.strftime('%Y-%m-%d') if patient.date_of_birth else None,
        'gender': patient.gender,
        'blood_group': patient.blood_group,
        'phone': patient.phone,
        'email': patient.email,
        'medical_conditions': patient.medical_conditions,
        'allergies': patient.allergies
    })


@api_bp.route('/dashboard/stats')
@login_required
def dashboard_stats():
    # 1. Appointment Status Distribution
    status_counts = db.session.query(
        Appointment.status, func.count(Appointment.id)
    ).group_by(Appointment.status).all()
    appointment_stats = {status: count for status, count in status_counts}

    # 2. Doctor Specialization Distribution
    spec_counts = db.session.query(
        Doctor.specialization, func.count(Doctor.id)
    ).group_by(Doctor.specialization).all()
    specialization_stats = {spec: count for spec, count in spec_counts}

    # 3. Monthly Revenue Summary (Current year)
    revenue_by_month = {}
    bills = Bill.query.all()
    for bill in bills:
        month_str = bill.invoice_date.strftime('%b %Y')
        revenue_by_month[month_str] = revenue_by_month.get(month_str, 0) + (bill.total_amount - bill.balance_due)

    # 4. Patient Registrations by Month
    patients_by_month = {}
    patients = Patient.query.all()
    for p in patients:
        m_str = p.created_at.strftime('%b %Y')
        patients_by_month[m_str] = patients_by_month.get(m_str, 0) + 1

    return jsonify({
        'appointment_status': appointment_stats,
        'specializations': specialization_stats,
        'revenue_by_month': revenue_by_month,
        'patients_by_month': patients_by_month
    })


@api_bp.route('/search/patients')
@login_required
def search_patients():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])
    search = f"%{q}%"
    patients = Patient.query.filter(
        (Patient.name.ilike(search)) |
        (Patient.patient_id.ilike(search)) |
        (Patient.phone.ilike(search))
    ).limit(10).all()

    return jsonify([{
        'id': p.id,
        'patient_id': p.patient_id,
        'name': p.name,
        'phone': p.phone,
        'url': f"/patients/{p.id}"
    } for p in patients])


@api_bp.route('/search/doctors')
@login_required
def search_doctors():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])
    search = f"%{q}%"
    doctors = Doctor.query.filter(
        (Doctor.name.ilike(search)) |
        (Doctor.doctor_id.ilike(search)) |
        (Doctor.specialization.ilike(search))
    ).limit(10).all()

    return jsonify([{
        'id': d.id,
        'doctor_id': d.doctor_id,
        'name': d.name,
        'specialization': d.specialization,
        'url': f"/doctors/{d.id}"
    } for d in doctors])
