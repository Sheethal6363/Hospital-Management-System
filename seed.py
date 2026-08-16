import os
from datetime import datetime, timedelta
from app import create_app
from models import db
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.medical_record import MedicalRecord
from models.prescription import Prescription, PrescriptionItem
from models.billing import Bill
from utils.helpers import (
    generate_patient_id, generate_doctor_id, generate_appointment_id,
    generate_prescription_id, generate_invoice_id
)

app = create_app()

def seed_database():
    with app.app_context():
        print("Resetting database tables...")
        db.drop_all()
        db.create_all()

        print("Seeding Users...")
        # 1. Admin User
        admin_user = User(name="Hospital Administrator", email="admin@hospital.com", role="Admin", phone="+91 98765 43210")
        admin_user.set_password("admin123")
        db.session.add(admin_user)

        # 2. Doctor Users & Doctor Profiles (Fees in Indian Rupees ₹)
        doctors_data = [
            {
                "name": "Robert Chen", "email": "doctor@hospital.com", "spec": "Cardiology",
                "qual": "MBBS, MD (Cardiology), FACC", "exp": 12, "fee": 800.0, "avail": "Mon-Thu 09:00 AM - 04:00 PM",
                "phone": "+91 98765 43211"
            },
            {
                "name": "Elena Rostova", "email": "doctor2@hospital.com", "spec": "Pediatrics",
                "qual": "MBBS, DCH, MD (Pediatrics)", "exp": 9, "fee": 500.0, "avail": "Mon-Fri 10:00 AM - 05:00 PM",
                "phone": "+91 98765 43212"
            },
            {
                "name": "Marcus Vance", "email": "doctor3@hospital.com", "spec": "Neurology",
                "qual": "MBBS, DM (Neurology)", "exp": 15, "fee": 1000.0, "avail": "Tue-Sat 09:00 AM - 03:00 PM",
                "phone": "+91 98765 43213"
            },
            {
                "name": "Sophia Martinez", "email": "doctor4@hospital.com", "spec": "Orthopedics",
                "qual": "MBBS, MS (Orthopedics)", "exp": 8, "fee": 700.0, "avail": "Mon-Fri 08:30 AM - 03:30 PM",
                "phone": "+91 98765 43214"
            },
            {
                "name": "Aisha Patel", "email": "doctor5@hospital.com", "spec": "Dermatology",
                "qual": "MBBS, MD (Dermatology)", "exp": 7, "fee": 600.0, "avail": "Mon-Fri 11:00 AM - 06:00 PM",
                "phone": "+91 98765 43215"
            }
        ]

        doctor_objs = []
        for i, d_data in enumerate(doctors_data):
            doc_u = User(name=f"Dr. {d_data['name']}", email=d_data['email'], role="Doctor", phone=d_data['phone'])
            doc_u.set_password("doctor123")
            db.session.add(doc_u)
            db.session.flush()

            doc_p = Doctor(
                doctor_id=f"DOC-2026-{i+1:04d}",
                user_id=doc_u.id,
                name=d_data['name'],
                specialization=d_data['spec'],
                qualification=d_data['qual'],
                experience=d_data['exp'],
                phone=d_data['phone'],
                email=d_data['email'],
                consultation_fee=d_data['fee'],
                availability=d_data['avail'],
                joining_date=datetime.utcnow().date() - timedelta(days=365*(i+1))
            )
            db.session.add(doc_p)
            doctor_objs.append(doc_p)

        # 3. Receptionist User
        receptionist_user = User(name="Clara Oswald", email="receptionist@hospital.com", role="Receptionist", phone="+91 98765 43219")
        receptionist_user.set_password("reception123")
        db.session.add(receptionist_user)

        # 4. Patient Users & Profiles
        patients_data = [
            {"name": "John Miller", "email": "patient@hospital.com", "dob": "1988-04-12", "gender": "Male", "bg": "O+", "phone": "+91 98765 00001", "cond": "Hypertension", "all": "Penicillin"},
            {"name": "Sarah Jenkins", "email": "patient2@hospital.com", "dob": "1992-09-25", "gender": "Female", "bg": "A+", "phone": "+91 98765 00002", "cond": "Asthma", "all": "Peanuts"},
            {"name": "Michael Brown", "email": "patient3@hospital.com", "dob": "1975-01-30", "gender": "Male", "bg": "B+", "phone": "+91 98765 00003", "cond": "Type 2 Diabetes", "all": "None"},
            {"name": "Emily Davis", "email": "patient4@hospital.com", "dob": "1998-06-18", "gender": "Female", "bg": "AB+", "phone": "+91 98765 00004", "cond": "Migraine", "all": "Sulfa drugs"},
            {"name": "David Wilson", "email": "patient5@hospital.com", "dob": "1982-11-05", "gender": "Male", "bg": "O-", "phone": "+91 98765 00005", "cond": "High Cholesterol", "all": "Aspirin"},
            {"name": "Jessica Taylor", "email": "patient6@hospital.com", "dob": "1990-03-22", "gender": "Female", "bg": "A-", "phone": "+91 98765 00006", "cond": "Thyroid", "all": "None"},
            {"name": "James Anderson", "email": "patient7@hospital.com", "dob": "1969-08-14", "gender": "Male", "bg": "B-", "phone": "+91 98765 00007", "cond": "Osteoarthritis", "all": "Ibuprofen"},
            {"name": "Amanda Thomas", "email": "patient8@hospital.com", "dob": "2001-12-01", "gender": "Female", "bg": "O+", "phone": "+91 98765 00008", "cond": "None", "all": "Latex"},
            {"name": "Robert Jackson", "email": "patient9@hospital.com", "dob": "1994-07-07", "gender": "Male", "bg": "AB-", "phone": "+91 98765 00009", "cond": "Acid Reflux", "all": "None"},
            {"name": "Lisa White", "email": "patient10@hospital.com", "dob": "1985-05-19", "gender": "Female", "bg": "O+", "phone": "+91 98765 00010", "cond": "Eczema", "all": "Dust Mites"}
        ]

        patient_objs = []
        for i, p_data in enumerate(patients_data):
            pat_u = User(name=p_data['name'], email=p_data['email'], role="Patient", phone=p_data['phone'])
            pat_u.set_password("patient123")
            db.session.add(pat_u)
            db.session.flush()

            pat_p = Patient(
                patient_id=f"PAT-2026-{i+1:04d}",
                user_id=pat_u.id,
                name=p_data['name'],
                email=p_data['email'],
                phone=p_data['phone'],
                date_of_birth=datetime.strptime(p_data['dob'], "%Y-%m-%d").date(),
                gender=p_data['gender'],
                blood_group=p_data['bg'],
                address=f"{100 + i*12} Healthcare Nagar, Block {i+1}",
                emergency_contact=f"Relative of {p_data['name']}",
                emergency_phone=f"+91 98765 9990{i}",
                medical_conditions=p_data['cond'],
                allergies=p_data['all'],
                created_at=datetime.utcnow() - timedelta(days=60 - i*5)
            )
            db.session.add(pat_p)
            patient_objs.append(pat_p)

        db.session.commit()

        # 5. Appointments
        today = datetime.utcnow().date()
        time_slots = ["09:30 AM", "10:30 AM", "11:30 AM", "02:00 PM", "03:30 PM"]
        statuses = ["Scheduled", "Confirmed", "Completed", "Cancelled", "Completed"]

        appointment_objs = []
        for i in range(15):
            pat = patient_objs[i % len(patient_objs)]
            doc = doctor_objs[i % len(doctor_objs)]
            app_date = today + timedelta(days=(i - 7))
            slot = time_slots[i % len(time_slots)]
            status = statuses[i % len(statuses)]

            app_rec = Appointment(
                appointment_id=f"APP-2026-{i+1:04d}",
                patient_id=pat.id,
                doctor_id=doc.id,
                appointment_date=app_date,
                appointment_time=slot,
                reason="Regular medical checkup and consultation",
                status=status,
                notes="Patient requested morning time slot."
            )
            db.session.add(app_rec)
            appointment_objs.append(app_rec)

        db.session.commit()

        # 6. Medical Records, Prescriptions, and Invoices (in ₹ INR)
        medical_conditions_sample = [
            ("Chest tightness & fatigue", "Essential Hypertension Stage 1", "Prescribed anti-hypertensive therapy, sodium restriction, and daily BP tracking."),
            ("Frequent headaches & dizziness", "Tension Headache / Cervical Strain", "Rest, posture correction exercises, and pain management."),
            ("Persistent dry cough & mild fever", "Acute Upper Respiratory Tract Infection", "Oral antibiotics, steam inhalation, and anti-pyretic medication."),
            ("Joint stiffness in knees", "Early Stage Osteoarthritis", "Physiotherapy, calcium supplements, and light exercises."),
            ("Skin rash and itching", "Contact Dermatitis", "Topical corticosteroid cream and avoiding known allergen triggers.")
        ]

        medicines_sample = [
            [("Amlodipine 5mg", "1 tablet", "Once daily", "30 days", "Morning after breakfast"), ("Lisinopril 10mg", "1 tablet", "Once daily", "30 days", "Night before sleep")],
            [("Paracetamol 500mg", "1 tablet", "Thrice daily", "5 days", "After food"), ("Ibuprofen 400mg", "1 tablet", "As needed", "5 days", "With milk or food")],
            [("Azithromycin 500mg", "1 tablet", "Once daily", "3 days", "Before food"), ("Cetirizine 10mg", "1 tablet", "Once daily", "7 days", "At bedtime")],
            [("Glucosamine 500mg", "1 capsule", "Twice daily", "60 days", "After meals"), ("Calcium + D3", "1 tablet", "Once daily", "30 days", "After lunch")],
            [("Hydrocortisone Cream 1%", "Apply thin layer", "Twice daily", "10 days", "External application"), ("Loratadine 10mg", "1 tablet", "Once daily", "10 days", "Morning")]
        ]

        for i in range(10):
            pat = patient_objs[i % len(patient_objs)]
            doc = doctor_objs[i % len(doctor_objs)]
            app_ref = appointment_objs[i % len(appointment_objs)]
            symptoms, diag, treat = medical_conditions_sample[i % len(medical_conditions_sample)]

            med_rec = MedicalRecord(
                patient_id=pat.id,
                doctor_id=doc.id,
                appointment_id=app_ref.id,
                visit_date=app_ref.appointment_date,
                symptoms=symptoms,
                diagnosis=diag,
                treatment=treat,
                notes="Patient advised to return for follow-up in 2 weeks.",
                follow_up_date=app_ref.appointment_date + timedelta(days=14)
            )
            db.session.add(med_rec)
            db.session.flush()

            pres = Prescription(
                prescription_id=f"PRES-2026-{i+1:04d}",
                patient_id=pat.id,
                doctor_id=doc.id,
                medical_record_id=med_rec.id,
                prescription_date=app_ref.appointment_date,
                diagnosis=diag,
                instructions="Drink plenty of water. Complete full course of prescribed medicines."
            )
            db.session.add(pres)
            db.session.flush()

            med_list = medicines_sample[i % len(medicines_sample)]
            for m_name, m_dos, m_freq, m_dur, m_inst in med_list:
                p_item = PrescriptionItem(
                    prescription_id=pres.id,
                    medicine=m_name,
                    dosage=m_dos,
                    frequency=m_freq,
                    duration=m_dur,
                    instructions=m_inst
                )
                db.session.add(p_item)

            consult_fee = doc.consultation_fee
            med_charge = 350.0 + (i * 50)
            lab_charge = 450.0 if i % 2 == 0 else 0.0
            room_charge = 0.0
            other_charge = 100.0

            subtotal = consult_fee + med_charge + lab_charge + room_charge + other_charge
            discount = 100.0 if i % 3 == 0 else 0.0
            tax = 5.0
            taxable = max(0.0, subtotal - discount)
            total = round(taxable + (taxable * 0.05), 2)
            
            amount_paid = total if i % 2 == 0 else (total / 2 if i % 3 == 0 else 0.0)
            balance = round(max(0.0, total - amount_paid), 2)
            
            p_status = "Paid" if balance == 0 else ("Partially Paid" if amount_paid > 0 else "Pending")

            bill = Bill(
                invoice_id=f"INV-2026-{i+1:04d}",
                patient_id=pat.id,
                doctor_id=doc.id,
                appointment_id=app_ref.id,
                consultation_fee=consult_fee,
                medicine_charges=med_charge,
                lab_charges=lab_charge,
                room_charges=room_charge,
                other_charges=other_charge,
                discount=discount,
                tax=tax,
                total_amount=total,
                amount_paid=amount_paid,
                balance_due=balance,
                payment_status=p_status,
                payment_method="UPI" if i % 2 == 0 else "Cash",
                invoice_date=app_ref.appointment_date
            )
            db.session.add(bill)

        db.session.commit()
        print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
