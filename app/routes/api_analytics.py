from flask import Blueprint, request, jsonify, Response
from app.services.analytics_service import AnalyticsService

api_analytics_bp = Blueprint('api_analytics', __name__, url_prefix='/api/analytics')

@api_analytics_bp.route('/garage', methods=['GET'])
def get_garage_analytics():
    data = AnalyticsService.get_garage_analytics()
    return jsonify(data), 200

@api_analytics_bp.route('/vehicles/<int:vehicle_id>', methods=['GET'])
def get_vehicle_analytics(vehicle_id):
    timeframe = request.args.get('timeframe', 'weekly')
    data = AnalyticsService.get_vehicle_analytics(vehicle_id, timeframe=timeframe)
    return jsonify(data), 200

@api_analytics_bp.route('/export', methods=['GET'])
def export_csv_report():
    vehicle_id = request.args.get('vehicle_id')
    v_id = int(vehicle_id) if vehicle_id else None
    csv_content = AnalyticsService.export_csv_report(v_id)

    filename = f"autopulse_report_v{vehicle_id}.csv" if vehicle_id else "autopulse_garage_report.csv"

    return Response(
        csv_content,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )
