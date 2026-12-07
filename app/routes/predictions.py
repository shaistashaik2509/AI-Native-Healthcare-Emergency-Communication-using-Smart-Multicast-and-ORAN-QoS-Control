from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import Patient
from ml_models.ml_service import HealthPredictionService
from app_init import db

prediction_bp = Blueprint('predictions', __name__)
ml_service = HealthPredictionService()


@prediction_bp.route('/emergency/predict/<int:patient_id>', methods=['POST'])
@login_required
def predict_emergency(patient_id):
    """Endpoint for emergency health prediction"""
    patient = Patient.query.get_or_404(patient_id)

    try:
        result = ml_service.predict(patient)
        db.session.commit()
        return jsonify(result), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
