import os
import logging
from flask import Flask
from flask_socketio import SocketIO
from app.config import config_by_name
from app.models import db, User
from app.telemetry.simulator import telemetry_manager
from app.telemetry.socket_events import register_socket_events
from app.services.vehicle_service import VehicleService

socketio = SocketIO()

def create_app(config_name=None):
    if not config_name:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))

    # Logging setup
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    # Initialize extensions
    db.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*", async_mode="threading")
    telemetry_manager.init_app(app, socketio)

    # Register Socket.IO handlers
    register_socket_events(socketio)

    # Register Blueprints & Routes
    from app.routes import register_routes
    register_routes(app)

    # Database initialization & seeding
    with app.app_context():
        db.create_all()

        # Create default Admin and Driver users if none exist
        if not User.query.filter_by(username='admin').first():
            admin_user = User(
                username='admin',
                email='admin@autopulse.io',
                role='admin'
            )
            admin_user.set_password('Admin@2026')
            db.session.add(admin_user)

            driver_user = User(
                username='driver',
                email='driver@autopulse.io',
                role='driver'
            )
            driver_user.set_password('Driver@2026')
            db.session.add(driver_user)
            db.session.commit()

        # Seed preloaded BMW & MINI vehicles
        VehicleService.seed_default_garage()

        # Start telemetry simulation loop if enabled and not in testing
        if app.config.get('SIMULATION_ENABLED', True) and not app.config.get('TESTING', False):
            # Only launch thread in main process (avoid duplication in Flask reloader)
            if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not app.debug:
                telemetry_manager.start()

    return app
