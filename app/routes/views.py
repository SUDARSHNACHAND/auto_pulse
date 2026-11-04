from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from app.models import db, Vehicle, User, VehicleTelemetry, DiagnosticRecord, MaintenanceRecord, AlertRecord, ActivityLog
from app.services.vehicle_service import VehicleService
from app.routes.auth import login_required, admin_required

views_bp = Blueprint('views', __name__)

def get_current_context():
    """Provides common context across all views, handling vehicle selection cleanly."""
    vehicles = Vehicle.query.all()
    selected_vehicle_id = request.args.get('vehicle_id', type=int) or session.get('selected_vehicle_id')

    selected_vehicle = None
    if selected_vehicle_id:
        selected_vehicle = Vehicle.query.get(selected_vehicle_id)

    if not selected_vehicle and vehicles:
        selected_vehicle = vehicles[0]
        session['selected_vehicle_id'] = selected_vehicle.id

    if selected_vehicle:
        session['selected_vehicle_id'] = selected_vehicle.id

    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])

    unread_alerts = AlertRecord.query.filter_by(status='active').count()
    kpis = VehicleService.get_garage_kpis()

    return {
        'vehicles': vehicles,
        'selected_vehicle': selected_vehicle,
        'unread_alerts': unread_alerts,
        'kpis': kpis,
        'user': user
    }

# 3. Main Dashboard
@views_bp.route('/')
@views_bp.route('/dashboard')
def dashboard():
    ctx = get_current_context()
    recent_activity = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(8).all()
    recent_alerts = AlertRecord.query.order_by(AlertRecord.triggered_at.desc()).limit(5).all()
    latest_telemetry = None
    if ctx.get('selected_vehicle'):
        latest_telemetry = VehicleTelemetry.query.filter_by(
            vehicle_id=ctx['selected_vehicle'].id
        ).order_by(VehicleTelemetry.timestamp.desc()).first()
    return render_template(
        'dashboard.html',
        **ctx,
        recent_activity=recent_activity,
        recent_alerts=recent_alerts,
        latest_telemetry=latest_telemetry
    )

# 4. My Garage
@views_bp.route('/garage')
def garage():
    ctx = get_current_context()
    return render_template('garage.html', **ctx)

# 5. Vehicle Details
@views_bp.route('/vehicles/<int:vehicle_id>')
def vehicle_details(vehicle_id):
    ctx = get_current_context()
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    session['selected_vehicle_id'] = vehicle.id
    ctx['selected_vehicle'] = vehicle
    return render_template('vehicle_detail.html', **ctx, target_vehicle=vehicle)

# 6. Vehicle Diagnostics
@views_bp.route('/diagnostics')
def diagnostics():
    ctx = get_current_context()
    v = ctx['selected_vehicle']
    dtcs = DiagnosticRecord.query.filter_by(vehicle_id=v.id).order_by(DiagnosticRecord.detected_at.desc()).all() if v else []
    return render_template('diagnostics.html', **ctx, dtcs=dtcs)

# 7. Live Monitoring
@views_bp.route('/live-telemetry')
def live_monitoring():
    ctx = get_current_context()
    return render_template('live_monitoring.html', **ctx)

# 8. Battery Health
@views_bp.route('/battery-health')
def battery_health():
    ctx = get_current_context()
    return render_template('battery_health.html', **ctx)

# 9. Fuel Analytics
@views_bp.route('/fuel-analytics')
def fuel_analytics():
    ctx = get_current_context()
    return render_template('fuel_analytics.html', **ctx)

# 10. Maintenance Management
@views_bp.route('/maintenance')
def maintenance():
    ctx = get_current_context()
    v = ctx['selected_vehicle']
    maint_records = MaintenanceRecord.query.filter_by(vehicle_id=v.id).order_by(MaintenanceRecord.due_date.asc().nullslast()).all() if v else []
    return render_template('maintenance.html', **ctx, maintenance_records=maint_records)

# 11. Alerts & Notifications
@views_bp.route('/alerts')
def alerts():
    ctx = get_current_context()
    all_alerts = AlertRecord.query.order_by(AlertRecord.triggered_at.desc()).all()
    return render_template('alerts.html', **ctx, alerts=all_alerts)

# 12. Analytics & Reports
@views_bp.route('/analytics')
def analytics():
    ctx = get_current_context()
    return render_template('analytics.html', **ctx)

# 13. User Profile
@views_bp.route('/profile')
@login_required
def profile():
    ctx = get_current_context()
    return render_template('profile.html', **ctx)

# 14. Admin Dashboard
@views_bp.route('/admin')
@admin_required
def admin_dashboard():
    ctx = get_current_context()
    return render_template('admin/dashboard.html', **ctx)

# 15. User Management
@views_bp.route('/admin/users')
@admin_required
def admin_users():
    ctx = get_current_context()
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', **ctx, all_users=all_users)

# 16. System Activity Logs
@views_bp.route('/admin/logs')
@admin_required
def admin_logs():
    ctx = get_current_context()
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(100).all()
    return render_template('admin/logs.html', **ctx, logs=logs)

# 17. Application Settings
@views_bp.route('/settings')
def settings():
    ctx = get_current_context()
    return render_template('settings.html', **ctx)

