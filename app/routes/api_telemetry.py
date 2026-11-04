from flask import Blueprint, request, jsonify
from app.models import Vehicle, VehicleTelemetry
from app.telemetry.simulator import telemetry_manager

api_telemetry_bp = Blueprint('api_telemetry', __name__, url_prefix='/api')

@api_telemetry_bp.route('/vehicles/<int:vehicle_id>/telemetry', methods=['GET'])
def get_vehicle_telemetry(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    latest = telemetry_manager.get_latest(vehicle_id)

    if not latest:
        # Fallback to database record if available
        rec = VehicleTelemetry.query.filter_by(vehicle_id=vehicle_id).order_by(
            VehicleTelemetry.timestamp.desc()
        ).first()
        if rec:
            latest = rec.to_dict()
        else:
            # Generate initial tick
            adapter = telemetry_manager.get_or_create_adapter(vehicle)
            latest = adapter.read_telemetry()
            latest['vehicle_id'] = vehicle.id

    return jsonify({
        'vehicle_id': vehicle_id,
        'connection_status': vehicle.connection_status,
        'telemetry': latest
    }), 200

@api_telemetry_bp.route('/vehicles/<int:vehicle_id>/telemetry/history', methods=['GET'])
def get_telemetry_history(vehicle_id):
    Vehicle.query.get_or_404(vehicle_id)
    limit = int(request.args.get('limit', 50))

    history = telemetry_manager.get_history(vehicle_id, limit=limit)
    if not history:
        # Fetch from database
        records = VehicleTelemetry.query.filter_by(vehicle_id=vehicle_id).order_by(
            VehicleTelemetry.timestamp.desc()
        ).limit(limit).all()
        records.reverse()
        history = [r.to_dict() for r in records]

    return jsonify({
        'vehicle_id': vehicle_id,
        'count': len(history),
        'history': history
    }), 200

@api_telemetry_bp.route('/vehicles/<int:vehicle_id>/telemetry/inject', methods=['POST'])
def inject_telemetry_event(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    data = request.get_json() or {}
    event_type = data.get('event_type')

    adapter = telemetry_manager.adapters.get(vehicle_id)
    if not adapter:
        adapter = telemetry_manager.get_or_create_adapter(vehicle)

    if hasattr(adapter, 'inject_fault'):
        if event_type == 'overheat':
            adapter.current_temp = 118.0
            adapter.inject_fault('P0217', 'Engine Coolant Over-Temperature Condition', 'Powertrain', 'critical')
        elif event_type == 'low_battery':
            adapter.current_battery = 11.2
            adapter.inject_fault('P0562', 'System Voltage Low', 'Electrical', 'warning')
        elif event_type == 'misfire':
            adapter.inject_fault('P0300', 'Random/Multiple Cylinder Misfire Detected', 'Powertrain', 'critical')
        elif event_type == 'low_tire':
            adapter.low_tire_rr = True
            adapter.inject_fault('C0077', 'Low Tire Pressure Detected - Right Rear (22 PSI)', 'Chassis', 'warning')
        elif event_type == 'clear':
            adapter.clear_dtc()
            adapter.low_tire_rr = False
            adapter.current_temp = adapter.profile.get('nominal_temp', 90.0)

    return jsonify({'message': f'Simulation event {event_type} applied to vehicle {vehicle_id}'}), 200

