from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.medical_record import MedicalRecord
from models.prescription import Prescription
from models.billing import Bill
from utils.decorators import role_required

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    """Common entry route that redirects each user to their role-specific dashboard."""
    role = (current_user.role or '').strip().lower()
    if role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
    elif role == 'doctor':
        return redirect(url_for('dashboard.doctor_dashboard'))
    elif role == 'receptionist':
        return redirect(url_for('dashboard.receptionist_dashboard'))
    elif role == 'patient':
        return redirect(url_for('dashboard.patient_dashboard'))
    else:
        flash('Invalid user role.', 'danger')
        return redirect(url_for('auth.login'))


@dashboard_bp.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    today = datetime.utcnow().date()

    # System-wide Base Stats
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.filter_by(is_active=True).count()
    todays_appointments = Appointment.query.filter_by(appointment_date=today).all()
    todays_appointments_count = len(todays_appointments)
    pending_appointments_count = Appointment.query.filter_by(status='Scheduled').count()
    completed_appointments_count = Appointment.query.filter_by(status='Completed').count()

    # System-wide Revenue Stats
    paid_bills = Bill.query.all()
    total_revenue = sum(bill.total_amount - bill.balance_due for bill in paid_bills)
    outstanding_bills = sum(bill.balance_due for bill in paid_bills)

    recent_appointments = Appointment.query.order_by(Appointment.created_at.desc()).limit(8).all()
    doctors_list = Doctor.query.filter_by(is_active=True).limit(5).all()
    recent_patients = Patient.query.order_by(Patient.created_at.desc()).limit(5).all()

    stats = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'todays_appointments_count': todays_appointments_count,
        'pending_appointments_count': pending_appointments_count,
        'completed_appointments_count': completed_appointments_count,
        'total_revenue': round(total_revenue, 2),
        'outstanding_bills': round(outstanding_bills, 2)
    }

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        todays_appointments=todays_appointments,
        recent_appointments=recent_appointments,
        doctors_list=doctors_list,
        recent_patients=recent_patients,
        today=today
    )


@dashboard_bp.route('/doctor/dashboard')
@login_required
@role_required('doctor')
def doctor_dashboard():
    today = datetime.utcnow().date()

    # Doctor Data Isolation: query using current_user's doctor profile ID
    doctor_profile = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor_profile:
        # Fallback if user account is missing linked doctor profile
        flash('Doctor profile not found for this account.', 'warning')
        todays_appointments = []
        upcoming_appointments = []
        assigned_patients_count = 0
        completed_consultations_count = 0
        pending_appointments_count = 0
        recent_records = []
        recent_prescriptions = []
    else:
        todays_appointments = Appointment.query.filter_by(
            doctor_id=doctor_profile.id,
            appointment_date=today
        ).order_by(Appointment.appointment_time.asc()).all()

        upcoming_appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor_profile.id,
            Appointment.appointment_date > today,
            Appointment.status.in_(['Scheduled', 'Confirmed'])
        ).order_by(Appointment.appointment_date.asc(), Appointment.appointment_time.asc()).limit(5).all()

        # Assigned distinct patients
        assigned_patients_count = db.session.query(
            func.count(func.distinct(Appointment.patient_id))
        ).filter(Appointment.doctor_id == doctor_profile.id).scalar() or 0

        completed_consultations_count = Appointment.query.filter_by(
            doctor_id=doctor_profile.id,
            status='Completed'
        ).count()

        pending_appointments_count = Appointment.query.filter_by(
            doctor_id=doctor_profile.id,
            status='Scheduled'
        ).count()

        recent_records = MedicalRecord.query.filter_by(
            doctor_id=doctor_profile.id
        ).order_by(MedicalRecord.visit_date.desc()).limit(5).all()

        recent_prescriptions = Prescription.query.filter_by(
            doctor_id=doctor_profile.id
        ).order_by(Prescription.prescription_date.desc()).limit(5).all()

    stats = {
        'todays_count': len(todays_appointments),
        'upcoming_count': len(upcoming_appointments),
        'total_patients': assigned_patients_count,
        'completed_count': completed_consultations_count,
        'pending_count': pending_appointments_count
    }

    return render_template(
        'doctor/dashboard.html',
        doctor_profile=doctor_profile,
        stats=stats,
        todays_appointments=todays_appointments,
        upcoming_appointments=upcoming_appointments,
        recent_records=recent_records,
        recent_prescriptions=recent_prescriptions,
        today=today
    )


