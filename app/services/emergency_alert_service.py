import json
from app.services.broadcast_decision_service import BroadcastDecisionService
from app.extensions import socketio

class EmergencyAlertService:

    def __init__(self):
        self.decision_engine = BroadcastDecisionService()

    def process_emergency(self, severity_score):
        decision = self.decision_engine.decide(
            severity_score=severity_score,
            num_hospitals=3,
            num_ambulances=2,
            geo_radius_km=5.0
        )

        alert = {
            "alert_id": "EMG_001",
            "type": "Medical Emergency",
            "severity": "CRITICAL",
            "decision": decision
        }

        if decision["mode"] == "MULTICAST":
            socketio.emit("multicast_alert", alert)

        return alert
