from flask import Blueprint, request, abort
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Patient, UserRole, User
from ..schemas import PatientSchema, PatientCreateSchema, PatientUpdateSchema
from ..utils.auth import role_required, current_user_info
from ..utils.pagination import paginate_query
from ..utils.responses import success_response, error_response


patients_bp = Blueprint("patients", __name__)

patient_schema = PatientSchema()
patient_list_schema = PatientSchema(many=True)
patient_create_schema = PatientCreateSchema()
patient_update_schema = PatientUpdateSchema()


@patients_bp.post("")
@jwt_required()
@role_required(UserRole.ADMIN.value, UserRole.PATIENT.value)
def create_patient_profile():
    current = current_user_info()
    user = User.query.get_or_404(current["user_id"])

    if user.role == UserRole.PATIENT and user.patient is not None:
        return error_response("Patient profile already exists", 400)

    data = patient_create_schema.load(request.get_json() or {})

    patient = Patient(user_id=user.id, **data)
    db.session.add(patient)
    db.session.commit()

    return success_response(patient_schema.dump(patient), "Patient profile created", 201)


@patients_bp.get("/me")
@jwt_required()
@role_required(UserRole.PATIENT.value)
def get_my_patient_profile():
    current = current_user_info()
    user = User.query.get_or_404(current["user_id"])
    if not user.patient:
        abort(404, description="Patient profile not found")
    return success_response(patient_schema.dump(user.patient))


@patients_bp.get("")
@jwt_required()
@role_required(UserRole.ADMIN.value, UserRole.DOCTOR.value)
def list_patients():
    query = Patient.query
    data = paginate_query(query, patient_schema)
    return success_response(data)


@patients_bp.get("/<int:patient_id>")
@jwt_required()
@role_required(UserRole.ADMIN.value, UserRole.DOCTOR.value, UserRole.PATIENT.value)
def get_patient(patient_id: int):
    patient = Patient.query.get_or_404(patient_id)
    current = current_user_info()

    if current["role"] == UserRole.PATIENT.value and patient.user_id != current["user_id"]:
        abort(403, description="Cannot access other patients")

    return success_response(patient_schema.dump(patient))


@patients_bp.patch("/<int:patient_id>")
@jwt_required()
@role_required(UserRole.ADMIN.value, UserRole.PATIENT.value)
def update_patient(patient_id: int):
    patient = Patient.query.get_or_404(patient_id)
    current = current_user_info()

    if current["role"] == UserRole.PATIENT.value and patient.user_id != current["user_id"]:
        abort(403, description="Cannot modify other patients")

    data = patient_update_schema.load(request.get_json() or {}, partial=True)

    for key, value in data.items():
        setattr(patient, key, value)

    db.session.commit()
    return success_response(patient_schema.dump(patient), "Patient updated")
