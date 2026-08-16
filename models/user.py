from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default='Patient')  # Admin, Doctor, Receptionist, Patient
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    patient_profile = db.relationship('Patient', backref='user_account', uselist=False, lazy=True)
    doctor_profile = db.relationship('Doctor', backref='user_account', uselist=False, lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role and self.role.lower() == 'admin'

    def is_doctor(self):
        return self.role and self.role.lower() == 'doctor'

    def is_receptionist(self):
        return self.role and self.role.lower() == 'receptionist'

    def is_patient(self):
        return self.role and self.role.lower() == 'patient'

    @property
    def normalized_role(self):
        return self.role.lower() if self.role else 'patient'

    def get_patient(self):
        if self.patient_profile:
            return self.patient_profile
        from models.patient import Patient
        return Patient.query.filter_by(user_id=self.id).first()

    def get_doctor(self):
        if self.doctor_profile:
            return self.doctor_profile
        from models.doctor import Doctor
        return Doctor.query.filter_by(user_id=self.id).first()

    def __repr__(self):
        return f'<User {self.email} ({self.role})>'

