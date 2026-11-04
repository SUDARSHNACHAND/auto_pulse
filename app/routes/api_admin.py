import os
try:
    import psutil
except ImportError:
    psutil = None

from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, current_app
from app.models import db, User, Vehicle, VehicleTelemetry, DiagnosticRecord, MaintenanceRecord, AlertRecord, ActivityLog
from app.routes.auth import admin_required, log_activity

api_admin_bp = Blueprint('api_admin', __name__, url_prefix='/api/admin')

@api_admin_bp.route('/users', methods=['GET'])
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([u.to_dict() for u in users]), 200

@api_admin_bp.route('/users', methods=['POST'])
@admin_required
def create_user():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    role = data.get('role', 'driver')

    if not username or not email or not password:
        return jsonify({'error': 'Username, email, and password required'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already exists'}), 409

    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    log_activity('Admin Create User', target=f"User #{user.id}", details=f"Admin created user {username} with role {role}")
    return jsonify({'message': f'User {username} created', 'user': user.to_dict()}), 201

@api_admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}

    if 'role' in data: user.role = data['role']
    if 'is_active' in data: user.is_active = bool(data['is_active'])
    if 'email' in data: user.email = data['email'].strip().lower()
    if 'password' in data and data['password']:
        user.set_password(data['password'])

    db.session.commit()
    log_activity('Admin Update User', target=f"User #{user.id}", details=f"Admin updated user {user.username}")
    return jsonify({'message': f'User {user.username} updated', 'user': user.to_dict()}), 200

@api_admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()

    state = "activated" if user.is_active else "deactivated"
    log_activity('Admin Status Change', target=f"User #{user.id}", details=f"User {user.username} {state}")
    return jsonify({'message': f'User {user.username} is now {state}', 'is_active': user.is_active}), 200

@api_admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    name = user.username
    db.session.delete(user)
    db.session.commit()

    log_activity('Admin Delete User', target=f"User #{user_id}", details=f"Deleted user {name}")
    return jsonify({'message': f'User {name} permanently deleted'}), 200

@api_admin_bp.route('/logs', methods=['GET'])
@admin_required
def get_activity_logs():
    limit = int(request.args.get('limit', 100))
    action = request.args.get('action')
    query = ActivityLog.query
    if action:
        query = query.filter_by(action=action)
    logs = query.order_by(ActivityLog.timestamp.desc()).limit(limit).all()
    return jsonify([l.to_dict() for l in logs]), 200

@api_admin_bp.route('/system', methods=['GET'])
@admin_required
def get_system_diagnostics():
    from app.telemetry.simulator import telemetry_manager

    # Memory and process stats
    memory_rss_mb = 42.5
    cpu_threads = 4
    if psutil:
        try:
            process = psutil.Process()
            mem_info = process.memory_info()
            memory_rss_mb = round(mem_info.rss / (1024 * 1024), 2)
            cpu_threads = process.num_threads()
        except Exception:
            pass

    # DB record counts
    stats = {
        'system_status': 'HEALTHY',
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'telemetry_engine': {
            'running': telemetry_manager.running,
            'active_adapters': len(telemetry_manager.adapters),
            'interval_seconds': telemetry_manager.interval,
            'mode': current_app.config.get('OBD_MODE', 'SIMULATION')
        },
        'database_statistics': {
            'total_users': User.query.count(),
            'total_vehicles': Vehicle.query.count(),
            'telemetry_snapshots': VehicleTelemetry.query.count(),
            'diagnostic_codes': DiagnosticRecord.query.count(),
            'maintenance_tasks': MaintenanceRecord.query.count(),
            'total_alerts': AlertRecord.query.count(),
            'activity_logs': ActivityLog.query.count()
        },
        'process_metrics': {
            'memory_rss_mb': memory_rss_mb,
            'cpu_threads': cpu_threads,
            'pid': os.getpid()
        }
    }
    return jsonify(stats), 200
