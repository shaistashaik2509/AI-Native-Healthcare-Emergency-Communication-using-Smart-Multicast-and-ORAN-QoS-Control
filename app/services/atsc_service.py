import json
import os
from datetime import datetime

ATSC_ROUTE_DIR = os.path.join(os.getcwd(), "atsc", "route")

def deliver_via_atsc_multicast(emergency, patient, predictions, slice_id):
    payload = {
        "emergency_id": emergency.id,
        "patient": {
            "name": patient.Name,
            "age": patient.Age,
            "gender": patient.Gender
        },
        "predictions": [
            {
                "condition": d,
                "confidence": c
            }
            for d, c in zip(
                predictions["conditions"],
                predictions["confidences"]
            )
        ],
        "network_slice": slice_id,
        "delivery_mode": "MULTICAST",
        "transport": "ATSC_3_ROUTE_DASH",
        "timestamp": datetime.utcnow().isoformat()
    }

    os.makedirs(ATSC_ROUTE_DIR, exist_ok=True)

    with open(os.path.join(ATSC_ROUTE_DIR, "emergency.json"), "w") as f:
        json.dump(payload, f, indent=2)

    print("📡 Emergency delivered via ATSC 3.0 ROUTE (multicast)")
