import pytest
from app import create_app
from app.models import db, User, Vehicle
from app.services.vehicle_service import VehicleService

@pytest.fixture(scope='session')
def app():
    """Create and configure a clean Flask testing application instance."""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        # Ensure test database has vehicles
        VehicleService.seed_default_garage()
        yield app
        db.drop_all()

@pytest.fixture(scope='function')
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture(scope='function')
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()

@pytest.fixture(scope='function')
def auth_client(client, app):
    """A test client authenticated as the default admin user."""
    with app.app_context():
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin', email='admin@test.com', role='admin')
            admin.set_password('Admin@2026')
            db.session.add(admin)
            db.session.commit()

    with client.session_transaction() as sess:
        sess['user_id'] = admin.id
        sess['username'] = admin.username
        sess['role'] = admin.role

    return client
