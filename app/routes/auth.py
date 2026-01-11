from flask import Blueprint, request
from flask_jwt_extended import create_access_token

from ..extensions import db
from ..models import User, UserRole, Patient, Doctor
from ..schemas import UserRegisterSchema, UserLoginSchema, UserSchema
from ..utils.responses import success_response, error_response


auth_bp = Blueprint("auth", __name__)

register_schema = UserRegisterSchema()
login_schema = UserLoginSchema()
user_schema = UserSchema()


@auth_bp.post("/register")
def register():
    data = register_schema.load(request.get_json() or {})

    if User.query.filter_by(email=data["email"]).first():
        return error_response("Email already registered", 400)

    user = User(
        email=data["email"],
        full_name=data["full_name"],
        role=UserRole(data["role"]),
    )
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()

    if user.role == UserRole.PATIENT:
        patient = Patient(user_id=user.id)
        db.session.add(patient)
    elif user.role == UserRole.DOCTOR:
        doctor = Doctor(user_id=user.id, specialty="general")
        db.session.add(doctor)

    db.session.commit()

    return success_response(user_schema.dump(user), "User registered", 201)


@auth_bp.post("/login")
def login():
    data = login_schema.load(request.get_json() or {})

    user = User.query.filter_by(email=data["email"]).first()
    if not user or not user.check_password(data["password"]):
        return error_response("Invalid credentials", 401)

    additional_claims = {"role": user.role.value}
    access_token = create_access_token(identity=user.id, additional_claims=additional_claims)

    return success_response({"access_token": access_token}, "Logged in", 200)
