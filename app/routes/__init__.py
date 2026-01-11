from flask import Flask

from .auth import auth_bp
from .patients import patients_bp
from .doctors import doctors_bp
from .appointments import appointments_bp
from .medical_records import medical_records_bp
from .billing import billing_bp


def register_blueprints(app: Flask):
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(patients_bp, url_prefix="/api/patients")
    app.register_blueprint(doctors_bp, url_prefix="/api/doctors")
    app.register_blueprint(appointments_bp, url_prefix="/api/appointments")
    app.register_blueprint(medical_records_bp, url_prefix="/api/medical-records")
    app.register_blueprint(billing_bp, url_prefix="/api/billing")
