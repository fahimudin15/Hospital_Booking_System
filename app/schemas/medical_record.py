from marshmallow import fields

from ..extensions import ma
from ..models import MedicalRecord


class MedicalRecordSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = MedicalRecord
        load_instance = True
        include_fk = True


class MedicalRecordCreateSchema(ma.Schema):
    patient_id = fields.Integer(required=True)
    appointment_id = fields.Integer(required=False, allow_none=True)
    diagnosis = fields.String(required=True)
    prescriptions = fields.String(required=False)
    notes = fields.String(required=False)
