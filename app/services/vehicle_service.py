from datetime import datetime, timezone, timedelta, date
from app.models import (
    db, Vehicle, User, DiagnosticRecord,
    BatteryHealth, FuelRecord, MaintenanceRecord, AlertRecord
)

class VehicleService:
    """
    Manages vehicle garage operations, seeding predefined profiles,
    and calculating individual and overall health metrics.
    """

    @classmethod
    def seed_default_garage(cls, default_user_id: int = 1):
        """Seeds the 4 required vehicles if the database is empty."""
        if Vehicle.query.first():
            return

        vehicles_data = [
            {
                'make': 'BMW',
                'model': 'M2 Coupe',
                'year': 2024,
                'vin': 'WBS13DM08R8B10201',
                'license_plate': 'M-BW 2024',
                'engine_type': '3.0L TwinPower Turbo Inline-6 (S58)',
                'engine_displacement': 3.0,
                'transmission': '8-Speed M Steptronic',
                'powertrain_type': 'petrol',
                'image_url': '/static/images/vehicles/bmw-m2.jpg',
                'mileage': 8420.0,
                'health_percentage': 96,
                'connection_status': 'connected',
                'initial_battery_voltage': 12.6,
                'battery_soh': 97.0,
                'dtcs': [
                    {'code': 'P0128', 'system': 'Powertrain', 'severity': 'informational', 'desc': 'Coolant Thermostat Regulating Temperature Nominal'}
                ],
                'maintenance': [
                    {'type': 'oil', 'title': '10,000 km BMW Longlife-04 Oil Change', 'due_days': 25, 'mileage': 10000.0, 'status': 'scheduled', 'cost': 280.0},
                    {'type': 'inspection', 'title': 'BMW M-Condition Based Service (CBS)', 'due_days': -90, 'mileage': 5000.0, 'status': 'completed', 'cost': 150.0}
                ]
            },
            {
                'make': 'BMW',
                'model': 'M4 Competition xDrive',
                'year': 2024,
                'vin': 'WBS43AZ02RCF88320',
                'license_plate': 'M-PR 4040',
                'engine_type': '3.0L TwinPower Turbo Inline-6 (S58 High-Output)',
                'engine_displacement': 3.0,
                'transmission': '8-Speed M Steptronic with Drivelogic',
                'powertrain_type': 'petrol',
                'image_url': '/static/images/vehicles/bmw-m4.jpg',
                'mileage': 14850.0,
                'health_percentage': 92,
                'connection_status': 'connected',
                'initial_battery_voltage': 12.8,
                'battery_soh': 94.0,
                'dtcs': [
                    {'code': 'P0420', 'system': 'Exhaust', 'severity': 'warning', 'desc': 'Catalyst System Efficiency Bank 1 Below Threshold (Track Map Warning)'}
                ],
                'maintenance': [
                    {'type': 'brakes', 'title': 'M Carbon Ceramic Brake Pad Inspection', 'due_days': 15, 'mileage': 15000.0, 'status': 'scheduled', 'cost': 450.0},
                    {'type': 'oil', 'title': 'High-Performance Engine Oil Flush', 'due_days': -30, 'mileage': 12000.0, 'status': 'completed', 'cost': 320.0}
                ]
            },
            {
                'make': 'MINI',
                'model': 'Cooper S',
                'year': 2024,
                'vin': 'WMW31DH04R2E91024',
                'license_plate': 'OX-CS 2024',
                'engine_type': '2.0L TwinPower Turbo 4-Cylinder (B48)',
                'engine_displacement': 2.0,
                'transmission': '7-Speed Steptronic Dual-Clutch',
                'powertrain_type': 'petrol',
                'image_url': '/static/images/vehicles/mini-cooper-s.jpg',
                'mileage': 22300.0,
                'health_percentage': 88,
                'connection_status': 'connected',
                'initial_battery_voltage': 12.5,
                'battery_soh': 91.0,
                'dtcs': [
                    {'code': 'P0562', 'system': 'Electrical', 'severity': 'warning', 'desc': 'System Voltage Transient Low - Stop/Start Auxiliary Check'}
                ],
                'maintenance': [
                    {'type': 'tires', 'title': 'Tire Rotation and Balance', 'due_days': 10, 'mileage': 23000.0, 'status': 'scheduled', 'cost': 95.0},
                    {'type': 'coolant', 'title': 'Coolant Flush & Pressure Test', 'due_days': -120, 'mileage': 18000.0, 'status': 'completed', 'cost': 180.0}
                ]
            },
            {
                'make': 'BMW',
                'model': 'M5 Sedan (PHEV)',
                'year': 2025,
                'vin': 'WBS83EJ09SCB99142',
                'license_plate': 'M-HY 5050',
                'engine_type': '4.4L M TwinTurbo V8 + eDrive Electric Motor (S68 PHEV)',
                'engine_displacement': 4.4,
                'transmission': '8-Speed M Steptronic Hybrid',
                'powertrain_type': 'hybrid',
                'image_url': '/static/images/vehicles/bmw-m5.jpg',
                'mileage': 4150.0,
                'health_percentage': 98,
                'connection_status': 'connected',
                'initial_battery_voltage': 12.7,
                'battery_soh': 99.0,
                'hv_soc_pct': 85.0,
                'hv_voltage': 365.0,
                'dtcs': [],
                'maintenance': [
                    {'type': 'battery', 'title': 'High-Voltage Traction Battery Cell Balancing Check', 'due_days': 45, 'mileage': 5000.0, 'status': 'scheduled', 'cost': 220.0},
                    {'type': 'inspection', 'title': 'Pre-Delivery High-Voltage Safety Inspection', 'due_days': -60, 'mileage': 500.0, 'status': 'completed', 'cost': 0.0}
                ]
            }
        ]

        now = datetime.now(timezone.utc)
        today = date.today()

        for data in vehicles_data:
            vehicle = Vehicle(
                user_id=default_user_id,
                make=data['make'],
                model=data['model'],
                year=data['year'],
                vin=data['vin'],
                license_plate=data['license_plate'],
                engine_type=data['engine_type'],
                engine_displacement=data['engine_displacement'],
                transmission=data['transmission'],
                powertrain_type=data['powertrain_type'],
                image_url=data['image_url'],
                mileage=data['mileage'],
                health_percentage=data['health_percentage'],
                connection_status=data['connection_status'],
                last_seen=now
            )
            db.session.add(vehicle)
            db.session.flush()  # assign vehicle.id

            # Initial Battery Health
            b_health = BatteryHealth(
                vehicle_id=vehicle.id,
                voltage_12v=data['initial_battery_voltage'],
                state_of_health_pct=data['battery_soh'],
                temperature_c=24.5,
                hv_soc_pct=data.get('hv_soc_pct'),
                hv_voltage=data.get('hv_voltage'),
                charging_status='standby',
                timestamp=now
            )
            db.session.add(b_health)

            # Initial Fuel Record
            fuel_rec = FuelRecord(
                vehicle_id=vehicle.id,
                fuel_level_pct=72.0,
                avg_consumption_l100km=9.8 if vehicle.powertrain_type == 'petrol' else 2.5,
                estimated_range_km=480.0,
                odometer_km=vehicle.mileage,
                recorded_at=now
            )
            db.session.add(fuel_rec)

            # Diagnostic Records
            for dtc in data['dtcs']:
                diag = DiagnosticRecord(
                    vehicle_id=vehicle.id,
                    dtc_code=dtc['code'],
                    system=dtc['system'],
                    severity=dtc['severity'],
                    description=dtc['desc'],
                    status='active',
                    detected_at=now - timedelta(days=2)
                )
                db.session.add(diag)

            # Maintenance Records
            for m in data['maintenance']:
                due_d = today + timedelta(days=m['due_days']) if m['status'] == 'scheduled' else None
                comp_d = today + timedelta(days=m['due_days']) if m['status'] == 'completed' else None
                maint = MaintenanceRecord(
                    vehicle_id=vehicle.id,
                    service_type=m['type'],
                    title=m['title'],
                    description=f"Standard procedure for {vehicle.model}.",
                    mileage_at_service=m['mileage'],
                    cost=m['cost'],
                    service_provider='BMW Authorized Service Partner',
                    status=m['status'],
                    due_date=due_d,
                    completed_date=comp_d
                )
                db.session.add(maint)

            # Seed an initial alert if DTC exists
            if data['dtcs']:
                alert = AlertRecord(
                    vehicle_id=vehicle.id,
                    category='dtc',
                    priority=data['dtcs'][0]['severity'],
                    title=f"DTC {data['dtcs'][0]['code']} Active",
                    message=data['dtcs'][0]['desc'],
                    status='active',
                    triggered_at=now - timedelta(hours=12)
                )
                db.session.add(alert)

        db.session.commit()

    @classmethod
    def get_garage_kpis(cls):
        """Returns garage-wide KPIs for the top-level dashboard."""
        vehicles = Vehicle.query.all()
        total_vehicles = len(vehicles)
        active_vehicles = sum(1 for v in vehicles if v.connection_status == 'connected')
        
        # Vehicles requiring maintenance (scheduled or overdue records)
        needing_maint = db.session.query(Vehicle.id).join(MaintenanceRecord).filter(
            MaintenanceRecord.status.in_(['scheduled', 'overdue'])
        ).distinct().count()

        # Critical alerts
        critical_alerts = AlertRecord.query.filter_by(priority='critical', status='active').count()

        # Overall average health
        avg_health = round(sum(v.health_percentage for v in vehicles) / total_vehicles) if total_vehicles > 0 else 100

        return {
            'total_vehicles': total_vehicles,
            'active_vehicles': active_vehicles,
            'vehicles_needing_maintenance': needing_maint,
            'critical_alerts': critical_alerts,
            'garage_health_percentage': avg_health
        }