@dashboard_bp.route('/receptionist/dashboard')
@login_required
@role_required('receptionist')
def receptionist_dashboard():
    today = datetime.utcnow().date()

    todays_appointments = Appointment.query.filter_by(
        appointment_date=today
    ).order_by(Appointment.appointment_time.asc()).all()

    pending_appointments_count = Appointment.query.filter_by(status='Scheduled').count()
    total_patients = Patient.query.count()
    available_doctors = Doctor.query.filter_by(is_active=True).all()
    
    # Today's registrations
    todays_registrations_count = Patient.query.filter(
        func.date(Patient.created_at) == today
    ).count()

    recent_bills = Bill.query.order_by(Bill.invoice_date.desc()).limit(5).all()

    stats = {
        'todays_appointments_count': len(todays_appointments),
        'pending_appointments_count': pending_appointments_count,
        'total_patients': total_patients,
        'available_doctors_count': len(available_doctors),
        'todays_registrations_count': todays_registrations_count
    }

    return render_template(
        'receptionist/dashboard.html',
        stats=stats,
        todays_appointments=todays_appointments,
        available_doctors=available_doctors,
        recent_bills=recent_bills,
        today=today
    )


@dashboard_bp.route('/patient/dashboard')
@login_required
@role_required('patient')
def patient_dashboard():
    today = datetime.utcnow().date()

    # Patient Data Isolation: filter exclusively by current_user's patient profile
    patient_profile = Patient.query.filter_by(user_id=current_user.id).first()

    if not patient_profile:
        flash('Patient profile not found for this account.', 'warning')
        upcoming_appointments = []
        completed_appointments_count = 0
        prescriptions = []
        medical_records = []
        bills = []
        pending_bills_count = 0
        spotlight_appointment = None
    else:
        upcoming_appointments = Appointment.query.filter(
            Appointment.patient_id == patient_profile.id,
            Appointment.appointment_date >= today,
            Appointment.status.in_(['Scheduled', 'Confirmed'])
        ).order_by(Appointment.appointment_date.asc(), Appointment.appointment_time.asc()).all()

        spotlight_appointment = upcoming_appointments[0] if upcoming_appointments else None

        completed_appointments_count = Appointment.query.filter_by(
            patient_id=patient_profile.id,
            status='Completed'
        ).count()

        prescriptions = Prescription.query.filter_by(
            patient_id=patient_profile.id
        ).order_by(Prescription.prescription_date.desc()).limit(5).all()

        medical_records = MedicalRecord.query.filter_by(
            patient_id=patient_profile.id
        ).order_by(MedicalRecord.visit_date.desc()).limit(5).all()

        bills = Bill.query.filter_by(
            patient_id=patient_profile.id
        ).order_by(Bill.invoice_date.desc()).limit(5).all()

        pending_bills_count = Bill.query.filter(
            Bill.patient_id == patient_profile.id,
            Bill.payment_status != 'Paid'
        ).count()

    stats = {
        'upcoming_count': len(upcoming_appointments),
        'completed_count': completed_appointments_count,
        'prescriptions_count': len(prescriptions),
        'records_count': len(medical_records),
        'pending_bills_count': pending_bills_count
    }

    return render_template(
        'patient/dashboard.html',
        patient_profile=patient_profile,
        stats=stats,
        upcoming_appointments=upcoming_appointments,
        spotlight_appointment=spotlight_appointment,
        prescriptions=prescriptions,
        medical_records=medical_records,
        bills=bills,
        today=today
    )


@dashboard_bp.route('/profile')
@login_required
def profile():
    role = (current_user.role or '').strip().lower()
    patient_profile = Patient.query.filter_by(user_id=current_user.id).first() if role == 'patient' else None
    doctor_profile = Doctor.query.filter_by(user_id=current_user.id).first() if role == 'doctor' else None
    return render_template('profile.html', patient_profile=patient_profile, doctor_profile=doctor_profile)


@dashboard_bp.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

