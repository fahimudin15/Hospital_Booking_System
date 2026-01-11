from datetime import datetime
from enum import Enum

from ..extensions import db


class AppointmentStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False, index=True)
    scheduled_time = db.Column(db.DateTime, nullable=False, index=True)
    status = db.Column(
        db.Enum(AppointmentStatus),
        default=AppointmentStatus.PENDING,
        nullable=False,
        index=True,
    )
    reason = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    patient = db.relationship("Patient", back_populates="appointments")
    doctor = db.relationship("Doctor", back_populates="appointments")
    medical_records = db.relationship("MedicalRecord", back_populates="appointment")
    bills = db.relationship("Bill", back_populates="appointment")

    __table_args__ = (
        db.UniqueConstraint(
            "doctor_id", "scheduled_time", name="uq_doctor_time_no_double_booking"
        ),
    )
