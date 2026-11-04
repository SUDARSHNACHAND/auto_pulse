from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.telemetry import VehicleTelemetry
from app.models.diagnostics import DiagnosticRecord
from app.models.battery import BatteryHealth
from app.models.fuel import FuelRecord
from app.models.maintenance import MaintenanceRecord
from app.models.alert import AlertRecord
from app.models.activity_log import ActivityLog

__all__ = [
    'db',
    'User',
    'Vehicle',
    'VehicleTelemetry',
    'DiagnosticRecord',
    'BatteryHealth',
    'FuelRecord',
    'MaintenanceRecord',
    'AlertRecord',
    'ActivityLog'
]
