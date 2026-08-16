import os
from flask import Flask, render_template, redirect, url_for
from flask_login import LoginManager
from config import Config
from models import db
from models.user import User
from models.doctor import Doctor
from models.patient import Patient

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure instance directory exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    # Auto-create tables & seed initial data if empty (essential for Render WSGI deployment)
    with app.app_context():
        try:
            db.create_all()
            if User.query.count() == 0:
                from seed import run_seed_data
                run_seed_data(reset=False)
        except Exception as e:
            print("DB init note:", e)

    login_manager = LoginManager()

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.patients import patients_bp
    from routes.doctors import doctors_bp
    from routes.appointments import appointments_bp
    from routes.medical_records import medical_records_bp
    from routes.prescriptions import prescriptions_bp
    from routes.billing import billing_bp
    from routes.reports import reports_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(doctors_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(medical_records_bp)
    app.register_blueprint(prescriptions_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(api_bp)

    # Landing Homepage
    @app.route('/')
    def index():
        doctors = Doctor.query.filter_by(is_active=True).limit(6).all()
        total_patients = Patient.query.count()
        total_doctors = Doctor.query.filter_by(is_active=True).count()
        return render_template('index.html', doctors=doctors, total_patients=total_patients, total_doctors=total_doctors)

    # Error Handlers
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    # Utility template context processors
    @app.context_processor
    def inject_utilities():
        return {
            'hospital_name': 'HealthPulse Medical Center',
            'hospital_phone': '+1 (800) 555-0199',
            'hospital_email': 'contact@healthpulse-hospital.com',
            'hospital_address': '100 Medical Center Way, Suite 400, Healthcare City'
        }

    return app


app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
