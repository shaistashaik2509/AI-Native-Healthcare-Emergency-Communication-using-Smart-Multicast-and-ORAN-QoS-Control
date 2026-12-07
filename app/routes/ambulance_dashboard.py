from flask import Blueprint, render_template

ambulance_dashboard_bp = Blueprint(
    'ambulance_dashboard',
    __name__,
    url_prefix='/ambulance'
)

@ambulance_dashboard_bp.route('/dashboard')
def dashboard():
    return render_template('ambulance/dashboard.html')
