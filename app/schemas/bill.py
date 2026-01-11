from ..extensions import ma
from ..models import Bill


class BillSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Bill
        load_instance = True
        include_fk = True
