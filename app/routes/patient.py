from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from flask_socketio import emit
from datetime import datetime
import json
import numpy as np
from app.services.atsc_service import deliver_via_atsc_multicast
from app.services.delivery_mode_service import decide_delivery_mode
from app.services.atsc_service import deliver_via_atsc_multicast
from app.services.geofence_service import get_receivers_in_geofence
from app.services.delivery_mode_service import decide_delivery_mode
from app.services.atsc_service import deliver_via_atsc_multicast
from ml_models.delivery_mode_ml import DeliveryModeML
from app.services.geofence_service import calculate_distance
import random




from app.models import Patient, Emergency
from app.extensions import db, socketio
from app.services.network_slicing_service import NetworkSlicingService
from ml_models.ml_service import HealthPredictionService


patient_bp = Blueprint('patient', __name__)

DISEASE_LABELS = ["Cancer", "Diabetes", "Obesity", "Hypertension", "Asthma"]

ml_service = HealthPredictionService()
slicing_service = NetworkSlicingService()


def process_ml_predictions(raw_prediction):
    probs = raw_prediction.get('predictions', [])
    threshold = 0.5

    conditions = [
        DISEASE_LABELS[i] for i, p in enumerate(probs) if p >= threshold
    ]
    confidences = [
        float(p) for p in probs if p >= threshold
    ]

    if not conditions:
        idx = int(np.argmax(probs))
        conditions = [DISEASE_LABELS[idx]]
        confidences = [float(probs[idx])]

    recommendations = ml_service.get_recommendations(conditions)

    return {
        'conditions': conditions,
        'confidences': confidences,
        'recommendations': recommendations
    }


@patient_bp.route('/dashboard')
@login_required
def dashboard():
    patient = Patient.query.get(current_user.id)

    active_emergency = Emergency.query.filter_by(
        patient_id=current_user.id
    ).order_by(Emergency.created_at.desc()).first()

    return render_template(
        'patient/dashboard.html',
        patient=patient,
        active_emergency=active_emergency
    )


@patient_bp.route('/trigger-emergency', methods=['POST'])
@login_required
def trigger_emergency():

    # 1️⃣ Create emergency
    emergency = Emergency(
        patient_id=current_user.id,
        status='PENDING',
        created_at=datetime.utcnow()
    )
    db.session.add(emergency)
    db.session.flush()  # get emergency.id

    # 2️⃣ Allocate 5G network slice (control plane / unicast)
    slice_result = slicing_service.allocate_emergency_slice(emergency.id)

    # 3️⃣ ML prediction
    patient_data = {
        'Age': current_user.Age,
        'Gender': current_user.Gender,
        'Blood_Type': current_user.Blood_Type,
        'Test_Result': current_user.Test_Result or 'Normal',
        'medication': current_user.medication or 'None',
        'Admission_Type': 'Emergency'
    }

    raw_prediction = ml_service.predict(patient_data)
    predictions = process_ml_predictions(raw_prediction)

    emergency.predicted_conditions = json.dumps(predictions['conditions'])
    emergency.confidence_scores = json.dumps(predictions['confidences'])
    emergency.ml_recommendation = "\n".join(predictions['recommendations'])

    # 4️⃣ Geo-fenced receiver discovery
    current_user.lat = random.uniform(16.48, 16.58)
    current_user.lon = random.uniform(80.60, 80.72)
    db.session.commit()

    # 5️⃣ Geo-fenced receiver discovery
    receivers = get_receivers_in_geofence(
        current_user.lat,
        current_user.lon
    )
    # choose nearest hospital
    if receivers["hospital_list"]:
        selected_hospital = min(
            receivers["hospital_list"],
            key=lambda h: calculate_distance(
                current_user.lat,
                current_user.lon,
                h.lat,
                h.lon
            )
        )
        emergency.assigned_hospital_id = selected_hospital.id
    nearby_hospitals = [h.id for h in receivers["hospital_list"]]
    nearby_ambulances = [a.id for a in receivers["ambulance_list"]]
    num_hospitals = receivers["hospitals"]
    num_ambulances = receivers["ambulances"]

    total_receivers = num_hospitals + num_ambulances

    # 6️⃣ Delivery mode decision (AI)
    delivery_ml = DeliveryModeML()

    network_load = random.uniform(0.1, 0.9)

    # ✅ FIXED: use avg_distance (not radius)
    distance = receivers["avg_distance"]

    severity = max(predictions["confidences"])

    decision = delivery_ml.predict(
        num_receivers=total_receivers,
        network_load=network_load,
        distance=distance,
        severity=severity
    )

    emergency.delivery_mode = decision["mode"]
    emergency.delivery_reason = decision["reason"]
    emergency.transport = decision["transport"]

    def compute_qos(severity, distance, network_load, num_receivers):

        score = 0

        # 🔴 Severity (MOST IMPORTANT)
        if severity > 0.7:
            score += 3
        elif severity > 0.4:
            score += 2
        else:
            score += 1

        # 📍 Distance (far = more urgent routing)
        if distance > 5:
            score += 2
        elif distance > 2:
            score += 1

        # 🌐 Network load (high load → higher QoS needed)
        if network_load > 0.7:
            score += 2
        elif network_load > 0.4:
            score += 1

        # 📡 Number of receivers (broadcast complexity)
        if num_receivers > 5:
            score += 1

        # 🎯 Final mapping
        if score >= 6:
            return 1  # 🔴 Critical
        elif score >= 3:
            return 2  # 🟡 Medium
        else:
            return 3  # 🟢 Low

    qos = compute_qos(
        severity,
        distance,
        network_load,
        total_receivers
    )

    emergency.qos_level = qos
    # 6️⃣ ATSC multicast only if selected
    if decision["mode"] == "MULTICAST":
        deliver_via_atsc_multicast(
            emergency=emergency,
            patient=current_user,
            predictions=predictions,
            slice_id=slice_result.get("slice_id")
        )

    db.session.commit()

    # 7️⃣ Notify all dashboards
    socketio.emit("delivery_mode", {
        "emergency_id": emergency.id,
        "mode": decision["mode"],
        "transport": decision["transport"],
        "reason": decision["reason"]
    })

    return jsonify({
        "status": "success",
        "emergency_id": emergency.id,
        "slice_id": slice_result.get("slice_id"),
        "delivery_mode": decision["mode"],
        "delivery_reason": decision["reason"],
        "predictions": predictions,
        "nearby_hospitals": nearby_hospitals,
        "nearby_ambulances": nearby_ambulances
    })



@patient_bp.route('/emergency-status/<int:emergency_id>')
@login_required
def emergency_status(emergency_id):
    emergency = Emergency.query.get_or_404(emergency_id)

    conditions, scores = emergency.get_predictions()
    recommendations = emergency.get_recommendations()

    return jsonify({
        'status': emergency.status,
        'assigned_ambulance': emergency.assigned_ambulance_id,
        'assigned_hospital': emergency.assigned_hospital_id,
        'conditions': conditions,
        'confidences': scores,
        'recommendations': recommendations
    })
