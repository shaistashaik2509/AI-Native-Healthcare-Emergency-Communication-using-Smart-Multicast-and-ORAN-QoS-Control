from app.extensions import db
from datetime import datetime

class Ambulance(db.Model):
    __tablename__ = 'ambulances'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(50), unique=True)
    status = db.Column(db.String(20), default='available')
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    assigned_emergency_id = db.Column(db.Integer, db.ForeignKey('emergencies.id'))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
