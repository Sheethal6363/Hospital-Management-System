from datetime import datetime
from models import db

class Appointment(db.Model):
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.String(30), unique=True, nullable=False, index=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.String(20), nullable=False)  # HH:MM format e.g. "10:30 AM"
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), nullable=False, default='Scheduled', index=True) 
    # Statuses: Scheduled, Confirmed, Completed, Cancelled, No Show
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    medical_records = db.relationship('MedicalRecord', backref='appointment', lazy=True)
    bills = db.relationship('Bill', backref='appointment', lazy=True)

    def __repr__(self):
        return f'<Appointment {self.appointment_id} - {self.appointment_date} {self.appointment_time}>'
