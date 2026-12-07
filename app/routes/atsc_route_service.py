# app/services/atsc_route_service.py

def broadcast_emergency_route(emergency):
    """
    Logical ATSC 3.0 ROUTE broadcast
    """

    return {
        "atsc_service": "EMERGENCY_ALERT",
        "protocol": "ROUTE/DASH",
        "service_id": f"EMG-{emergency.id}",
        "payload": {
            "emergency_id": emergency.id,
            "patient_id": emergency.patient_id,
            "timestamp": emergency.created_at.isoformat()
        }
    }
