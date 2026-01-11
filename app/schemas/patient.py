from marshmallow import fields

from ..extensions import ma
from ..models import Patient


class PatientSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Patient
        load_instance = True
        include_fk = True


class PatientCreateSchema(ma.Schema):
    date_of_birth = fields.Date(required=False)
    gender = fields.String(required=False)
    address = fields.String(required=False)
    phone = fields.String(required=False)
    emergency_contact = fields.String(required=False)


class PatientUpdateSchema(PatientCreateSchema):
    pass
