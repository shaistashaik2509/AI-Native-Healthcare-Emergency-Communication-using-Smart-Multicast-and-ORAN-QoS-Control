import json
import os
from datetime import datetime

ATSC_ROUTE_PATH = os.path.join(os.getcwd(), "atsc", "route", "emergency.json")

def multicast_via_atsc(emergency, patient, predictions, slice_id):
    payload = {
        "emergency_id": emergency.id,
        "patient": {
            "name": patient.Name,
            "age": patient.Age,
            "gender": patient.Gender
        },
        "predictions": [
            {
                "disease": d,
                "confidence": c
            }
            for d, c in zip(predictions["conditions"], predictions["confidences"])
        ],
        "network_slice": slice_id,
        "delivery_mode": "MULTICAST",
        "transport": "ATSC_3_ROUTE_DASH",
        "timestamp": datetime.utcnow().isoformat()
    }

    with open(ATSC_ROUTE_PATH, "w") as f:
        json.dump(payload, f, indent=2)

    print("📡 ATSC 3.0 MULTICAST PAYLOAD WRITTEN")
