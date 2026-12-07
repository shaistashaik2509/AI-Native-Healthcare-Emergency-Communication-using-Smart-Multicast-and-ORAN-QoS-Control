# AI-Native Healthcare Emergency Communication using Smart Multicast and O-RAN QoS Control
![Project poster](SHAISTA_CAPSTONE_POSTER.jpg)
An intelligent emergency communication system that speeds up healthcare response by building AI decision-making directly into the communication workflow, following the principles of AI-native networking.

> Major project (B.Tech 2022–2026), Department of ECE, SRM University AP, supervised by Dr. V. Udaya Sankar. Presented at the 2nd Edition of the ECE Open House.

## Overview

Emergency healthcare depends on fast, reliable communication, but existing systems often suffer from delays and poor coordination. This project combines machine learning, adaptive multicast/unicast delivery and QoS prioritisation in a single platform that connects patients, doctors and ambulances in real time.

## Key Features

- **ML-based emergency detection.** Analyses patient health data to detect potential emergencies.
- **Smart delivery mode selection.** A second ML model chooses between **unicast** and **multicast** for each alert, based on the number of responders, emergency severity, network congestion and distance.
- **ATSC 3.0-style multicast.** One-to-many delivery of alerts to many receivers at once.
- **O-RAN–inspired QoS control.** Rule-based Quality of Service prioritisation so critical information is transmitted reliably.
- **Optimised ambulance routing.** Route optimisation on real street networks to reduce response time.
- **Role-based dashboards.** Separate dashboards for patients, doctors and ambulances, with real-time updates.
- **Centralised database.** Shared data store for coordination across all roles.

## Results

- Multicast achieved better spectral efficiency and lower latency than unicast for multi-responder alerts.
- AI-based delivery decisions reduced latency compared with fixed threshold methods.
- Overall: faster communication, better coordination and improved scalability in emergency scenarios.

## Tech Stack

- **Backend:** Python, Flask, Flask-SocketIO, Flask-Login, SQLAlchemy, Flask-Migrate (Alembic)
- **Machine learning:** scikit-learn (Random Forest), PyTorch, ONNX Runtime, pandas, NumPy
- **Database / cache:** MySQL, Redis
- **Frontend:** HTML, CSS, JavaScript, Bootstrap, Socket.IO
- **Deployment:** Docker, Docker Compose, Ansible playbooks, Gunicorn

## Project Structure

```
app/            Flask application (routes, services, models, auth)
ml_models/      ML models for health prediction and delivery mode selection
kpi_analysis/   Latency model and KPI analysis
results/        Scripts for result plots (e.g. spectral efficiency)
migrations/     Database migrations
templates/      HTML templates for each dashboard
playbooks/      Ansible deployment playbooks
```

## Getting Started

```bash
git clone https://github.com/shaistashaik2509/AI-Native-Healthcare-Emergency-Communication-using-Smart-Multicast-and-ORAN-QoS-Control.git
cd AI-Native-Healthcare-Emergency-Communication-using-Smart-Multicast-and-ORAN-QoS-Control

python -m venv venv
venv\Scripts\activate          # Windows  (use: source venv/bin/activate on Linux/Mac)
pip install -r requirements.txt

copy .env.example .env         # then fill in your own database settings
flask db upgrade
python run.py
```

Or start everything with Docker:

```bash
docker-compose up
```

## Author

**Shaik Shaista Zabeen**, Department of ECE, SRM University AP
Supervisor: Dr. V. Udaya Sankar

## References

Key references include ITU-T Y.3172 (ML in future networks), the ITU Focus Group on AI-Native Networks, the ATSC A/300 (ATSC 3.0) standard, and OSMnx for street-network routing.
