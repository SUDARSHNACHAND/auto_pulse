from datetime import datetime, timezone
from app.models import db

class FuelRecord(db.Model):
    __tablename__ = 'fuel_records'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False, index=True)
    fuel_level_pct = db.Column(db.Float, default=70.0)
    avg_consumption_l100km = db.Column(db.Float, default=9.5)
    estimated_range_km = db.Column(db.Float, default=450.0)
    odometer_km = db.Column(db.Float, default=12500.0)
    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'fuel_level_pct': round(self.fuel_level_pct, 1),
            'avg_consumption_l100km': round(self.avg_consumption_l100km, 1),
            'estimated_range_km': round(self.estimated_range_km, 1),
            'odometer_km': round(self.odometer_km, 1),
            'recorded_at': self.recorded_at.isoformat() if self.recorded_at else None
        }
