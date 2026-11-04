from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from app.models import db, Vehicle, DiagnosticRecord, BatteryHealth, FuelRecord
from app.telemetry.simulator import telemetry_manager

api_diagnostics_bp = Blueprint('api_diagnostics', __name__, url_prefix='/api')

@api_diagnostics_bp.route('/vehicles/<int:vehicle_id>/diagnostics', methods=['GET'])
def get_diagnostics(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)

    # Active and past DTCs
    dtcs = DiagnosticRecord.query.filter_by(vehicle_id=vehicle_id).order_by(
        DiagnosticRecord.detected_at.desc()
    ).all()

    # Latest Battery snapshot
    battery = BatteryHealth.query.filter_by(vehicle_id=vehicle_id).order_by(
        BatteryHealth.timestamp.desc()
    ).first()

    # Latest Fuel snapshot
    fuel = FuelRecord.query.filter_by(vehicle_id=vehicle_id).order_by(
        FuelRecord.recorded_at.desc()
    ).first()

    # Live telemetry point
    live_point = telemetry_manager.get_latest(vehicle_id) or {}

    return jsonify({
        'vehicle': vehicle.to_dict(),
        'dtcs': [d.to_dict() for d in dtcs],
        'dtc_count': len([d for d in dtcs if d.status == 'active']),
        'battery': battery.to_dict() if battery else None,
        'fuel': fuel.to_dict() if fuel else None,
        'live_readings': live_point
    }), 200

@api_diagnostics_bp.route('/vehicles/<int:vehicle_id>/diagnostics/clear', methods=['POST'])
def clear_dtcs(vehicle_id):
    Vehicle.query.get_or_404(vehicle_id)

    # Clear active DTCs in DB
    dtcs = DiagnosticRecord.query.filter_by(vehicle_id=vehicle_id, status='active').all()
    now = datetime.now(timezone.utc)
    for d in dtcs:
        d.status = 'cleared'
        d.cleared_at = now

    # Also clear in simulation adapter
    adapter = telemetry_manager.adapters.get(vehicle_id)
    if adapter and hasattr(adapter, 'clear_dtc'):
        adapter.clear_dtc()

    db.session.commit()
    return jsonify({
        'message': f'Diagnostic Trouble Codes cleared for vehicle #{vehicle_id}',
        'cleared_count': len(dtcs)
    }), 200

@api_diagnostics_bp.route('/vehicles/<int:vehicle_id>/diagnostics/scan', methods=['POST'])
def run_diagnostic_scan(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    adapter = telemetry_manager.get_or_create_adapter(vehicle)
    active_codes = adapter.scan_dtc()

    # Sync with DB
    for code in active_codes:
        exists = DiagnosticRecord.query.filter_by(
            vehicle_id=vehicle_id, dtc_code=code['dtc_code'], status='active'
        ).first()
        if not exists:
            rec = DiagnosticRecord(
                vehicle_id=vehicle_id,
                dtc_code=code['dtc_code'],
                system=code.get('system', 'Powertrain'),
                severity=code.get('severity', 'warning'),
                description=code.get('description', 'Unspecified fault'),
                status='active'
            )
            db.session.add(rec)
    db.session.commit()

    return jsonify({
        'message': 'Diagnostic scan completed',
        'found_codes': len(active_codes),
        'codes': active_codes
    }), 200
