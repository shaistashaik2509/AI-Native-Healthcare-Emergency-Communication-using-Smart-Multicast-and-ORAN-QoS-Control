from app.extensions import db
from app_init import create_app
from app.models import Ambulance, Hospital

app = create_app()

with app.app_context():
    # Ambulances
    ambulances = [
        Ambulance(id="Ambulance-1", lat=16.50, lon=80.62),
        Ambulance(id="Ambulance-2", lat=16.55, lon=80.68),
        Ambulance(id="Ambulance-3", lat=16.52, lon=80.70),
        Ambulance(id="Ambulance-4", lat=16.48, lon=80.66),
    ]

    # Hospitals
    hospitals = [
        Hospital(id="Hospital-A", name="City Hospital", lat=16.58, lon=80.72),
        Hospital(id="Hospital-B", name="Care Hospital", lat=16.47, lon=80.60),
        Hospital(id="Hospital-C", name="Apollo", lat=16.53, lon=80.69),
    ]

    db.session.add_all(ambulances + hospitals)
    db.session.commit()

    print("✅ Data inserted successfully")