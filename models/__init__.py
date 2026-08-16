from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models to register SQLAlchemy mapper relationships
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.medical_record import MedicalRecord
from models.prescription import Prescription
from models.billing import Bill

