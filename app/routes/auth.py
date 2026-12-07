from flask import Blueprint, render_template, request, redirect, flash
from flask_login import login_user
from app.models import Patient

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']  # patient id

        patient = Patient.query.filter_by(Name=username).first()

        if patient and str(patient.id) == password:
            login_user(patient)
            return redirect('/patient/dashboard')

        flash("Invalid username or password")

    return render_template('auth/login.html')
