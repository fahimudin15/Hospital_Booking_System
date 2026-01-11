from flask import Blueprint, request, abort
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Appointment, AppointmentStatus, UserRole, Patient, Doctor
from ..schemas import (
    AppointmentSchema,
    AppointmentCreateSchema,
    AppointmentUpdateStatusSchema,
)
from ..utils.auth import role_required, current_user_info
from ..utils.pagination import paginate_query
from ..utils.responses import success_response, error_response


appointments_bp = Blueprint("appointments", __name__)

appointment_schema = AppointmentSchema()
appointment_create_schema = AppointmentCreateSchema()
appointment_status_schema = AppointmentUpdateStatusSchema()


@appointments_bp.post("")
@jwt_required()
@role_required(UserRole.PATIENT.value)
def book_appointment():
    current = current_user_info()
    patient = Patient.query.filter_by(user_id=current["user_id"]).first()
    if not patient:
        abort(400, description="Patient profile not found")

    data = appointment_create_schema.load(request.get_json() or {})

    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=data["doctor_id"],
        scheduled_time=data["scheduled_time"],
        reason=data.get("reason"),
    )
    db.session.add(appointment)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return error_response("Doctor is already booked for this time", 400)

    return success_response(appointment_schema.dump(appointment), "Appointment booked", 201)


@appointments_bp.get("/me")
@jwt_required()
def my_appointments():
    current = current_user_info()
    role = current["role"]

    if role == UserRole.PATIENT.value:
        patient = Patient.query.filter_by(user_id=current["user_id"]).first_or_404()
        query = Appointment.query.filter_by(patient_id=patient.id)
    elif role == UserRole.DOCTOR.value:
        doctor = Doctor.query.filter_by(user_id=current["user_id"]).first_or_404()
        query = Appointment.query.filter_by(doctor_id=doctor.id)
    elif role == UserRole.ADMIN.value:
        query = Appointment.query
    else:
        abort(403, description="Unsupported role")

    data = paginate_query(query.order_by(Appointment.scheduled_time.desc()), appointment_schema)
    return success_response(data)


@appointments_bp.get("")
@jwt_required()
@role_required(UserRole.ADMIN.value)
def list_appointments():
    query = Appointment.query.order_by(Appointment.scheduled_time.desc())
    data = paginate_query(query, appointment_schema)
    return success_response(data)


@appointments_bp.patch("/<int:appointment_id>/status")
@jwt_required()
@role_required(UserRole.DOCTOR.value, UserRole.ADMIN.value)
def update_status(appointment_id: int):
    appointment = Appointment.query.get_or_404(appointment_id)
    data = appointment_status_schema.load(request.get_json() or {})

    appointment.status = AppointmentStatus(data["status"])
    db.session.commit()

    return success_response(appointment_schema.dump(appointment), "Status updated")


@appointments_bp.delete("/<int:appointment_id>")
@jwt_required()
@role_required(UserRole.PATIENT.value, UserRole.ADMIN.value)
def cancel_appointment(appointment_id: int):
    appointment = Appointment.query.get_or_404(appointment_id)
    current = current_user_info()

    if current["role"] == UserRole.PATIENT.value:
        patient = Patient.query.filter_by(user_id=current["user_id"]).first_or_404()
        if appointment.patient_id != patient.id:
            abort(403, description="Cannot cancel another patient's appointment")

    appointment.status = AppointmentStatus.CANCELLED
    db.session.commit()
    return success_response(appointment_schema.dump(appointment), "Appointment cancelled")
