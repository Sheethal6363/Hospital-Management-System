from datetime import datetime
from models import db

class Prescription(db.Model):
    __tablename__ = 'prescriptions'

    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.String(30), unique=True, nullable=False, index=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    medical_record_id = db.Column(db.Integer, db.ForeignKey('medical_records.id'), nullable=True)
    prescription_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    diagnosis = db.Column(db.String(255), nullable=True)
    instructions = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    items = db.relationship('PrescriptionItem', backref='prescription', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Prescription {self.prescription_id}>'


class PrescriptionItem(db.Model):
    __tablename__ = 'prescription_items'

    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'), nullable=False)
    medicine = db.Column(db.String(150), nullable=False)
    dosage = db.Column(db.String(100), nullable=False)        # e.g., "500mg", "1 tablet"
    frequency = db.Column(db.String(100), nullable=False)     # e.g., "Twice daily", "1-0-1"
    duration = db.Column(db.String(100), nullable=False)      # e.g., "5 days"
    instructions = db.Column(db.String(255), nullable=True)   # e.g., "After food"

    def __repr__(self):
        return f'<PrescriptionItem {self.medicine} ({self.dosage})>'
