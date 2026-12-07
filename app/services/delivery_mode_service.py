def decide_delivery_mode(num_hospitals, num_ambulances, threshold=3):
    total = num_hospitals + num_ambulances

    if total >= threshold:
        return {
            "mode": "MULTICAST",
            "transport": "ATSC 3.0 (ROUTE/DASH)",
            "reason": f"{total} receivers in geo-fenced area"
        }
    else:
        return {
            "mode": "UNICAST",
            "transport": "5G NR Unicast",
            "reason": f"Only {total} receiver(s)"
        }

