from datetime import date, timedelta
from app.models import db, MaintenanceRecord, Vehicle

class MaintenanceService:
    @classmethod
    def get_upcoming_services(cls, vehicle_id=None, days_ahead=60):
        query = MaintenanceRecord.query.filter(
            MaintenanceRecord.status.in_(['scheduled', 'overdue'])
        )
        if vehicle_id:
            query = query.filter(MaintenanceRecord.vehicle_id == vehicle_id)
        
        # Check for overdue items
        today = date.today()
        records = query.order_by(MaintenanceRecord.due_date.asc()).all()
        for r in records:
            if r.due_date and r.due_date < today and r.status == 'scheduled':
                r.status = 'overdue'
        db.session.commit()
        return records

    @classmethod
    def get_service_history(cls, vehicle_id=None):
        query = MaintenanceRecord.query.filter(MaintenanceRecord.status == 'completed')
        if vehicle_id:
            query = query.filter(MaintenanceRecord.vehicle_id == vehicle_id)
        return query.order_by(MaintenanceRecord.completed_date.desc()).all()

    @classmethod
    def create_service(cls, vehicle_id, data):
        due_d = None
        if data.get('due_date'):
            due_d = date.fromisoformat(data['due_date'])
        
        record = MaintenanceRecord(
            vehicle_id=vehicle_id,
            service_type=data.get('service_type', 'inspection'),
            title=data.get('title', 'Scheduled Service'),
            description=data.get('description', ''),
            mileage_at_service=float(data.get('mileage_at_service', 0.0)),
            cost=float(data.get('cost', 0.0)),
            service_provider=data.get('service_provider', 'Authorized Service Partner'),
            status=data.get('status', 'scheduled'),
            due_date=due_d
        )
        db.session.add(record)
        db.session.commit()
        return record

    @classmethod
    def complete_service(cls, maintenance_id, cost=None):
        rec = MaintenanceRecord.query.get_or_404(maintenance_id)
        rec.status = 'completed'
        rec.completed_date = date.today()
        if cost is not None:
            rec.cost = float(cost)
        db.session.commit()
        return rec
