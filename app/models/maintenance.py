from datetime import datetime, date, timezone
from app.models import db

class MaintenanceRecord(db.Model):
    __tablename__ = 'maintenance'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False, index=True)
    service_type = db.Column(db.String(50), nullable=False)  # oil, brakes, tires, battery, coolant, inspection, spark_plugs, transmission
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    mileage_at_service = db.Column(db.Float, nullable=False, default=10000.0)
    cost = db.Column(db.Float, default=0.0)
    service_provider = db.Column(db.String(100), default='BMW Certified Service')
    status = db.Column(db.String(30), default='scheduled')  # scheduled, in_progress, completed, overdue
    due_date = db.Column(db.Date, nullable=True)
    completed_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'service_type': self.service_type,
            'title': self.title,
            'description': self.description,
            'mileage_at_service': round(self.mileage_at_service, 1),
            'cost': round(self.cost, 2),
            'service_provider': self.service_provider,
            'status': self.status,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'completed_date': self.completed_date.isoformat() if self.completed_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
