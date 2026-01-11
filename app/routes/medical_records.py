from flask import Blueprint, request, abort
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import MedicalRecord, Patient, Doctor, UserRole
from ..schemas import MedicalRecordSchema, MedicalRecordCreateSchema
from ..utils.auth import role_required, current_user_info
from ..utils.pagination import paginate_query
from ..utils.responses import success_response


medical_records_bp = Blueprint("medical_records", __name__)

record_schema = MedicalRecordSchema()
record_create_schema = MedicalRecordCreateSchema()


@medical_records_bp.post("")
@jwt_required()
@role_required(UserRole.DOCTOR.value)
def create_record():
    current = current_user_info()
    doctor = Doctor.query.filter_by(user_id=current["user_id"]).first_or_404()

    data = record_create_schema.load(request.get_json() or {})

    patient = Patient.query.get_or_404(data["patient_id"])

    record = MedicalRecord(
        patient_id=patient.id,
        doctor_id=doctor.id,
        appointment_id=data.get("appointment_id"),
        diagnosis=data["diagnosis"],
        prescriptions=data.get("prescriptions"),
        notes=data.get("notes"),
    )
    db.session.add(record)
    db.session.commit()

    return success_response(record_schema.dump(record), "Medical record created", 201)


@medical_records_bp.get("")
@jwt_required()
def list_records():
    current = current_user_info()
    role = current["role"]

    if role == UserRole.PATIENT.value:
        patient = Patient.query.filter_by(user_id=current["user_id"]).first_or_404()
        query = MedicalRecord.query.filter_by(patient_id=patient.id)
    elif role == UserRole.DOCTOR.value:
        doctor = Doctor.query.filter_by(user_id=current["user_id"]).first_or_404()
        query = MedicalRecord.query.filter_by(doctor_id=doctor.id)
    elif role == UserRole.ADMIN.value:
        query = MedicalRecord.query
    else:
        abort(403, description="Unsupported role")

    data = paginate_query(query.order_by(MedicalRecord.created_at.desc()), record_schema)
    return success_response(data)


@medical_records_bp.get("/<int:record_id>")
@jwt_required()
def get_record(record_id: int):
    record = MedicalRecord.query.get_or_404(record_id)
    current = current_user_info()

    if current["role"] == UserRole.PATIENT.value:
        patient = Patient.query.filter_by(user_id=current["user_id"]).first_or_404()
        if record.patient_id != patient.id:
            abort(403, description="Cannot access other patients' records")

    if current["role"] == UserRole.DOCTOR.value:
        doctor = Doctor.query.filter_by(user_id=current["user_id"]).first_or_404()
        if record.doctor_id != doctor.id:
            abort(403, description="Cannot access records of other doctors' patients")

    return success_response(record_schema.dump(record))
