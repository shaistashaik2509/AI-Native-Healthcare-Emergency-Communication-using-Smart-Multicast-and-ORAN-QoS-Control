"""
AI Agent for Emergency Healthcare System
Perceive → Reason → Plan → Act
"""

from ml_models.health_model import predict_health   # your existing model
from app.services.delivery_policy import decide_delivery_mode


def calculate_severity(predictions):
    """
    Convert disease probabilities to severity score
    """

    weights = {
        "Cancer": 5,
        "Hypertension": 4,
        "Asthma": 3,
        "Diabetes": 3,
        "Obesity": 2
    }

    severity = 0

    for disease, prob in predictions.items():

        if disease in weights:
            severity += prob * weights[disease]

    return severity


def classify_severity(score):

    if score >= 4:
        return "HIGH"

    elif score >= 2:
        return "MEDIUM"

    else:
        return "LOW"


def process_emergency(patient_data, receivers):

    # --------------------------------------------------
    # 1 PERCEPTION
    # --------------------------------------------------

    predictions = predict_health(patient_data)

    # --------------------------------------------------
    # 2 REASONING
    # --------------------------------------------------

    severity_score = calculate_severity(predictions)

    severity_level = classify_severity(severity_score)

    # --------------------------------------------------
    # 3 PLANNING
    # --------------------------------------------------

    delivery_mode = decide_delivery_mode(severity_level, receivers)

    # --------------------------------------------------
    # 4 ACTION
    # --------------------------------------------------

    decision = {
        "predictions": predictions,
        "severity_score": severity_score,
        "severity_level": severity_level,
        "delivery_mode": delivery_mode
    }

    return decision