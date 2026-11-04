from datetime import datetime, timezone
from app.models import db

class BatteryHealth(db.Model):
    __tablename__ = 'battery_health'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False, index=True)
    voltage_12v = db.Column(db.Float, default=12.6)
    state_of_health_pct = db.Column(db.Float, default=96.0)
    temperature_c = db.Column(db.Float, default=25.0)
    hv_soc_pct = db.Column(db.Float, nullable=True)  # State of Charge for Hybrid (e.g. BMW M5)
    hv_voltage = db.Column(db.Float, nullable=True)  # Traction Battery Voltage
    charging_status = db.Column(db.String(30), default='discharging')  # discharging, charging, full, standby
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'voltage_12v': round(self.voltage_12v, 2),
            'state_of_health_pct': round(self.state_of_health_pct, 1),
            'temperature_c': round(self.temperature_c, 1),
            'hv_soc_pct': round(self.hv_soc_pct, 1) if self.hv_soc_pct is not None else None,
            'hv_voltage': round(self.hv_voltage, 1) if self.hv_voltage is not None else None,
            'charging_status': self.charging_status,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
