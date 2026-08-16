# HealthPulse Hospital Management System (HMS)

> A modern, responsive, full-stack SaaS Hospital Management System built with Python, Flask, Flask-SQLAlchemy, Flask-Login, Bootstrap 5, Chart.js, HTML5, CSS3, and JavaScript.

---

## 🌟 Key Features

### 🏥 1. Public Landing Homepage
- **Medical Hero Section**: "Quality Healthcare, Smarter Management".
- **24/7 Emergency Hotline**: Quick callouts for emergency ambulance & medical support.
- **Services & Specialties**: Cardiology, Pediatrics, Neurology, Orthopedics, Dermatology, General Medicine.
- **Doctor Roster Cards**: Displays active doctor qualifications, availability schedules, and consultation fees.

### 🔐 2. Security & Role-Based Access Control (RBAC)
- **4 Distinct User Roles**:
  - **Admin**: Full system management (Users, Doctors, Patients, Appointments, Medical Records, Prescriptions, Billing, Reports).
  - **Doctor**: View assigned appointments and patients, record medical consultations, issue multi-item electronic prescriptions.
  - **Receptionist**: Patient registration, appointment scheduling, billing generation, payment processing.
  - **Patient**: View personal profile, medical history timeline, upcoming appointments, prescriptions, and invoices.
- **Security Features**:
  - Werkzeug salted password hashing.
  - Role enforcement via `@role_required` decorators.
  - Patient Data Privacy Isolation (Patients can never view other patients' medical records or bills).
  - CSRF & SQL Injection protection via SQLAlchemy ORM.

### 📊 3. SaaS Dashboard & Visual Analytics
- **Overview Stat Cards**: Total Patients, Active Doctors, Today's Appointments, Pending Appointments, Revenue, Outstanding Bills.
- **Chart.js Interactive Visualizations**:
  - **Monthly Revenue Trend** (Bar Chart)
  - **Appointment Status Distribution** (Doughnut Chart)
  - **Doctor Specialties Breakdown** (Pie Chart)
  - **Patient Registrations Growth** (Line Chart)
- **Quick Action Buttons**: 1-click access to Add Patient, Add Doctor, Book Appointment, and Generate Invoice.

### 📋 4. Patient Management Module
- Automated unique Patient ID generation (`PAT-2026-0001`).
- Complete profile CRUD: Name, DOB, Gender, Blood Group, Phone, Email, Address, Emergency Contact, Medical Conditions, Allergies.
- **Chronological Medical History Timeline**: Visual visit history detailing Visit Date, Symptoms, Diagnosis, Treatment, Prescriptions, and Invoices.

### 🩺 5. Doctor Management Module
- Automated unique Doctor ID generation (`DOC-2026-0001`).
- Specialization filter pills and search by qualification/experience.
- Doctor profiles detailing consultation fee, availability schedule, and assigned appointments.

### 📅 6. Appointment Booking & Double-Booking Prevention
- **Conflict Prevention Algorithm**: Automatically verifies doctor slot availability and prevents double-booking a doctor on the same date and time.
- Status workflow: `Scheduled` ➔ `Confirmed` ➔ `Completed` ➔ `Cancelled` / `No Show`.
- Filter appointments by date picker, doctor, patient, or status.

### 📝 7. Medical Records & Consultation Notes
- Clinical visit logging: Symptoms, Diagnosis, Treatment Plan, Doctor Notes, and Follow-Up Date.
- Automatic linkage to appointment status completion.

### 💊 8. Multi-Item Electronic Prescriptions
- Unique Prescription ID generation (`PRES-2026-0001`).
- Dynamic prescription builder supporting multiple medication items per prescription.
- **Printable Electronic Prescription Layout**: Official clinic letterhead with Rx symbol, dosage, frequency, duration, doctor signature block, and direct `window.print()` support.

### 💳 9. Billing & Payment System
- Unique Tax Invoice ID generation (`INV-2026-0001`).
- **Itemized Charges Breakdown**: Consultation fee, Pharmacy/Medicine, Laboratory tests, Ward room charges, Other charges.
- Automated totals calculation: Subtotal, Discount, Tax %, Grand Total, Amount Paid, Balance Due.
- Payment status tracking: `Paid`, `Pending`, `Partially Paid`.
- Payment Modal to record payments via Cash, Credit/Debit Card, UPI, or Online Banking.
- **Printable Official Tax Invoice**: Professional layout with hospital details, GST tax ID, itemized table, and signature line.

### 🔍 10. Dynamic Search & Filter
- Topbar AJAX Live Search across patients and doctors without page reload.
- Module-specific table search and filters.

### 🌓 11. Responsive Design & Dark Mode
- Theme Switcher toggling Light/Dark theme, persisted in `localStorage`.
- Fully responsive layout for Desktop, Tablet, and Mobile screens with sliding sidebar.

### 📈 12. Reports & CSV Export
- Filterable reports by date range, doctor, report type (Appointments, Revenue, Patients, Doctors).
- 1-click **Export to CSV** downloadable files.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12, Flask 3.0.2, Flask-SQLAlchemy 3.1.1, Flask-Login 0.6.3, Werkzeug, python-dotenv
- **Frontend**: HTML5, CSS3 (Custom Glassmorphism SaaS CSS), JavaScript (ES6+), Bootstrap 5.3, FontAwesome 6
- **Charts**: Chart.js 4.4
- **Database**: SQLite default (`instance/hospital.db`), structured with SQLAlchemy ORM for easy migration to MySQL / PostgreSQL
- **Testing**: Python `unittest` test suite

---

## 🔑 Demo Login Credentials

For quick evaluation during college project demonstrations, use the following pre-seeded credentials:

| Role | Email | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@hospital.com` | `admin123` | Full administrative control & report exports |
| **Doctor** | `doctor@hospital.com` | `doctor123` | Clinical notes, patient history, e-prescriptions |
| **Doctor** | `doctor2@hospital.com` | `doctor123` | Pediatric consultations |
| **Receptionist** | `receptionist@hospital.com` | `reception123` | Patient registration, appointments, billing |
| **Patient** | `patient@hospital.com` | `patient123` | Personal profile, appointments, prescriptions, bills |

*(Note: The login page includes 1-click Quick Demo Login buttons for instant access.)*

---

## 🚀 Installation & Setup Instructions

### 1. Clone & Navigate to Project Directory
```bash
cd Hospital-Management-System
```

### 2. Create & Activate Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database & Seed Demo Data
```bash
python seed.py
```

### 5. Run the Application
```bash
python app.py
```

Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 🧪 Running Automated Tests

To execute the automated test suite covering authentication, RBAC, appointment conflict prevention, billing math, and API endpoints:

```bash
python -m unittest tests/test_app.py
```

---

## 🔌 REST API Endpoints

The system provides standard JSON REST endpoints:

- `GET /api/patients` - Retrieve JSON list of patients
- `GET /api/doctors` - Retrieve JSON list of doctors
- `GET /api/patients/<id>` - Retrieve JSON patient detail
- `GET /api/dashboard/stats` - Chart.js metrics payload
- `GET /api/search/patients?q=term` - Live AJAX patient search
- `GET /api/search/doctors?q=term` - Live AJAX doctor search

---

## 🔮 Future Enhancements

1. **SMS & Email Notifications**: Automated appointment reminders via Twilio or SendGrid.
2. **Telemedicine Video Calls**: WebRTC integration for online doctor consultations.
3. **Lab Report PDF Uploads**: Attachment uploading for blood tests and X-Ray scans.
