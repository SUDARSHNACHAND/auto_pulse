from flask import Blueprint, request, jsonify, session
from app.models import db, Vehicle, ActivityLog
from app.routes.auth import login_required, log_activity

api_vehicles_bp = Blueprint('api_vehicles', __name__, url_prefix='/api/vehicles')

@api_vehicles_bp.route('', methods=['GET'])
def get_vehicles():
    search = request.args.get('search', '').strip()
    powertrain = request.args.get('powertrain', '').strip()
    status = request.args.get('status', '').strip()

    query = Vehicle.query
    if search:
        query = query.filter(
            (Vehicle.make.ilike(f'%{search}%')) |
            (Vehicle.model.ilike(f'%{search}%')) |
            (Vehicle.license_plate.ilike(f'%{search}%')) |
            (Vehicle.vin.ilike(f'%{search}%'))
        )
    if powertrain:
        query = query.filter_by(powertrain_type=powertrain)
    if status:
        query = query.filter_by(connection_status=status)

    vehicles = query.all()
    return jsonify([v.to_dict() for v in vehicles]), 200

@api_vehicles_bp.route('/<int:vehicle_id>', methods=['GET'])
def get_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    return jsonify(vehicle.to_dict()), 200

@api_vehicles_bp.route('', methods=['POST'])
@login_required
def create_vehicle():
    data = request.get_json() or {}
    make = data.get('make', 'BMW').strip()
    model = data.get('model', '').strip()
    year = int(data.get('year', 2024))
    vin = data.get('vin', '').strip().upper()
    license_plate = data.get('license_plate', '').strip().upper()
    engine_type = data.get('engine_type', '3.0L Turbo').strip()
    displacement = float(data.get('engine_displacement', 3.0))
    transmission = data.get('transmission', 'Automatic').strip()
    powertrain = data.get('powertrain_type', 'petrol').strip()
    image_url = data.get('image_url') or '/static/images/vehicles/bmw-m2.svg'
    mileage = float(data.get('mileage', 0.0))

    if not model or not vin or not license_plate:
        return jsonify({'error': 'Model, VIN, and License Plate are required'}), 400

    if Vehicle.query.filter_by(vin=vin).first():
        return jsonify({'error': f'A vehicle with VIN {vin} is already registered'}), 409

    vehicle = Vehicle(
        user_id=session.get('user_id'),
        make=make,
        model=model,
        year=year,
        vin=vin,
        license_plate=license_plate,
        engine_type=engine_type,
        engine_displacement=displacement,
        transmission=transmission,
        powertrain_type=powertrain,
        image_url=image_url,
        mileage=mileage,
        health_percentage=98,
        connection_status='connected'
    )
    db.session.add(vehicle)
    db.session.commit()

    log_activity('Vehicle Registration', target=f"Vehicle #{vehicle.id}", details=f"Registered {make} {model} ({license_plate})")

    return jsonify({
        'message': 'Vehicle successfully registered in garage',
        'vehicle': vehicle.to_dict()
    }), 201

@api_vehicles_bp.route('/<int:vehicle_id>', methods=['PUT'])
@login_required
def update_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    data = request.get_json() or {}

    if 'make' in data: vehicle.make = data['make'].strip()
    if 'model' in data: vehicle.model = data['model'].strip()
    if 'year' in data: vehicle.year = int(data['year'])
    if 'license_plate' in data: vehicle.license_plate = data['license_plate'].strip()
    if 'engine_type' in data: vehicle.engine_type = data['engine_type'].strip()
    if 'engine_displacement' in data: vehicle.engine_displacement = float(data['engine_displacement'])
    if 'transmission' in data: vehicle.transmission = data['transmission'].strip()
    if 'powertrain_type' in data: vehicle.powertrain_type = data['powertrain_type'].strip()
    if 'mileage' in data: vehicle.mileage = float(data['mileage'])
    if 'image_url' in data: vehicle.image_url = data['image_url']
    if 'connection_status' in data: vehicle.connection_status = data['connection_status']
    if 'health_percentage' in data: vehicle.health_percentage = int(data['health_percentage'])

    db.session.commit()
    log_activity('Vehicle Update', target=f"Vehicle #{vehicle.id}", details=f"Updated details for {vehicle.model}")

    return jsonify({
        'message': 'Vehicle successfully updated',
        'vehicle': vehicle.to_dict()
    }), 200

@api_vehicles_bp.route('/<int:vehicle_id>', methods=['DELETE'])
@login_required
def delete_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    v_name = f"{vehicle.make} {vehicle.model}"

    from app.telemetry.simulator import telemetry_manager
    telemetry_manager.remove_vehicle(vehicle_id)

    db.session.delete(vehicle)
    db.session.commit()

    # Clear active vehicle from session if it was selected
    if session.get('selected_vehicle_id') == vehicle_id:
        session.pop('selected_vehicle_id', None)

    log_activity('Vehicle Removal', target=f"Vehicle #{vehicle_id}", details=f"Deleted vehicle {v_name}")

    return jsonify({'message': f'Vehicle {v_name} deleted successfully'}), 200

@api_vehicles_bp.route('/select/<int:vehicle_id>', methods=['POST', 'GET'])
def select_vehicle(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    session['selected_vehicle_id'] = vehicle.id
    return jsonify({
        'message': f'Vehicle {vehicle.make} {vehicle.model} selected',
        'selected_vehicle': vehicle.to_dict()
    }), 200
