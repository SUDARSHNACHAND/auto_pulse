from datetime import datetime, timezone
from app.models import db

class Vehicle(db.Model):
    __tablename__ = 'vehicles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=True, index=True)
    make = db.Column(db.String(50), nullable=False, default='BMW')
    model = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer, nullable=False, default=2024)
    vin = db.Column(db.String(17), unique=True, nullable=False, index=True)
    license_plate = db.Column(db.String(20), nullable=False)
    engine_type = db.Column(db.String(100), nullable=False)
    engine_displacement = db.Column(db.Float, nullable=False, default=3.0)
    transmission = db.Column(db.String(50), default='Automatic')
    powertrain_type = db.Column(db.String(30), default='petrol')  # petrol, hybrid, electric
    image_url = db.Column(db.String(255), nullable=True)
    mileage = db.Column(db.Float, default=12500.0)
    health_percentage = db.Column(db.Integer, default=95)
    connection_status = db.Column(db.String(30), default='connected')  # connected, disconnected, standby
    last_seen = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    telemetry_records = db.relationship('VehicleTelemetry', backref='vehicle', lazy='dynamic', cascade='all, delete-orphan')
    diagnostic_records = db.relationship('DiagnosticRecord', backref='vehicle', lazy='dynamic', cascade='all, delete-orphan')
    battery_records = db.relationship('BatteryHealth', backref='vehicle', lazy='dynamic', cascade='all, delete-orphan')
    fuel_records = db.relationship('FuelRecord', backref='vehicle', lazy='dynamic', cascade='all, delete-orphan')
    maintenance_records = db.relationship('MaintenanceRecord', backref='vehicle', lazy='dynamic', cascade='all, delete-orphan')
    alerts = db.relationship('AlertRecord', backref='vehicle', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'make': self.make,
            'model': self.model,
            'year': self.year,
            'vin': self.vin,
            'license_plate': self.license_plate,
            'engine_type': self.engine_type,
            'engine_displacement': self.engine_displacement,
            'transmission': self.transmission,
            'powertrain_type': self.powertrain_type,
            'image_url': self.image_url,
            'mileage': round(self.mileage, 1),
            'health_percentage': self.health_percentage,
            'connection_status': self.connection_status,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
