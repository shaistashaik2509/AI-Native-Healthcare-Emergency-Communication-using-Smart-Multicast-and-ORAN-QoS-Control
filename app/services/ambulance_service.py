from app.models import Ambulance, Emergency
from app.extensions import db
from app.services.route_optimization_service import RouteOptimizationService

class AmbulanceService:
    def __init__(self):
        self.router = RouteOptimizationService()

    def assign_ambulance(self, emergency: Emergency):
        ambulances = Ambulance.query.filter_by(status='available').all()
        if not ambulances:
            return None

        best_choice = None
        best_time = float('inf')

        for amb in ambulances:
            route = self.router.compute_best_route(amb, emergency)
            if route['estimated_time_min'] < best_time:
                best_time = route['estimated_time_min']
                best_choice = (amb, route)

        ambulance, route_info = best_choice
        ambulance.status = 'assigned'
        ambulance.assigned_emergency_id = emergency.id
        db.session.commit()

        return {
            "ambulance_id": ambulance.id,
            "route": route_info
        }
