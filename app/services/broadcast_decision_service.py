from datetime import datetime

class BroadcastDecisionService:
    """
    AI-native logic to select Unicast vs Multicast
    """

    def decide(
        self,
        severity_score: float,
        num_hospitals: int,
        num_ambulances: int,
        geo_radius_km: float
    ):
        receivers = num_hospitals + num_ambulances

        if severity_score >= 0.7 and receivers >= 2 and geo_radius_km >= 1.0:
            return {
                "mode": "MULTICAST",
                "tech": "ATSC_3.0_ROUTE",
                "reason": "High severity + multiple receivers",
                "timestamp": datetime.utcnow().isoformat()
            }

        return {
            "mode": "UNICAST",
            "tech": "5G_QOS",
            "reason": "Low severity or single receiver",
            "timestamp": datetime.utcnow().isoformat()
        }
