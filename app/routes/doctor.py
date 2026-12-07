# app/routes/doctor.py

from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from app.models import Emergency, Patient
from app.extensions import db, socketio
from datetime import datetime
import json
from app.models import Ambulance
from flask import Blueprint, render_template, jsonify, request

doctor_bp = Blueprint('doctor', __name__)


@doctor_bp.route('/dashboard')
@login_required
def dashboard():
    hospital = request.args.get('hospital', 'Hospital-A')

    emergencies = Emergency.query.filter(
        Emergency.status.in_(['PENDING', 'ASSIGNED'])
    ).order_by(Emergency.created_at.desc()).all()

    return render_template(
        'doctor/dashboard.html',
        emergencies=emergencies,
        hospital=hospital
    )



@doctor_bp.route('/accept/<int:emergency_id>', methods=['POST'])
@login_required
def accept_diagnosis(emergency_id):
    emergency = Emergency.query.get_or_404(emergency_id)

    if emergency.assigned_hospital_id:
        return jsonify({'status': 'taken'})

    hospital = request.args.get('hospital', 'Hospital-A')

    emergency.assigned_hospital_id = hospital
    db.session.commit()

    socketio.emit('hospital_assigned', {
        'emergency_id': emergency.id,
        'hospital_id': hospital
    })

    return jsonify({'status': 'success'})


@doctor_bp.route('/emergency/<int:emergency_id>/resolve', methods=['POST'])
@login_required
def resolve_emergency(emergency_id):
    emergency = Emergency.query.get_or_404(emergency_id)

    # ✅ mark resolved
    emergency.status = 'RESOLVED'
    emergency.resolved_at = datetime.utcnow()

    # 🔥 FREE AMBULANCE
    if emergency.assigned_ambulance_id:
        amb = Ambulance.query.get(emergency.assigned_ambulance_id)
        if amb:
            amb.status = "AVAILABLE"

    db.session.commit()

    socketio.emit('emergency_resolved', {
        'emergency_id': emergency.id
    })

    return jsonify({'status': 'success'})
