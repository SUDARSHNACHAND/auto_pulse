import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'autopulse-secret-key-m-performance-2026')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    TELEMETRY_INTERVAL = float(os.environ.get('TELEMETRY_INTERVAL', 1.5))
    ALERT_COOLDOWN_SECONDS = int(os.environ.get('ALERT_COOLDOWN_SECONDS', 30))
    OBD_MODE = os.environ.get('OBD_MODE', 'SIMULATION')  # SIMULATION or REAL_OBD2
    SIMULATION_ENABLED = os.environ.get('SIMULATION_ENABLED', 'True').lower() in ('true', '1', 't')
    MAX_HISTORICAL_TELEMETRY = int(os.environ.get('MAX_HISTORICAL_TELEMETRY', 200))

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f"sqlite:///{os.path.join(BASE_DIR, 'autopulse.db')}"
    )

class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    TELEMETRY_INTERVAL = 0.1
    ALERT_COOLDOWN_SECONDS = 1

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f"sqlite:///{os.path.join(BASE_DIR, 'autopulse_prod.db')}"
    )

config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
