import csv
import io
from datetime import datetime
from flask import Blueprint, render_template, request, Response, flash, redirect, url_for
from flask_login import login_required
from models import db
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.billing import Bill
from utils.decorators import staff_required

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

@reports_bp.route('/')
@login_required
@staff_required
def index():
    report_type = request.args.get('report_type', 'appointments')
    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')
    doctor_id = request.args.get('doctor_id', type=int)
    status = request.args.get('status', '')

    doctors = Doctor.query.filter_by(is_active=True).all()

    # Parse dates
    start_date = None
    end_date = None
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            pass

    report_data = []

    if report_type == 'appointments':
        query = Appointment.query
        if start_date:
            query = query.filter(Appointment.appointment_date >= start_date)
        if end_date:
            query = query.filter(Appointment.appointment_date <= end_date)
        if doctor_id:
            query = query.filter_by(doctor_id=doctor_id)
        if status:
            query = query.filter_by(status=status)
        report_data = query.order_by(Appointment.appointment_date.desc()).all()

    elif report_type == 'revenue':
        query = Bill.query
        if start_date:
            query = query.filter(Bill.invoice_date >= start_date)
        if end_date:
            query = query.filter(Bill.invoice_date <= end_date)
        if doctor_id:
            query = query.filter_by(doctor_id=doctor_id)
        if status:
            query = query.filter_by(payment_status=status)
        report_data = query.order_by(Bill.invoice_date.desc()).all()

    elif report_type == 'patients':
        query = Patient.query
        if start_date:
            query = query.filter(Patient.created_at >= datetime.combine(start_date, datetime.min.time()))
        if end_date:
            query = query.filter(Patient.created_at <= datetime.combine(end_date, datetime.max.time()))
        report_data = query.order_by(Patient.created_at.desc()).all()

    elif report_type == 'doctors':
        query = Doctor.query
        if doctor_id:
            query = query.filter_by(id=doctor_id)
        report_data = query.order_by(Doctor.name.asc()).all()

    return render_template(
        'reports/index.html',
        report_type=report_type,
        report_data=report_data,
        doctors=doctors,
        start_date=start_date_str,
        end_date=end_date_str,
        doctor_id=doctor_id,
        status=status
    )


@reports_bp.route('/export/csv')
@login_required
@staff_required
def export_csv():
    report_type = request.args.get('report_type', 'appointments')
    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')
    doctor_id = request.args.get('doctor_id', type=int)
    status = request.args.get('status', '')

    start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None

    output = io.StringIO()
    writer = csv.writer(output)

    if report_type == 'appointments':
        writer.writerow(['Appointment ID', 'Patient Name', 'Doctor Name', 'Date', 'Time', 'Status', 'Reason'])
        query = Appointment.query
        if start_date:
            query = query.filter(Appointment.appointment_date >= start_date)
        if end_date:
            query = query.filter(Appointment.appointment_date <= end_date)
        if doctor_id:
            query = query.filter_by(doctor_id=doctor_id)
        if status:
            query = query.filter_by(status=status)
        
        for app in query.all():
            writer.writerow([
                app.appointment_id,
                app.patient.name if app.patient else 'N/A',
                f"Dr. {app.doctor.name}" if app.doctor else 'N/A',
                app.appointment_date.strftime('%Y-%m-%d'),
                app.appointment_time,
                app.status,
                app.reason or ''
            ])

    elif report_type == 'revenue':
        writer.writerow(['Invoice ID', 'Patient Name', 'Doctor Name', 'Total Amount', 'Amount Paid', 'Balance Due', 'Payment Status', 'Date'])
        query = Bill.query
        if start_date:
            query = query.filter(Bill.invoice_date >= start_date)
        if end_date:
            query = query.filter(Bill.invoice_date <= end_date)
        if doctor_id:
            query = query.filter_by(doctor_id=doctor_id)
        if status:
            query = query.filter_by(payment_status=status)

        for bill in query.all():
            writer.writerow([
                bill.invoice_id,
                bill.patient.name if bill.patient else 'N/A',
                f"Dr. {bill.doctor.name}" if bill.doctor else 'N/A',
                f"{bill.total_amount:.2f}",
                f"{bill.amount_paid:.2f}",
                f"{bill.balance_due:.2f}",
                bill.payment_status,
                bill.invoice_date.strftime('%Y-%m-%d')
            ])

    elif report_type == 'patients':
        writer.writerow(['Patient ID', 'Name', 'Gender', 'DOB', 'Phone', 'Email', 'Blood Group', 'Created At'])
        query = Patient.query
        if start_date:
            query = query.filter(Patient.created_at >= datetime.combine(start_date, datetime.min.time()))
        if end_date:
            query = query.filter(Patient.created_at <= datetime.combine(end_date, datetime.max.time()))

        for pat in query.all():
            writer.writerow([
                pat.patient_id,
                pat.name,
                pat.gender,
                pat.date_of_birth.strftime('%Y-%m-%d') if pat.date_of_birth else '',
                pat.phone,
                pat.email or '',
                pat.blood_group or '',
                pat.created_at.strftime('%Y-%m-%d')
            ])

    output.seek(0)
    filename = f"{report_type}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename={filename}"}
    )
