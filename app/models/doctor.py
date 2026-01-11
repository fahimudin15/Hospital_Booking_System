from datetime import datetime

from ..extensions import db


class Doctor(db.Model):
    __tablename__ = "doctors"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    specialty = db.Column(db.String(100), index=True, nullable=False)
    bio = db.Column(db.Text, nullable=True)

    # Simple availability representation (e.g. "Mon-Fri 09:00-17:00"),
    # more advanced scheduling can use a separate table.
    availability = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", back_populates="doctor")
    appointments = db.relationship("Appointment", back_populates="doctor")
    medical_records = db.relationship("MedicalRecord", back_populates="doctor")
    bills = db.relationship("Bill", back_populates="doctor")
