"""
Manual database seeding and reset utility for AutoPulse.
"""
from app import create_app
from app.models import db
from app.services.vehicle_service import VehicleService

def seed():
    app = create_app('development')
    with app.app_context():
        print("[AutoPulse] Initializing database tables...")
        db.create_all()
        print("[AutoPulse] Seeding preloaded BMW and MINI garage vehicles...")
        VehicleService.seed_default_garage()
        print("[AutoPulse] Database seeding complete!")

if __name__ == '__main__':
    seed()
