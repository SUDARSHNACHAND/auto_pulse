from datetime import datetime, timezone
from app.models import db

class DiagnosticRecord(db.Model):
    __tablename__ = 'diagnostics'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False, index=True)
    dtc_code = db.Column(db.String(10), nullable=False)
    system = db.Column(db.String(50), default='Powertrain')  # Powertrain, Chassis, Body, Network
    severity = db.Column(db.String(20), default='warning')  # informational, warning, critical
    description = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='active')  # active, pending, cleared
    detected_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    cleared_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'dtc_code': self.dtc_code,
            'system': self.system,
            'severity': self.severity,
            'description': self.description,
            'status': self.status,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'cleared_at': self.cleared_at.isoformat() if self.cleared_at else None
        }
