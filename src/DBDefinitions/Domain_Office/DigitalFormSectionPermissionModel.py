import datetime
from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import relationship

from src.DBDefinitions.BaseModel import BaseModel, UUIDColumn, UUIDFKey, IDType
###########################################################################################################################
#
# zde definujte sve SQLAlchemy modely
# je-li treba, muzete definovat modely obsahujici jen id polozku, na ktere se budete odkazovat
#
###########################################################################################################################

class DigitalFormSectionPermissionModel(BaseModel):
    __tablename__ = "digital_form_section_permissions"


    form_section_id: Mapped[IDType] = mapped_column(ForeignKey("digital_form_sections.id", ondelete="CASCADE"), default=None, nullable=True)
    state_id: Mapped[IDType] = UUIDFKey(ForeignKey("states.id"), default=None, nullable=True)
    role_type_id: Mapped[IDType] = UUIDFKey(ForeignKey("role_types.id"), default=None, nullable=True)
    operation_id: Mapped[IDType] = UUIDFKey(ForeignKey("operations.id"), default=None, nullable=True)

    form_section = relationship(
        "DigitalFormSectionModel",
        back_populates="permissions"
        # uselist=False,
        # init=False
    )