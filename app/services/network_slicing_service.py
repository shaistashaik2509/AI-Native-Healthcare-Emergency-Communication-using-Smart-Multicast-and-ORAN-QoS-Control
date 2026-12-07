from datetime import datetime, timedelta
import uuid
from enum import Enum
from app.models import NetworkSlice
from app.extensions import db, login_manager, socketio, migrate
from flask import Blueprint, jsonify

network_slice_bp = Blueprint('network_slice', __name__)

class SliceType(Enum):
    EMERGENCY = "emergency"
    ROUTINE = "routine"

class NetworkSlicingService:
    def __init__(self, simulate=True):
        self.simulate = simulate
    def allocate_emergency_slice(self, emergency_id):
        """Create high-priority network slice for emergency"""
        try:
            slice_id = f"emergency-{uuid.uuid4().hex[:8]}"
            new_slice = NetworkSlice(
                slice_id=slice_id,
                slice_type=SliceType.EMERGENCY.value,
                priority=1,  # Highest priority
                allocated_bandwidth=100,  # Mbps
                allocated_latency=5.0,    # ms
                status='active',
                emergency_id=emergency_id,
                expires_at=datetime.utcnow() + timedelta(minutes=60)
            )
            db.session.add(new_slice)
            db.session.commit()
            return {'status': 'success', 'slice_id': slice_id}
        except Exception as e:
            db.session.rollback()
            return {'status': 'error', 'message': str(e)}
