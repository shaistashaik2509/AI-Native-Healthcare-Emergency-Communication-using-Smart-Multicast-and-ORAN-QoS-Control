# app/routes/ambulance.py

from flask import Blueprint, render_template, jsonify, request
from app.models import Emergency, Ambulance, Hospital
from app.extensions import db, socketio
from app.services.route_optimization_service import get_osm_route
import json

ambulance_bp = Blueprint('ambulance', __name__, url_prefix='/ambulance')


# ---------------- Dashboard ----------------

@ambulance_bp.route('/dashboard')
def dashboard():
    unit = request.args.get('unit', 'Ambulance-1')

    emergencies = Emergency.query.filter(
        Emergency.status.in_(['PENDING', 'ASSIGNED'])
    ).order_by(Emergency.created_at.desc()).all()

    ambulance = Ambulance.query.get(unit)

    return render_template(
        'ambulance/dashboard.html',
        emergencies=emergencies,
        unit=unit,
        amb_lat=ambulance.lat,
        amb_lon=ambulance.lon
    )


# ---------------- Accept Emergency ----------------

@ambulance_bp.route('/accept/<int:emergency_id>', methods=['POST'])
def accept_emergency(emergency_id):

    emergency = Emergency.query.get_or_404(emergency_id)

    if emergency.status != 'PENDING':
        return jsonify({'status': 'already_assigned'})

    unit = request.args.get('unit', 'Ambulance-1')

    emergency.status = 'ASSIGNED'
    emergency.assigned_ambulance_id = unit

    ambulance = Ambulance.query.get(unit)

    # ---------------- Hospital Selection ----------------
    from app.services.geofence_service import get_receivers_in_geofence, calculate_distance

    receivers = get_receivers_in_geofence(
        emergency.patient.lat,
        emergency.patient.lon
    )

    if receivers["hospital_list"]:
        hospital = min(
            receivers["hospital_list"],
            key=lambda h: calculate_distance(
                emergency.patient.lat,
                emergency.patient.lon,
                h.lat,
                h.lon
            )
        )
    else:
        hospital = Hospital.query.first()

    emergency.assigned_hospital_id = hospital.id

    # ---------------- Initial Route ----------------
    route = get_osm_route(
        ambulance_loc=(ambulance.lat, ambulance.lon),
        patient_loc=(emergency.patient.lat, emergency.patient.lon),
        hospital_loc=(hospital.lat, hospital.lon)
    )

    emergency.route = json.dumps({
        "route1": route["ambulance_to_patient"],
        "route2": route["patient_to_hospital"]
    })

    ambulance.status = "BUSY"

    db.session.commit()

    socketio.emit('emergency_assigned', {
        'emergency_id': emergency.id,
        'assigned_ambulance': unit
    })

    return jsonify({'status': 'success'})


# ---------------- Live Route (HYBRID) ----------------

@ambulance_bp.route('/live_route/<int:emergency_id>')
def live_route(emergency_id):

    emergency = Emergency.query.get_or_404(emergency_id)

    if not emergency.assigned_ambulance_id:
        return jsonify({"error": "No ambulance assigned"})

    ambulance = Ambulance.query.get(emergency.assigned_ambulance_id)
    hospital = Hospital.query.get(emergency.assigned_hospital_id)

    # ---------------- LOAD ROUTE ----------------
    route_data = json.loads(emergency.route)

    route1 = route_data.get("route1", [])
    route2 = route_data.get("route2", [])

    if not route2:
        return jsonify({"error": "Route missing"})

    # ---------------- ROUTE INDEX ----------------
    if emergency.route_index is None:
        emergency.route_index = 0

    idx = emergency.route_index

    # ---------------- PHASE 1 (AMBULANCE → PATIENT) ----------------
    if idx < len(route1):

        next_point = route1[idx]

        ambulance.lat += (next_point[0] - ambulance.lat) * 0.5
        ambulance.lon += (next_point[1] - ambulance.lon) * 0.5

        if abs(ambulance.lat - next_point[0]) < 0.00005:
            emergency.route_index += 1

    # ---------------- PHASE 2 (PATIENT → HOSPITAL) ----------------
    else:

        idx2 = idx - len(route1)

        if idx2 < len(route2):

            next_point = route2[idx2]

            ambulance.lat += (next_point[0] - ambulance.lat) * 0.5
            ambulance.lon += (next_point[1] - ambulance.lon) * 0.5

            if abs(ambulance.lat - next_point[0]) < 0.00005:
                emergency.route_index += 1

        else:
            print("✅ Reached hospital")
            emergency.status = "RESOLVED"
            ambulance.status = "AVAILABLE"

    # ---------------- ROUTE UPDATE (PHASE-AWARE) ----------------
    if emergency.route_index % 5 == 0:

        # 🚑 STILL GOING TO PATIENT
        if emergency.route_index < len(route1):

            new_route = get_osm_route(
                ambulance_loc=(ambulance.lat, ambulance.lon),
                patient_loc=(emergency.patient.lat, emergency.patient.lon),
                hospital_loc=(hospital.lat, hospital.lon)
            )

            emergency.route = json.dumps({
                "route1": new_route["ambulance_to_patient"],
                "route2": new_route["patient_to_hospital"]
            })

        # 🏥 AFTER REACHING PATIENT
        else:

            new_route = get_osm_route(
                ambulance_loc=(ambulance.lat, ambulance.lon),
                patient_loc=(ambulance.lat, ambulance.lon),
                hospital_loc=(hospital.lat, hospital.lon)
            )

            emergency.route = json.dumps({
                "route1": [],  # remove blue route
                "route2": new_route["patient_to_hospital"]
            })

        print("🔄 Route updated (phase-aware)")

    db.session.commit()

    # ---------------- RETURN ----------------
    route_data = json.loads(emergency.route)

    return jsonify({
        "route1": route_data["route1"],
        "route2": route_data["route2"],
        "ambulance_location": [ambulance.lat, ambulance.lon]
    })