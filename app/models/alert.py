from datetime import datetime, timezone
from app.models import db

class AlertRecord(db.Model):
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False)  # engine, battery, fuel, maintenance, high_load, dtc, tire
    priority = db.Column(db.String(20), nullable=False, default='warning')  # critical, warning, informational
    title = db.Column(db.String(120), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(30), default='active', index=True)  # active, acknowledged, resolved
    triggered_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    acknowledged_at = db.Column(db.DateTime, nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)

    def acknowledge(self):
        self.status = 'acknowledged'
        self.acknowledged_at = datetime.now(timezone.utc)

    def resolve(self):
        self.status = 'resolved'
        self.resolved_at = datetime.now(timezone.utc)

    def to_dict(self):
        return {
            'id': self.id,
            'vehicle_id': self.vehicle_id,
            'category': self.category,
            'priority': self.priority,
            'title': self.title,
            'message': self.message,
            'status': self.status,
            'triggered_at': self.triggered_at.isoformat() if self.triggered_at else None,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }
