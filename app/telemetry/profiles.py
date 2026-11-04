"""
Vehicle operating characteristics and physics simulation profiles for AutoPulse.
Provides realistic engine, thermal, electrical, and fuel parameters.
"""

VEHICLE_PROFILES = {
    'BMW M2': {
        'make': 'BMW',
        'model': 'M2',
        'year': 2024,
        'engine_type': '3.0L BMW M TwinPower Turbo Inline-6 (S58)',
        'displacement': 3.0,
        'powertrain_type': 'petrol',
        'transmission': '8-Speed M Steptronic',
        'idle_rpm': 750,
        'max_rpm': 7200,
        'redline_rpm': 6800,
        'nominal_temp': 94.0,
        'max_safe_temp': 112.0,
        'nominal_coolant': 90.0,
        'nominal_battery_12v': 12.6,
        'charging_battery_12v': 14.4,
        'base_consumption': 10.2,
        'fuel_tank_capacity': 52.0,
        'has_hv_battery': False,
        'typical_tire_psi': 32.0,
        'image_url': '/static/images/vehicles/bmw-m2.jpg'
    },
    'BMW M4': {
        'make': 'BMW',
        'model': 'M4 Competition',
        'year': 2024,
        'engine_type': '3.0L M TwinPower Turbo Inline-6 (S58 High-Output)',
        'displacement': 3.0,
        'powertrain_type': 'petrol',
        'transmission': '8-Speed M Steptronic with Drivelogic',
        'idle_rpm': 800,
        'max_rpm': 7200,
        'redline_rpm': 6900,
        'nominal_temp': 96.0,
        'max_safe_temp': 115.0,
        'nominal_coolant': 92.0,
        'nominal_battery_12v': 12.8,
        'charging_battery_12v': 14.6,
        'base_consumption': 10.8,
        'fuel_tank_capacity': 59.0,
        'has_hv_battery': False,
        'typical_tire_psi': 32.5,
        'image_url': '/static/images/vehicles/bmw-m4.jpg'
    },
    'MINI Cooper S': {
        'make': 'MINI',
        'model': 'Cooper S',
        'year': 2024,
        'engine_type': '2.0L TwinPower Turbo 4-Cylinder (B48)',
        'displacement': 2.0,
        'powertrain_type': 'petrol',
        'transmission': '7-Speed Steptronic Dual-Clutch',
        'idle_rpm': 700,
        'max_rpm': 6500,
        'redline_rpm': 6200,
        'nominal_temp': 88.0,
        'max_safe_temp': 105.0,
        'nominal_coolant': 86.0,
        'nominal_battery_12v': 12.5,
        'charging_battery_12v': 14.2,
        'base_consumption': 6.6,
        'fuel_tank_capacity': 44.0,
        'has_hv_battery': False,
        'typical_tire_psi': 33.0,
        'image_url': '/static/images/vehicles/mini-cooper-s.jpg'
    },
    'BMW M5': {
        'make': 'BMW',
        'model': 'M5',
        'year': 2025,
        'engine_type': '4.4L M TwinPower Turbo V8 + eDrive Electric Motor (S68 PHEV)',
        'displacement': 4.4,
        'powertrain_type': 'hybrid',
        'transmission': '8-Speed M Steptronic Hybrid',
        'idle_rpm': 650,
        'max_rpm': 7000,
        'redline_rpm': 6700,
        'nominal_temp': 92.0,
        'max_safe_temp': 110.0,
        'nominal_coolant': 89.0,
        'nominal_battery_12v': 12.7,
        'charging_battery_12v': 14.5,
        'base_consumption': 2.1,
        'fuel_tank_capacity': 60.0,
        'has_hv_battery': True,
        'hv_nominal_voltage': 350.0,
        'hv_battery_capacity_kwh': 18.6,
        'typical_tire_psi': 34.0,
        'image_url': '/static/images/vehicles/bmw-m5.jpg'
    }
}

def get_profile_for_vehicle(vehicle):
    """Matches a Vehicle model instance to its closest profile definition."""
    key = f"{vehicle.make} {vehicle.model}".strip()
    for profile_key, profile in VEHICLE_PROFILES.items():
        if profile['model'].lower() in vehicle.model.lower():
            return profile
    # Fallback default generic profile
    return {
        'make': vehicle.make or 'AutoPulse',
        'model': vehicle.model or 'Vehicle',
        'year': vehicle.year or 2024,
        'engine_type': vehicle.engine_type or '2.0L Turbo',
        'displacement': vehicle.engine_displacement or 2.0,
        'powertrain_type': vehicle.powertrain_type or 'petrol',
        'transmission': vehicle.transmission or 'Automatic',
        'idle_rpm': 750,
        'max_rpm': 6500,
        'redline_rpm': 6200,
        'nominal_temp': 90.0,
        'max_safe_temp': 110.0,
        'nominal_coolant': 88.0,
        'nominal_battery_12v': 12.6,
        'charging_battery_12v': 14.4,
        'base_consumption': 8.0,
        'fuel_tank_capacity': 55.0,
        'has_hv_battery': vehicle.powertrain_type == 'hybrid',
        'hv_nominal_voltage': 350.0 if vehicle.powertrain_type == 'hybrid' else None,
        'typical_tire_psi': 32.0,
        'image_url': vehicle.image_url or '/static/images/vehicles/generic.svg'
    }

