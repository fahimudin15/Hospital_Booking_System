from marshmallow import fields, validates, ValidationError

from ..extensions import ma
from ..models import User, UserRole


class UserSchema(ma.SQLAlchemyAutoSchema):
    role = fields.String()

    class Meta:
        model = User
        load_instance = True
        include_fk = True
        exclude = ("password_hash",)


class UserRegisterSchema(ma.Schema):
    email = fields.Email(required=True)
    full_name = fields.String(required=True)
    password = fields.String(required=True, load_only=True)
    role = fields.String(required=True)

    @validates("role")
    def validate_role(self, value, **kwargs):
        valid_roles = {r.value for r in UserRole}
        if value not in valid_roles:
            raise ValidationError(f"Role must be one of: {', '.join(valid_roles)}")


class UserLoginSchema(ma.Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)
