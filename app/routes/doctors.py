from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Doctor, UserRole, User
from ..schemas import DoctorSchema, DoctorCreateSchema, DoctorUpdateSchema
from ..utils.auth import role_required
from ..utils.pagination import paginate_query
from ..utils.responses import success_response


doctors_bp = Blueprint("doctors", __name__)

doctor_schema = DoctorSchema()

doctor_create_schema = DoctorCreateSchema()

doctor_update_schema = DoctorUpdateSchema()


@doctors_bp.post("")
@jwt_required()
@role_required(UserRole.ADMIN.value)
def create_doctor():
    data = doctor_create_schema.load(request.get_json() or {})
    user_id = request.args.get("user_id", type=int)
    if not user_id:
        return {"success": False, "message": "user_id query param is required"}, 400

    user = User.query.get_or_404(user_id)

    doctor = Doctor(user_id=user.id, **data)
    db.session.add(doctor)
    db.session.commit()

    return success_response(doctor_schema.dump(doctor), "Doctor created", 201)


@doctors_bp.get("")
@jwt_required()
def list_doctors():
    specialty = request.args.get("specialty")
    query = Doctor.query
    if specialty:
        query = query.filter(Doctor.specialty.ilike(f"%{specialty}%"))

    data = paginate_query(query, doctor_schema)
    return success_response(data)


@doctors_bp.get("/<int:doctor_id>")
@jwt_required()
def get_doctor(doctor_id: int):
    doctor = Doctor.query.get_or_404(doctor_id)
    return success_response(doctor_schema.dump(doctor))


@doctors_bp.patch("/<int:doctor_id>")
@jwt_required()
@role_required(UserRole.ADMIN.value)
def update_doctor(doctor_id: int):
    doctor = Doctor.query.get_or_404(doctor_id)
    data = doctor_update_schema.load(request.get_json() or {}, partial=True)

    for key, value in data.items():
        setattr(doctor, key, value)

    db.session.commit()
    return success_response(doctor_schema.dump(doctor), "Doctor updated")
