from flask import Blueprint, request, abort
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Bill, Appointment, Patient, Doctor, UserRole
from ..schemas import BillSchema
from ..utils.auth import role_required, current_user_info
from ..utils.pagination import paginate_query
from ..utils.responses import success_response


billing_bp = Blueprint("billing", __name__)

bill_schema = BillSchema()


@billing_bp.post("")
@jwt_required()
@role_required(UserRole.ADMIN.value)
def create_bill():
    data = request.get_json() or {}
    appointment_id = data.get("appointment_id")
    amount = data.get("amount")
    if not appointment_id or amount is None:
        abort(400, description="appointment_id and amount are required")

    appointment = Appointment.query.get_or_404(appointment_id)

    if appointment.bills:
        abort(400, description="Bill already exists for this appointment")

    patient = appointment.patient
    doctor = appointment.doctor

    bill = Bill(
        appointment_id=appointment.id,
        patient_id=patient.id,
        doctor_id=doctor.id,
        amount=amount,
    )
    db.session.add(bill)
    db.session.commit()

    return success_response(bill_schema.dump(bill), "Bill created", 201)


@billing_bp.get("")
@jwt_required()
def list_bills():
    current = current_user_info()
    role = current["role"]

    if role == UserRole.PATIENT.value:
        patient = Patient.query.filter_by(user_id=current["user_id"]).first_or_404()
        query = Bill.query.filter_by(patient_id=patient.id)
    elif role == UserRole.DOCTOR.value:
        doctor = Doctor.query.filter_by(user_id=current["user_id"]).first_or_404()
        query = Bill.query.filter_by(doctor_id=doctor.id)
    elif role == UserRole.ADMIN.value:
        query = Bill.query
    else:
        abort(403, description="Unsupported role")

    data = paginate_query(query.order_by(Bill.created_at.desc()), bill_schema)
    return success_response(data)


@billing_bp.patch("/<int:bill_id>/pay")
@jwt_required()
@role_required(UserRole.ADMIN.value)
def mark_paid(bill_id: int):
    bill = Bill.query.get_or_404(bill_id)
    bill.is_paid = True
    db.session.commit()
    return success_response(bill_schema.dump(bill), "Bill marked as paid")
