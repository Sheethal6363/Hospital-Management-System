from datetime import datetime
from models import db
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.prescription import Prescription
from models.billing import Bill

def generate_patient_id():
    year = datetime.utcnow().strftime('%Y')
    count = Patient.query.count() + 1
    patient_id = f"PAT-{year}-{count:04d}"
    while Patient.query.filter_by(patient_id=patient_id).first():
        count += 1
        patient_id = f"PAT-{year}-{count:04d}"
    return patient_id

def generate_doctor_id():
    year = datetime.utcnow().strftime('%Y')
    count = Doctor.query.count() + 1
    doctor_id = f"DOC-{year}-{count:04d}"
    while Doctor.query.filter_by(doctor_id=doctor_id).first():
        count += 1
        doctor_id = f"DOC-{year}-{count:04d}"
    return doctor_id

def generate_appointment_id():
    year = datetime.utcnow().strftime('%Y')
    count = Appointment.query.count() + 1
    app_id = f"APP-{year}-{count:04d}"
    while Appointment.query.filter_by(appointment_id=app_id).first():
        count += 1
        app_id = f"APP-{year}-{count:04d}"
    return app_id

def generate_prescription_id():
    year = datetime.utcnow().strftime('%Y')
    count = Prescription.query.count() + 1
    pres_id = f"PRES-{year}-{count:04d}"
    while Prescription.query.filter_by(prescription_id=pres_id).first():
        count += 1
        pres_id = f"PRES-{year}-{count:04d}"
    return pres_id

def generate_invoice_id():
    year = datetime.utcnow().strftime('%Y')
    count = Bill.query.count() + 1
    inv_id = f"INV-{year}-{count:04d}"
    while Bill.query.filter_by(invoice_id=inv_id).first():
        count += 1
        inv_id = f"INV-{year}-{count:04d}"
    return inv_id
