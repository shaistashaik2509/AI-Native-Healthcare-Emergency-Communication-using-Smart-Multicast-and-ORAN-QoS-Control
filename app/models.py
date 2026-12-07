from app.extensions import db
from flask_login import UserMixin
from datetime import datetime
import json


class Patient(UserMixin, db.Model):
    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)
    Name = db.Column(db.String(100), nullable=False)
    Age = db.Column(db.Integer)
    Gender = db.Column(db.String(10))
    Blood_Type = db.Column('Blood Type', db.String(5))
    Medical_Condition = db.Column('Medical Condition', db.String(100))
    medication = db.Column(db.String(50))
    Test_Result = db.Column('Test Result', db.String(20))
    lat = db.Column(db.Float)
    lon = db.Column(db.Float)

    emergencies = db.relationship(
        'Emergency',
        backref='patient',
        lazy=True
    )


class Emergency(db.Model):
    __tablename__ = 'emergencies'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    route = db.Column(db.Text)
    qos_level = db.Column(db.Integer)
    route_index = db.Column(db.Integer, default=0)
    # State machine
    status = db.Column(
        db.String(20),
        default='PENDING'   # PENDING | ASSIGNED | RESOLVED
    )

    # Dispatch ownership
    assigned_ambulance_id = db.Column(db.String(50), nullable=True)

    # Diagnosis ownership
    assigned_hospital_id = db.Column(db.String(50), nullable=True)

    # ML fields
    predicted_conditions = db.Column(db.Text)
    confidence_scores = db.Column(db.Text)
    ml_recommendation = db.Column(db.Text)
    delivery_mode = db.Column(db.String(20))  # UNICAST / MULTICAST
    delivery_reason = db.Column(db.String(200))  # why chosen
    transport = db.Column(db.String(50))  # 5G / ATSC

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)

    # ---------- Helper Methods ----------

    def get_predictions(self):
        """Return predicted conditions and confidence scores"""
        try:
            return (
                json.loads(self.predicted_conditions or '[]'),
                json.loads(self.confidence_scores or '[]')
            )
        except Exception:
            return [], []

    def get_recommendations(self):
        """Return ML recommendations as list"""
        if self.ml_recommendation:
            return self.ml_recommendation.split('\n')
        return []


class NetworkSlice(db.Model):
    __tablename__ = 'network_slices'

    id = db.Column(db.Integer, primary_key=True)
    slice_id = db.Column(db.String(50), unique=True, nullable=False)
    slice_type = db.Column(db.String(20), default='emergency')
    priority = db.Column(db.Integer, default=1)
    allocated_bandwidth = db.Column(db.Float)
    allocated_latency = db.Column(db.Float)
    status = db.Column(db.String(20), default='active')

    emergency_id = db.Column(db.Integer, db.ForeignKey('emergencies.id'))

    expires_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Ambulance(db.Model):
    __tablename__ = 'ambulances'

    id = db.Column(db.String(50), primary_key=True)
    lat = db.Column(db.Float)
    lon = db.Column(db.Float)
    status = db.Column(db.String(20), default="AVAILABLE")


class Hospital(db.Model):
    __tablename__ = 'hospitals'

    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100))
    lat = db.Column(db.Float)
    lon = db.Column(db.Float)