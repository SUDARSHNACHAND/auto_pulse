from functools import wraps
from flask import Blueprint, request, jsonify, session, redirect, url_for, render_template, flash
from app.models import db, User, ActivityLog

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized', 'message': 'Authentication required'}), 401
            return redirect(url_for('auth.login_view', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized', 'message': 'Authentication required'}), 401
            return redirect(url_for('auth.login_view', next=request.url))
        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Forbidden', 'message': 'Administrator privileges required'}), 403
            flash('Access restricted to administrators.', 'danger')
            return redirect(url_for('views.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def log_activity(action, target=None, details=None):
    try:
        user_id = session.get('user_id')
        ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        log = ActivityLog(
            user_id=user_id,
            action=action,
            target_resource=target,
            ip_address=ip,
            details=details
        )
        db.session.add(log)
        db.session.commit()
    except Exception:
        pass

@auth_bp.route('/login', methods=['GET', 'POST'])
def login_view():
    if request.method == 'POST':
        # Handles both JSON and Form submission
        data = request.get_json(silent=True) or request.form
        username_or_email = data.get('username') or data.get('email')
        password = data.get('password')

        if not username_or_email or not password:
            if request.is_json:
                return jsonify({'error': 'Missing credentials'}), 400
            flash('Username/Email and Password are required.', 'warning')
            return render_template('auth/login.html')

        user = User.query.filter(
            (User.username == username_or_email) | (User.email == username_or_email)
        ).first()

        if user and user.check_password(password):
            if not user.is_active:
                if request.is_json:
                    return jsonify({'error': 'Account deactivated. Contact system administrator.'}), 403
                flash('Account is deactivated. Contact system administrator.', 'danger')
                return render_template('auth/login.html')

            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            log_activity('User Login', target='Auth', details=f"User {user.username} logged in.")

            if request.is_json:
                return jsonify({
                    'message': 'Login successful',
                    'user': user.to_dict()
                }), 200

            next_page = request.args.get('next') or url_for('views.dashboard')
            return redirect(next_page)

        if request.is_json:
            return jsonify({'error': 'Invalid credentials'}), 401
        flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register_view():
    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        username = (data.get('username') or '').strip()
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        role = data.get('role', 'driver')

        if not username or not email or not password:
            if request.is_json:
                return jsonify({'error': 'All fields are required'}), 400
            flash('All fields are required.', 'warning')
            return render_template('auth/register.html')

        if len(password) < 6:
            if request.is_json:
                return jsonify({'error': 'Password must be at least 6 characters'}), 400
            flash('Password must be at least 6 characters.', 'warning')
            return render_template('auth/register.html')

        if User.query.filter_by(username=username).first():
            if request.is_json:
                return jsonify({'error': 'Username already taken'}), 409
            flash('Username already registered.', 'warning')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            if request.is_json:
                return jsonify({'error': 'Email already registered'}), 409
            flash('Email already registered.', 'warning')
            return render_template('auth/register.html')

        user = User(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        log_activity('User Registration', target='Auth', details=f"New user registered: {username}")

        # Automatically log in
        session['user_id'] = user.id
        session['username'] = user.username
        session['role'] = user.role

        if request.is_json:
            return jsonify({
                'message': 'Registration successful',
                'user': user.to_dict()
            }), 201

        flash('Registration successful! Welcome to AutoPulse.', 'success')
        return redirect(url_for('views.dashboard'))

    return render_template('auth/register.html')

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout_view():
    log_activity('User Logout', target='Auth', details=f"User {session.get('username')} logged out.")
    session.clear()
    if request.is_json or request.path.startswith('/api/'):
        return jsonify({'message': 'Logged out successfully'}), 200
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login_view'))

# REST API aliases
@auth_bp.route('/api/auth/register', methods=['POST'])
def api_register():
    return register_view()

@auth_bp.route('/api/auth/login', methods=['POST'])
def api_login():
    return login_view()

@auth_bp.route('/api/auth/logout', methods=['POST'])
def api_logout():
    return logout_view()
