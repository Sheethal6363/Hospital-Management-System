from datetime import datetime
from models import db

class Doctor(db.Model):
    __tablename__ = 'doctors'

    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.String(30), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False, index=True)
    qualification = db.Column(db.String(150), nullable=False)
    experience = db.Column(db.Integer, nullable=False, default=0) # years of experience
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    consultation_fee = db.Column(db.Float, nullable=False, default=0.0)
    availability = db.Column(db.String(200), nullable=False, default='Mon-Fri 09:00 AM - 05:00 PM')
    joining_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    is_active = db.Column(db.Boolean, default=True)

    # Relationships
    appointments = db.relationship('Appointment', backref='doctor', lazy=True)
    medical_records = db.relationship('MedicalRecord', backref='doctor', lazy=True)
    prescriptions = db.relationship('Prescription', backref='doctor', lazy=True)
    bills = db.relationship('Bill', backref='doctor', lazy=True)

    def __repr__(self):
        return f'<Doctor {self.doctor_id} - Dr. {self.name} ({self.specialization})>'
