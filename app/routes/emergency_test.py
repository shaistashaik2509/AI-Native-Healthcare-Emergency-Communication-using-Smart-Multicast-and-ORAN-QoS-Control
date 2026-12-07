from flask import Blueprint, jsonify
from app.services.emergency_alert_service import EmergencyAlertService

test_bp = Blueprint('test', __name__, url_prefix='/test')

@test_bp.route('/trigger')
def trigger():
    service = EmergencyAlertService()
    alert = service.process_emergency(severity_score=0.85)
    return jsonify(alert)
