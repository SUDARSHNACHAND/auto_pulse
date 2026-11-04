from flask import Blueprint, request, jsonify
from app.models import db, AlertRecord, Vehicle
from app.routes.auth import login_required, log_activity

api_alerts_bp = Blueprint('api_alerts', __name__, url_prefix='/api')

@api_alerts_bp.route('/alerts', methods=['GET'])
def get_alerts():
    vehicle_id = request.args.get('vehicle_id')
    status = request.args.get('status')
    priority = request.args.get('priority')
    category = request.args.get('category')

    query = AlertRecord.query
    if vehicle_id:
        query = query.filter_by(vehicle_id=int(vehicle_id))
    if status:
        query = query.filter_by(status=status)
    if priority:
        query = query.filter_by(priority=priority)
    if category:
        query = query.filter_by(category=category)

    alerts = query.order_by(AlertRecord.triggered_at.desc()).limit(100).all()

    # Calculate unread/active count
    active_count = AlertRecord.query.filter_by(status='active').count()

    return jsonify({
        'active_count': active_count,
        'count': len(alerts),
        'alerts': [a.to_dict() for a in alerts]
    }), 200

@api_alerts_bp.route('/alerts/<int:alert_id>/acknowledge', methods=['PATCH', 'POST'])
@login_required
def acknowledge_alert(alert_id):
    alert = AlertRecord.query.get_or_404(alert_id)
    alert.acknowledge()
    db.session.commit()

    log_activity('Alert Acknowledged', target=f"Alert #{alert.id}", details=f"Acknowledged {alert.title}")
    return jsonify({
        'message': f'Alert #{alert_id} acknowledged',
        'alert': alert.to_dict()
    }), 200

@api_alerts_bp.route('/alerts/<int:alert_id>/resolve', methods=['PATCH', 'POST'])
@login_required
def resolve_alert(alert_id):
    alert = AlertRecord.query.get_or_404(alert_id)
    alert.resolve()
    db.session.commit()

    log_activity('Alert Resolved', target=f"Alert #{alert.id}", details=f"Resolved {alert.title}")
    return jsonify({
        'message': f'Alert #{alert_id} marked as resolved',
        'alert': alert.to_dict()
    }), 200

@api_alerts_bp.route('/alerts/clear-resolved', methods=['POST'])
@login_required
def clear_resolved_alerts():
    deleted = AlertRecord.query.filter_by(status='resolved').delete()
    db.session.commit()
    log_activity('Alerts Cleared', target="Alerts", details=f"Cleared {deleted} resolved alerts")
    return jsonify({'message': f'Cleared {deleted} resolved alerts'}), 200
