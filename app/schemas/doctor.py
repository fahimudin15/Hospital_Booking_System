from marshmallow import fields

from ..extensions import ma
from ..models import Doctor


class DoctorSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Doctor
        load_instance = True
        include_fk = True


class DoctorCreateSchema(ma.Schema):
    specialty = fields.String(required=True)
    bio = fields.String(required=False)
    availability = fields.String(required=False)


class DoctorUpdateSchema(DoctorCreateSchema):
    pass
