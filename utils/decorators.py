from functools import wraps
from flask import flash, redirect, url_for, abort
from flask_login import current_user

def role_required(*allowed_roles):
    """
    Decorator to restrict route access based on user role(s).
    Supports `@role_required('admin')`, `@role_required('admin', 'doctor')`, or `@role_required(['admin', 'doctor'])`.
    Case-insensitive matching against current_user.role.
    """
    flat_roles = []
    for arg in allowed_roles:
        if isinstance(arg, (list, tuple, set)):
            flat_roles.extend([str(item).strip().lower() for item in arg])
        elif isinstance(arg, str):
            flat_roles.append(arg.strip().lower())

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            
            user_role = (getattr(current_user, 'role', '') or '').strip().lower()
            if user_role not in flat_roles:
                flash('Access Denied: You do not have permission to view this resource.', 'danger')
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    return role_required('admin')(f)

def doctor_required(f):
    return role_required('admin', 'doctor')(f)

def receptionist_required(f):
    return role_required('admin', 'receptionist')(f)

def patient_required(f):
    return role_required('patient')(f)

def staff_required(f):
    return role_required('admin', 'doctor', 'receptionist')(f)

