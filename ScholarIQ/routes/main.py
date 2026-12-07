from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'educator':
            return redirect(url_for('educator.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
            
    return render_template('landing/index.html')

@main_bp.route('/responsible-ai')
def responsible_ai():
    return render_template('responsible_ai.html')

@main_bp.route('/privacy')
def privacy():
    return render_template('privacy.html')
