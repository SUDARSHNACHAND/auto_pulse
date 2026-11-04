from flask import jsonify
from app.routes.auth import auth_bp
from app.routes.views import views_bp
from app.routes.api_vehicles import api_vehicles_bp
from app.routes.api_telemetry import api_telemetry_bp
from app.routes.api_diagnostics import api_diagnostics_bp
from app.routes.api_maintenance import api_maintenance_bp
from app.routes.api_alerts import api_alerts_bp
from app.routes.api_analytics import api_analytics_bp
from app.routes.api_admin import api_admin_bp

def register_routes(app):
    # Health checks
    @app.route('/health')
    @app.route('/api/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'AutoPulse Vehicle Health Monitoring Platform',
            'version': '1.0.0'
        }), 200

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)
    app.register_blueprint(api_vehicles_bp)
    app.register_blueprint(api_telemetry_bp)
    app.register_blueprint(api_diagnostics_bp)
    app.register_blueprint(api_maintenance_bp)
    app.register_blueprint(api_alerts_bp)
    app.register_blueprint(api_analytics_bp)
    app.register_blueprint(api_admin_bp)
