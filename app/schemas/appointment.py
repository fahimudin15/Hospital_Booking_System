from marshmallow import fields, validates, ValidationError

from ..extensions import ma
from ..models import Appointment


class AppointmentSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Appointment
        load_instance = True
        include_fk = True


class AppointmentCreateSchema(ma.Schema):
    doctor_id = fields.Integer(required=True)
    scheduled_time = fields.DateTime(required=True)
    reason = fields.String(required=False)


class AppointmentUpdateStatusSchema(ma.Schema):
    status = fields.String(required=True)

    @validates("status")
    def validate_status(self, value, **kwargs):
        allowed = {"pending", "confirmed", "cancelled", "completed"}
        if value not in allowed:
            raise ValidationError(f"Status must be one of: {', '.join(sorted(allowed))}")
