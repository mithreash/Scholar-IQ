from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def role_required(roles):
    """
    Decorator to restrict route access to specific user roles.
    roles can be a string ('admin') or list/tuple of strings (['educator', 'admin'])
    """
    if isinstance(roles, str):
        roles = [roles]
        
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
                
            if current_user.role not in roles:
                flash("Access denied. You do not have permission to view this resource.", "warning")
                # Redirect based on user's actual role
                if current_user.role == 'student':
                    return redirect(url_for('student.dashboard'))
                elif current_user.role == 'educator':
                    return redirect(url_for('educator.dashboard'))
                elif current_user.role == 'admin':
                    return redirect(url_for('admin.dashboard'))
                else:
                    return abort(403)
                    
            return f(*args, **kwargs)
        return decorated_function
    return decorator
