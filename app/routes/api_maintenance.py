from datetime import date
from flask import Blueprint, request, jsonify
from app.models import db, Vehicle, MaintenanceRecord
from app.services.maintenance_service import MaintenanceService
from app.routes.auth import login_required, log_activity

api_maintenance_bp = Blueprint('api_maintenance', __name__, url_prefix='/api')

@api_maintenance_bp.route('/vehicles/<int:vehicle_id>/maintenance', methods=['GET'])
def get_vehicle_maintenance(vehicle_id):
    Vehicle.query.get_or_404(vehicle_id)
    records = MaintenanceRecord.query.filter_by(vehicle_id=vehicle_id).order_by(
        MaintenanceRecord.due_date.asc().nullslast()
    ).all()
    return jsonify([r.to_dict() for r in records]), 200

@api_maintenance_bp.route('/vehicles/<int:vehicle_id>/maintenance', methods=['POST'])
@login_required
def add_maintenance_record(vehicle_id):
    Vehicle.query.get_or_404(vehicle_id)
    data = request.get_json() or {}

    title = data.get('title', '').strip()
    service_type = data.get('service_type', 'inspection').strip()
    if not title:
        return jsonify({'error': 'Service title is required'}), 400

    record = MaintenanceService.create_service(vehicle_id, data)
    log_activity('Maintenance Scheduled', target=f"Vehicle #{vehicle_id}", details=f"Scheduled {title} ({service_type})")

    return jsonify({
        'message': 'Maintenance item created',
        'maintenance': record.to_dict()
    }), 201

@api_maintenance_bp.route('/maintenance/<int:maintenance_id>', methods=['PUT'])
@login_required
def update_maintenance_record(maintenance_id):
    record = MaintenanceRecord.query.get_or_404(maintenance_id)
    data = request.get_json() or {}

    if 'title' in data: record.title = data['title'].strip()
    if 'service_type' in data: record.service_type = data['service_type'].strip()
    if 'description' in data: record.description = data['description']
    if 'mileage_at_service' in data: record.mileage_at_service = float(data['mileage_at_service'])
    if 'cost' in data: record.cost = float(data['cost'])
    if 'service_provider' in data: record.service_provider = data['service_provider'].strip()
    if 'status' in data: record.status = data['status']
    if 'due_date' in data and data['due_date']:
        record.due_date = date.fromisoformat(data['due_date'])
    if 'completed_date' in data and data['completed_date']:
        record.completed_date = date.fromisoformat(data['completed_date'])

    db.session.commit()
    log_activity('Maintenance Updated', target=f"Maintenance #{record.id}", details=f"Updated {record.title}")

    return jsonify({
        'message': 'Maintenance item updated',
        'maintenance': record.to_dict()
    }), 200

@api_maintenance_bp.route('/maintenance/<int:maintenance_id>', methods=['DELETE'])
@login_required
def delete_maintenance_record(maintenance_id):
    record = MaintenanceRecord.query.get_or_404(maintenance_id)
    title = record.title
    db.session.delete(record)
    db.session.commit()

    log_activity('Maintenance Deleted', target=f"Maintenance #{maintenance_id}", details=f"Deleted service {title}")
    return jsonify({'message': f'Maintenance record "{title}" deleted'}), 200

@api_maintenance_bp.route('/maintenance/<int:maintenance_id>/complete', methods=['POST'])
@login_required
def complete_maintenance(maintenance_id):
    data = request.get_json() or {}
    cost = data.get('cost')
    record = MaintenanceService.complete_service(maintenance_id, cost=cost)

    log_activity('Maintenance Completed', target=f"Maintenance #{maintenance_id}", details=f"Marked {record.title} as completed")
    return jsonify({
        'message': f'Service "{record.title}" marked as completed',
        'maintenance': record.to_dict()
    }), 200
