import unittest
from datetime import datetime, timedelta
from app import create_app
from config import Config
from models import db
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.billing import Bill
from utils.helpers import (
    generate_patient_id, generate_doctor_id, generate_appointment_id, generate_invoice_id
)

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test-secret-key-2026'
    WTF_CSRF_ENABLED = False


class HMSTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    # 1. Startup & Auth Tests
    def test_user_registration_and_login(self):
        # Register Admin
        response = self.client.post('/register', data={
            'name': 'Test Admin',
            'email': 'admin@test.com',
            'phone': '1234567890',
            'password': 'password123',
            'confirm_password': 'password123',
            'role': 'Admin'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)

        user = User.query.filter_by(email='admin@test.com').first()
        self.assertIsNotNone(user)
        self.assertTrue(user.check_password('password123'))
        self.assertEqual(user.role, 'Admin')

        # Login
        login_res = self.client.post('/login', data={
            'email': 'admin@test.com',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Welcome back, Test Admin!', login_res.data)

    def test_invalid_login_credentials(self):
        res = self.client.post('/login', data={
            'email': 'nonexistent@test.com',
            'password': 'wrongpassword'
        }, follow_redirects=True)
        self.assertIn(b'Invalid email or password', res.data)

    # 2. Role-Based Access Control (RBAC) Test
    def test_rbac_patient_restrictions(self):
        # Create Patient User
        user = User(name='Patient Joe', email='joe@test.com', role='Patient')
        user.set_password('pass123')
        db.session.add(user)
        db.session.commit()

        # Login as Patient
        self.client.post('/login', data={'email': 'joe@test.com', 'password': 'pass123'})

        # Try to access Admin Add Doctor route
        response = self.client.get('/doctors/add')
        self.assertEqual(response.status_code, 403)

    # 3. Patient Creation & ID Generator Test
    def test_patient_creation(self):
        pat_id = generate_patient_id()
        self.assertTrue(pat_id.startswith('PAT-2026-'))

        patient = Patient(
            patient_id=pat_id,
            name='Jane Doe',
            date_of_birth=datetime(1995, 5, 15).date(),
            gender='Female',
            phone='9876543210',
            blood_group='A+'
        )
        db.session.add(patient)
        db.session.commit()

        saved = Patient.query.filter_by(patient_id=pat_id).first()
        self.assertIsNotNone(saved)
        self.assertEqual(saved.name, 'Jane Doe')
        self.assertGreater(saved.age, 20)

    # 4. Doctor Creation & ID Generator Test
    def test_doctor_creation(self):
        doc_id = generate_doctor_id()
        self.assertTrue(doc_id.startswith('DOC-2026-'))

        doctor = Doctor(
            doctor_id=doc_id,
            name='Dr. Smith',
            specialization='Cardiology',
            qualification='MD',
            experience=10,
            phone='5551234',
            email='smith@test.com',
            consultation_fee=100.0
        )
        db.session.add(doctor)
        db.session.commit()

        saved = Doctor.query.filter_by(doctor_id=doc_id).first()
        self.assertIsNotNone(saved)
        self.assertEqual(saved.specialization, 'Cardiology')

    # 5. Appointment Conflict & Double-Booking Prevention Test
    def test_appointment_double_booking_prevention(self):
        # Create Patient & Doctor
        pat = Patient(patient_id=generate_patient_id(), name='P1', date_of_birth=datetime(1990, 1, 1).date(), gender='Male', phone='111')
        doc = Doctor(doctor_id=generate_doctor_id(), name='D1', specialization='General', qualification='MBBS', phone='222', email='d1@test.com')
        db.session.add_all([pat, doc])
        db.session.commit()

        target_date = datetime.utcnow().date() + timedelta(days=2)
        target_slot = '10:00 AM'

        # Book first appointment
        app1 = Appointment(
            appointment_id=generate_appointment_id(),
            patient_id=pat.id,
            doctor_id=doc.id,
            appointment_date=target_date,
            appointment_time=target_slot,
            status='Scheduled'
        )
        db.session.add(app1)
        db.session.commit()

        # Login as Admin to attempt double booking via client
        admin = User(name='Admin', email='admin@test.com', role='Admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        self.client.post('/login', data={'email': 'admin@test.com', 'password': 'admin123'})

        # Attempt booking second appointment with same doctor at exact same date & time slot
        res = self.client.post('/appointments/book', data={
            'patient_id': pat.id,
            'doctor_id': doc.id,
            'appointment_date': target_date.strftime('%Y-%m-%d'),
            'appointment_time': target_slot,
            'reason': 'Second booking attempt'
        }, follow_redirects=True)

        self.assertIn(b'Conflict Error', res.data)
        # Verify only 1 appointment exists in database for this date/time
        count = Appointment.query.filter_by(doctor_id=doc.id, appointment_date=target_date, appointment_time=target_slot).count()
        self.assertEqual(count, 1)

    # 6. Billing Math Calculation Test
    def test_billing_totals_calculation(self):
        pat = Patient(patient_id=generate_patient_id(), name='P2', date_of_birth=datetime(1990, 1, 1).date(), gender='Female', phone='333')
        db.session.add(pat)
        db.session.commit()

        bill = Bill(
            invoice_id=generate_invoice_id(),
            patient_id=pat.id,
            consultation_fee=100.0,
            medicine_charges=50.0,
            lab_charges=50.0,
            discount=20.0,  # Subtotal 200 - 20 = 180 taxable
            tax=10.0,       # 10% of 180 = 18 tax => Grand Total = 198.0
            amount_paid=100.0
        )
        bill.calculate_totals()
        db.session.add(bill)
        db.session.commit()

        self.assertEqual(bill.total_amount, 198.0)
        self.assertEqual(bill.balance_due, 98.0)
        self.assertEqual(bill.payment_status, 'Partially Paid')

    # 8. Role Dashboard Redirection Tests
    def test_role_dashboard_redirection(self):
        # Create users for each role
        admin = User(name='Admin User', email='admin@role.com', role='Admin')
        admin.set_password('pass123')
        
        doctor_u = User(name='Dr. Doctor User', email='doc@role.com', role='Doctor')
        doctor_u.set_password('pass123')
        
        receptionist = User(name='Recep User', email='recep@role.com', role='Receptionist')
        receptionist.set_password('pass123')
        
        patient_u = User(name='Patient User', email='patient@role.com', role='Patient')
        patient_u.set_password('pass123')
        
        db.session.add_all([admin, doctor_u, receptionist, patient_u])
        db.session.commit()

        # Admin login redirect
        res_admin = self.client.post('/login', data={'email': 'admin@role.com', 'password': 'pass123'})
        self.assertEqual(res_admin.status_code, 302)
        self.assertIn('/admin/dashboard', res_admin.headers['Location'])
        self.client.get('/logout')

        # Doctor login redirect
        res_doc = self.client.post('/login', data={'email': 'doc@role.com', 'password': 'pass123'})
        self.assertEqual(res_doc.status_code, 302)
        self.assertIn('/doctor/dashboard', res_doc.headers['Location'])
        self.client.get('/logout')

        # Receptionist login redirect
        res_recep = self.client.post('/login', data={'email': 'recep@role.com', 'password': 'pass123'})
        self.assertEqual(res_recep.status_code, 302)
        self.assertIn('/receptionist/dashboard', res_recep.headers['Location'])
        self.client.get('/logout')

        # Patient login redirect
        res_pat = self.client.post('/login', data={'email': 'patient@role.com', 'password': 'pass123'})
        self.assertEqual(res_pat.status_code, 302)
        self.assertIn('/patient/dashboard', res_pat.headers['Location'])
        self.client.get('/logout')

    # 9. Dashboard Access Control (URL Manipulation Prevention)
    def test_dashboard_url_manipulation_prevention(self):
        # Create Doctor User
        doc_u = User(name='Dr. Smith', email='doc_test@role.com', role='Doctor')
        doc_u.set_password('pass123')
        db.session.add(doc_u)
        db.session.commit()

        # Login as Doctor
        self.client.post('/login', data={'email': 'doc_test@role.com', 'password': 'pass123'})

        # Doctor attempts entering Admin Dashboard URL
        res = self.client.get('/admin/dashboard')
        self.assertEqual(res.status_code, 403)
        self.client.get('/logout')

        # Create Patient User
        pat_u = User(name='John Smith', email='pat_test@role.com', role='Patient')
        pat_u.set_password('pass123')
        db.session.add(pat_u)
        db.session.commit()

        # Login as Patient
        self.client.post('/login', data={'email': 'pat_test@role.com', 'password': 'pass123'})

        # Patient attempts entering Admin Dashboard & Receptionist Dashboard URLs
        self.assertEqual(self.client.get('/admin/dashboard').status_code, 403)
        self.assertEqual(self.client.get('/receptionist/dashboard').status_code, 403)
        self.client.get('/logout')

    # 10. Patient Data Isolation Test
    def test_patient_data_isolation(self):
        # Create 2 Patients with User accounts
        u1 = User(name='Patient One', email='p1@test.com', role='Patient')
        u1.set_password('pass123')
        u2 = User(name='Patient Two', email='p2@test.com', role='Patient')
        u2.set_password('pass123')
        db.session.add_all([u1, u2])
        db.session.commit()

        p1 = Patient(patient_id='PAT-001', user_id=u1.id, name='Patient One', date_of_birth=datetime(1990, 1, 1).date(), gender='Male', phone='100')
        p2 = Patient(patient_id='PAT-002', user_id=u2.id, name='Patient Two', date_of_birth=datetime(1992, 2, 2).date(), gender='Female', phone='200')
        db.session.add_all([p1, p2])
        db.session.commit()

        # Login as Patient One
        self.client.post('/login', data={'email': 'p1@test.com', 'password': 'pass123'})

        # Access own detail page -> 200 OK
        res_own = self.client.get(f'/patients/{p1.id}')
        self.assertEqual(res_own.status_code, 200)

        # Attempt to access Patient Two detail page -> 403 Forbidden
        res_other = self.client.get(f'/patients/{p2.id}')
        self.assertEqual(res_other.status_code, 403)


if __name__ == '__main__':
    unittest.main()

