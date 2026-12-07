from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User
from models.student import Student
from utils.validation import validate_email, sanitize_string

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'educator':
            return redirect(url_for('educator.dashboard'))
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        email = sanitize_string(request.form.get('email'))
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        if not email or not password:
            flash('Please enter both email and password to proceed.', 'danger')
            return render_template('auth/login.html')

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Unable to sign in. Please check your credentials and try again.', 'danger')
            return render_template('auth/login.html')

        login_user(user, remember=remember)
        flash(f'Welcome back to ScholarIQ, {user.full_name}!', 'success')

        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
            
        if user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif user.role == 'educator':
            return redirect(url_for('educator.dashboard'))
        else:
            return redirect(url_for('admin.dashboard'))

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        full_name = sanitize_string(request.form.get('full_name'))
        email = sanitize_string(request.form.get('email'))
        password = request.form.get('password')
        role = request.form.get('role', 'student')
        
        if not full_name or not email or not password:
            flash('All required fields must be completed.', 'danger')
            return render_template('auth/register.html')

        if not validate_email(email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('auth/register.html')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email address already exists. Please sign in.', 'warning')
            return render_template('auth/register.html')

        user = User(
            full_name=full_name,
            email=email,
            role=role if role in ['student', 'educator', 'admin'] else 'student'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('ScholarIQ account created successfully! Please sign in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = sanitize_string(request.form.get('email'))
        if email and validate_email(email):
            flash(f'If an account associated with {email} exists, password reset instructions have been sent.', 'info')
        else:
            flash('Please enter a valid email address.', 'danger')
            return render_template('auth/forgot_password.html')
        return redirect(url_for('auth.login'))
    return render_template('auth/forgot_password.html')

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if request.method == 'POST':
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        if not password or password != confirm_password:
            flash('Passwords do not match or are invalid. Please try again.', 'danger')
            return render_template('auth/reset_password.html')
        flash('Password updated successfully! Please sign in with your new password.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/reset_password.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out safely.', 'info')
    return redirect(url_for('auth.login'))

