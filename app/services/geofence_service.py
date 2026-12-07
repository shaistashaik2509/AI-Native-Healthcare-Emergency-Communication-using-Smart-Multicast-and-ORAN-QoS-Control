import math
from app.models import Ambulance, Hospital


def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius (km)

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(dlon/2)**2)

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c  # distance in km


def get_receivers_in_geofence(patient_lat, patient_lon, radius=7):
    hospitals = Hospital.query.all()
    ambulances = Ambulance.query.filter_by(status="AVAILABLE").all()

    nearby_hospitals = []
    nearby_ambulances = []

    hospital_distances = []
    ambulance_distances = []

    # hospitals
    for h in hospitals:
        d = calculate_distance(patient_lat, patient_lon, h.lat, h.lon)
        if d <= radius:
            nearby_hospitals.append(h)
            hospital_distances.append(d)

    # ambulances
    for a in ambulances:
        d = calculate_distance(patient_lat, patient_lon, a.lat, a.lon)
        if d <= radius:
            nearby_ambulances.append(a)
            ambulance_distances.append(d)

    # 🔥 compute average distance
    all_distances = hospital_distances + ambulance_distances

    if all_distances:
        avg_distance = sum(all_distances) / len(all_distances)
    else:
        avg_distance = radius  # fallback

    return {
        "hospitals": len(nearby_hospitals),
        "ambulances": len(nearby_ambulances),
        "hospital_list": nearby_hospitals,
        "ambulance_list": nearby_ambulances,
        "avg_distance": avg_distance   # ✅ NEW
    }