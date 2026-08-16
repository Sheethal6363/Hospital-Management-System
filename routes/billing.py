from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import db
from models.billing import Bill
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from utils.decorators import role_required, staff_required
from utils.helpers import generate_invoice_id

billing_bp = Blueprint('billing', __name__, url_prefix='/billing')

@billing_bp.route('/')
@login_required
def index():
    status_filter = request.args.get('status', '').strip()
    query_search = request.args.get('q', '').strip()

    bills_query = Bill.query

    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if patient:
            bills_query = bills_query.filter_by(patient_id=patient.id)
        else:
            bills_query = bills_query.filter_by(patient_id=-1)

    if status_filter:
        bills_query = bills_query.filter_by(payment_status=status_filter)

    if query_search:
        search = f"%{query_search}%"
        bills_query = bills_query.join(Patient).filter(
            (Bill.invoice_id.ilike(search)) |
            (Patient.name.ilike(search)) |
            (Patient.patient_id.ilike(search))
        )

    bills = bills_query.order_by(Bill.invoice_date.desc()).all()
    return render_template('billing/index.html', bills=bills, status_filter=status_filter, query_search=query_search)


@billing_bp.route('/invoice/<int:id>')
@login_required
def invoice(id):
    bill = Bill.query.get_or_404(id)

    if current_user.is_patient():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or bill.patient_id != patient.id:
            flash('Access Denied.', 'danger')
            return abort(403)

    return render_template('billing/invoice.html', bill=bill)


@billing_bp.route('/add', methods=['GET', 'POST'])
@login_required
@staff_required
def add():
    patient_id = request.args.get('patient_id', type=int)
    appointment_id = request.args.get('appointment_id', type=int)

    patients = Patient.query.order_by(Patient.name.asc()).all()
    doctors = Doctor.query.filter_by(is_active=True).all()
    appointments = Appointment.query.filter(Appointment.status.in_(['Confirmed', 'Completed', 'Scheduled'])).all()

    if request.method == 'POST':
        pat_id = request.form.get('patient_id', type=int)
        doc_id = request.form.get('doctor_id', type=int)
        app_id = request.form.get('appointment_id', type=int)

        consultation_fee = request.form.get('consultation_fee', 0.0, type=float)
        medicine_charges = request.form.get('medicine_charges', 0.0, type=float)
        lab_charges = request.form.get('lab_charges', 0.0, type=float)
        room_charges = request.form.get('room_charges', 0.0, type=float)
        other_charges = request.form.get('other_charges', 0.0, type=float)

        discount = request.form.get('discount', 0.0, type=float)
        tax = request.form.get('tax', 5.0, type=float)
        amount_paid = request.form.get('amount_paid', 0.0, type=float)
        payment_method = request.form.get('payment_method', 'Cash')

        if not pat_id:
            flash('Please select a patient.', 'danger')
            return redirect(url_for('billing.add'))

        # If doctor selected and consultation_fee is 0, default to doctor fee
        if doc_id and consultation_fee == 0.0:
            doc = Doctor.query.get(doc_id)
            if doc:
                consultation_fee = doc.consultation_fee

        inv_id = generate_invoice_id()

        bill = Bill(
            invoice_id=inv_id,
            patient_id=pat_id,
            doctor_id=doc_id if doc_id else None,
            appointment_id=app_id if app_id else None,
            consultation_fee=consultation_fee,
            medicine_charges=medicine_charges,
            lab_charges=lab_charges,
            room_charges=room_charges,
            other_charges=other_charges,
            discount=discount,
            tax=tax,
            amount_paid=amount_paid,
            payment_method=payment_method,
            invoice_date=datetime.utcnow().date()
        )

        bill.calculate_totals()

        db.session.add(bill)
        db.session.commit()

        flash(f'Invoice ({bill.invoice_id}) generated successfully!', 'success')
        return redirect(url_for('billing.invoice', id=bill.id))

    return render_template(
        'billing/form.html',
        patients=patients,
        doctors=doctors,
        appointments=appointments,
        selected_patient_id=patient_id,
        selected_appointment_id=appointment_id
    )


@billing_bp.route('/pay/<int:id>', methods=['POST'])
@login_required
@staff_required
def process_payment(id):
    bill = Bill.query.get_or_404(id)
    payment_amount = request.form.get('payment_amount', 0.0, type=float)
    payment_method = request.form.get('payment_method', 'Cash')

    if payment_amount <= 0:
        flash('Payment amount must be greater than zero.', 'warning')
        return redirect(url_for('billing.invoice', id=bill.id))

    bill.amount_paid = (bill.amount_paid or 0.0) + payment_amount
    bill.payment_method = payment_method
    bill.calculate_totals()

    db.session.commit()
    flash(f'Payment of ${payment_amount:.2f} processed successfully!', 'success')
    return redirect(url_for('billing.invoice', id=bill.id))
