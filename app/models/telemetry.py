from datetime import datetime, timezone
from app.models import db

class VehicleTelemetry(db.Model):
    __tablename__ = 'vehicle_telemetry'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False, index=True)
    speed = db.Column(db.Float, default=0.0)
    rpm = db.Column(db.Integer, default=800)
    engine_temp = db.Column(db.Float, default=90.0)
    coolant_temp = db.Column(db.Float, default=88.0)
    engine_load = db.Column(db.Float, default=20.0)
    battery_voltage = db.Column(db.Float, default=12.6)
    fuel_level = db.Column(db.Float, default=75.0)
    current_consumption = db.Column(db.Float, default=8.5)
    tire_pressure_fl = db.Column(db.Float, default=32.0)
    tire_pressure_fr = db.Column(db.Float, default=32.0)
    tire_pressure_rl = db.Column(db.Float, default=32.0)
    tire_pressure_rr = db.Column(db.Float, default=32.0)
    data_source = db.Column(db.String(20), default='simulated')  # 'simulated' or 'obd2'
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'speed': round(self.speed, 1),
            'rpm': int(self.rpm),
            'engine_temp': round(self.engine_temp, 1),
            'coolant_temp': round(self.coolant_temp, 1),
            'engine_load': round(self.engine_load, 1),
            'battery_voltage': round(self.battery_voltage, 2),
            'fuel_level': round(self.fuel_level, 1),
            'current_consumption': round(self.current_consumption, 1),
            'tire_pressure_fl': round(self.tire_pressure_fl, 1),
            'tire_pressure_fr': round(self.tire_pressure_fr, 1),
            'tire_pressure_rl': round(self.tire_pressure_rl, 1),
            'tire_pressure_rr': round(self.tire_pressure_rr, 1),
            'data_source': self.data_source,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
