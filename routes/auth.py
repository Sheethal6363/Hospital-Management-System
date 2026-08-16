from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from utils.helpers import generate_patient_id, generate_doctor_id

auth_bp = Blueprint('auth', __name__)

def redirect_by_role(user):
    if not user or not hasattr(user, 'role'):
        return redirect(url_for('auth.login'))
    
    role = (user.role or '').strip().lower()
    if role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
    elif role == 'doctor':
        return redirect(url_for('dashboard.doctor_dashboard'))
    elif role == 'receptionist':
        return redirect(url_for('dashboard.receptionist_dashboard'))
    elif role == 'patient':
        return redirect(url_for('dashboard.patient_dashboard'))
    else:
        logout_user()
        flash('Invalid user role.', 'danger')
        return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect_by_role(current_user)
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = True if request.form.get('remember') else False

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash('Invalid email or password. Please try again.', 'danger')
            return redirect(url_for('auth.login'))

        login_user(user, remember=remember)
        flash(f'Welcome back, {user.name}!', 'success')
        
        next_page = request.args.get('next')
        if next_page and next_page.startswith('/'):
            return redirect(next_page)
        
        return redirect_by_role(user)

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect_by_role(current_user)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        role_input = request.form.get('role', 'patient').strip()

        role_lower = role_input.lower()
        role_map = {
            'admin': 'Admin',
            'doctor': 'Doctor',
            'receptionist': 'Receptionist',
            'patient': 'Patient'
        }
        role = role_map.get(role_lower, 'Patient')

        if not name or not email or not password:
            flash('Please fill in all required fields.', 'warning')
            return redirect(url_for('auth.register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.register'))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email already exists.', 'danger')
            return redirect(url_for('auth.register'))

        user = User(name=name, email=email, phone=phone, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        # If role is Patient, automatically create Patient record
        if role.lower() == 'patient':
            patient = Patient(
                patient_id=generate_patient_id(),
                user_id=user.id,
                name=name,
                email=email,
                phone=phone,
                date_of_birth=datetime.strptime('1995-01-01', '%Y-%m-%d').date(),
                gender='Other',
                blood_group='O+'
            )
            db.session.add(patient)
            db.session.commit()
        elif role.lower() == 'doctor':
            doctor = Doctor(
                doctor_id=generate_doctor_id(),
                user_id=user.id,
                name=name,
                email=email,
                phone=phone,
                specialization='General Medicine',
                qualification='MBBS',
                experience=2,
                consultation_fee=50.0
            )
            db.session.add(doctor)
            db.session.commit()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')



@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))
