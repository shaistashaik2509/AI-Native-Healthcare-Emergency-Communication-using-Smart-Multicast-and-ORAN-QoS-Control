import numpy as np
import pickle
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "delivery_model_final.pkl")


class DeliveryModeML:

    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError("❌ Trained model not found! Train in Jupyter first.")

        with open(MODEL_PATH, "rb") as f:
            self.model = pickle.load(f)

    def predict(self, num_receivers, network_load, distance=5, severity=0.5):
        X = np.array([[num_receivers, network_load, distance, severity]])

        pred = self.model.predict(X)[0]

        # Model-1: 1 = MULTICAST, 0 = UNICAST
        if pred == 1:
            reason = f"AI selected multicast: receivers={num_receivers}, load={network_load:.2f}"

            return {
                "mode": "MULTICAST",
                "transport": "ATSC 3.0 (AI-based)",
                "reason": reason
            }
        else:
            reason = f"AI selected unicast: receivers={num_receivers}, load={network_load:.2f}"

            return {
                "mode": "UNICAST",
                "transport": "5G NR Unicast (AI-based)",
                "reason": reason
            }