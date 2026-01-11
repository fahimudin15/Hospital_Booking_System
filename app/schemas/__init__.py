from .user import UserSchema, UserLoginSchema, UserRegisterSchema
from .patient import PatientSchema, PatientCreateSchema, PatientUpdateSchema
from .doctor import DoctorSchema, DoctorCreateSchema, DoctorUpdateSchema
from .appointment import (
    AppointmentSchema,
    AppointmentCreateSchema,
    AppointmentUpdateStatusSchema,
)
from .medical_record import (
    MedicalRecordSchema,
    MedicalRecordCreateSchema,
)
from .bill import BillSchema

__all__ = [
    "UserSchema",
    "UserLoginSchema",
    "UserRegisterSchema",
    "PatientSchema",
    "PatientCreateSchema",
    "PatientUpdateSchema",
    "DoctorSchema",
    "DoctorCreateSchema",
    "DoctorUpdateSchema",
    "AppointmentSchema",
    "AppointmentCreateSchema",
    "AppointmentUpdateStatusSchema",
    "MedicalRecordSchema",
    "MedicalRecordCreateSchema",
    "BillSchema",
]
