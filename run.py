"""
Main application entry point for Emergency Healthcare System
"""

import os
from datetime import datetime
from app_init import create_app
from app.extensions import socketio, db
from flask import render_template

# Create Flask application
config_name = os.environ.get('FLASK_CONFIG', 'development')
app = create_app(config_name)

# ---------------- Error Handlers ----------------

@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('errors/500.html'), 500


# ---------------- Main Entry ----------------

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'

    print(f"""
    ========================================================
    🚑 Emergency Healthcare System – Demo Mode 🚑
    ========================================================
    Timestamp: {datetime.now().isoformat()}
    Base URL:   http://localhost:{port}

    Dashboards:
      🧑 Patient:    http://localhost:{port}/patient/dashboard
      🏥 DoctorA:     http://localhost:{port}/doctor/dashboard?hospital=Hospital-A
      🚑 Ambulance1:  http://localhost:{port}/ambulance/dashboard?unit=Ambulance-1
      🏥 DoctorB:     http://localhost:{port}/doctor/dashboard?hospital=Hospital-B
      🚑 Ambulance2:  http://localhost:{port}/ambulance/dashboard?unit=Ambulance-2
        auth:http://localhost:5000/auth/login


    Mode:
      - Emergency Alerts: MULTICAST
      - Assignment Flow:  UNICAST
      - Transport: ATSC 3.0 (simulated) + 5G

    Debug Mode: {'Enabled' if debug_mode else 'Disabled'}
    ========================================================
    """)

    socketio.run(
        app,
        host='0.0.0.0',
        port=port,
        debug=debug_mode,
        use_reloader=True,
        log_output=True,
        allow_unsafe_werkzeug=True  # dev only
    )
