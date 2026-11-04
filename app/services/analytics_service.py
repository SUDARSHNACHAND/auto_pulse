import io
import csv
from datetime import datetime, timezone, timedelta
from app.models import (
    db, Vehicle, VehicleTelemetry,
    BatteryHealth, FuelRecord, MaintenanceRecord
)

class AnalyticsService:

    @classmethod
    def get_vehicle_analytics(cls, vehicle_id: int, timeframe: str = 'weekly'):
        """Computes time-series and aggregated metrics for a single vehicle."""
        vehicle = Vehicle.query.get_or_404(vehicle_id)

        # Telemetry history points
        telemetry = VehicleTelemetry.query.filter_by(vehicle_id=vehicle_id).order_by(
            VehicleTelemetry.timestamp.desc()
        ).limit(30).all()
        telemetry.reverse()

        labels = [t.timestamp.strftime('%H:%M:%S') for t in telemetry] if telemetry else ['00:00', '00:05', '00:10', '00:15', '00:20']
        temps = [t.engine_temp for t in telemetry] if telemetry else [90, 92, 94, 91, 93]
        rpms = [t.rpm for t in telemetry] if telemetry else [800, 1500, 2200, 2800, 1900]
        speeds = [t.speed for t in telemetry] if telemetry else [0, 35, 65, 80, 50]
        voltages = [t.battery_voltage for t in telemetry] if telemetry else [12.6, 14.4, 14.4, 14.3, 14.4]

        # Fuel consumption trend
        fuel_records = FuelRecord.query.filter_by(vehicle_id=vehicle_id).order_by(
            FuelRecord.recorded_at.desc()
        ).limit(10).all()
        fuel_records.reverse()

        fuel_labels = [f.recorded_at.strftime('%d %b') for f in fuel_records] or ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
        fuel_cons = [f.avg_consumption_l100km for f in fuel_records] or [9.8, 10.2, 9.5, 9.9, 10.1]

        # Maintenance costs
        maint_records = MaintenanceRecord.query.filter_by(vehicle_id=vehicle_id, status='completed').all()
        total_maint_cost = sum(m.cost for m in maint_records)

        return {
            'vehicle': vehicle.to_dict(),
            'is_simulated_data': True,
            'data_label': 'SIMULATED DATA (Physics Model)',
            'timeframe': timeframe,
            'summary': {
                'avg_temp': round(sum(temps) / len(temps), 1) if temps else 90.0,
                'avg_consumption': round(sum(fuel_cons) / len(fuel_cons), 1) if fuel_cons else 9.5,
                'total_maintenance_cost': round(total_maint_cost, 2),
                'health_percentage': vehicle.health_percentage
            },
            'charts': {
                'telemetry_labels': labels,
                'engine_temps': temps,
                'rpms': rpms,
                'speeds': speeds,
                'voltages': voltages,
                'fuel_labels': fuel_labels,
                'fuel_consumption': fuel_cons
            }
        }

    @classmethod
    def get_garage_analytics(cls):
        """Computes garage-wide comparative metrics across all registered vehicles."""
        vehicles = Vehicle.query.all()
        labels = [f"{v.make} {v.model}" for v in vehicles]
        health_scores = [v.health_percentage for v in vehicles]
        mileages = [v.mileage for v in vehicles]

        # Cost per vehicle
        costs = []
        for v in vehicles:
            c = db.session.query(db.func.sum(MaintenanceRecord.cost)).filter_by(
                vehicle_id=v.id, status='completed'
            ).scalar() or 0.0
            costs.append(round(c, 2))

        return {
            'is_simulated_data': True,
            'vehicles_count': len(vehicles),
            'labels': labels,
            'health_scores': health_scores,
            'mileages': mileages,
            'maintenance_costs': costs
        }

    @classmethod
    def export_csv_report(cls, vehicle_id=None) -> str:
        """Generates a downloadable CSV audit report."""
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            'AutoPulse Vehicle Health Monitoring Report',
            f'Generated: {datetime.now(timezone.utc).isoformat()}',
            'DATA SOURCE: Real & High-Fidelity Simulation Telemetry'
        ])
        writer.writerow([])

        if vehicle_id:
            vehicles = [Vehicle.query.get_or_404(vehicle_id)]
        else:
            vehicles = Vehicle.query.all()

        for v in vehicles:
            writer.writerow(['VEHICLE SPECIFICATION'])
            writer.writerow(['Make', 'Model', 'Year', 'VIN', 'Plate', 'Powertrain', 'Health %', 'Mileage (km)'])
            writer.writerow([
                v.make, v.model, v.year, v.vin, v.license_plate,
                v.powertrain_type, v.health_percentage, v.mileage
            ])
            writer.writerow([])

            # Maintenance
            writer.writerow(['SERVICE & MAINTENANCE HISTORY'])
            writer.writerow(['Service Type', 'Title', 'Mileage', 'Cost ($)', 'Provider', 'Status', 'Due Date', 'Completed Date'])
            for m in v.maintenance_records:
                writer.writerow([
                    m.service_type, m.title, m.mileage_at_service, m.cost,
                    m.service_provider, m.status, m.due_date, m.completed_date
                ])
            writer.writerow([])

            # Diagnostics
            writer.writerow(['ACTIVE & HISTORICAL DIAGNOSTICS (DTC)'])
            writer.writerow(['DTC Code', 'System', 'Severity', 'Description', 'Status', 'Detected At'])
            for d in v.diagnostic_records:
                writer.writerow([
                    d.dtc_code, d.system, d.severity, d.description, d.status, d.detected_at
                ])
            writer.writerow([])
            writer.writerow(['-' * 50])

        return output.getvalue()
