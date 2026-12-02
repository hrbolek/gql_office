import datetime
from typing import List, Optional
from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    select,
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

class DigitalFormModel(BaseModel):
    __tablename__ = "digital_forms"
    

    name: Mapped[Optional[str]] = mapped_column(String, default=None, nullable=True)
    name_en: Mapped[Optional[str]] = mapped_column(String, default=None, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(String, default=None, nullable=True)
    
    state_id: Mapped[Optional[IDType]] = UUIDFKey(ForeignKey("states.id"), default=None, nullable=True)

    parent_id: Mapped[Optional[IDType]] = mapped_column(ForeignKey("digital_forms.id"), default=None, nullable=True, comment="Document parent id")
    type_id: Mapped[Optional[IDType]] = mapped_column(ForeignKey("document_types.id"), default=None, nullable=True)
    # Relationship to a DocumentType model. Adjust foreign key target as needed.
    type_ = relationship(
        "DocumentTypeModel",
        primaryjoin="DigitalFormModel.type_id==DocumentTypeModel.id",
        uselist=False,
        viewonly=True
    )

    sections = relationship(
        "DigitalFormSectionModel",
        primaryjoin="DigitalFormModel.id==DigitalFormSectionModel.form_id",
        # back_populates="form",
        uselist=True,
        init=True,
        cascade="save-update",
    )
    
    submissions = relationship(
        "DigitalSubmissionModel",
        primaryjoin="DigitalFormModel.id==DigitalSubmissionModel.form_id",
        uselist=True,
        init=True,
        # back_populates="form",
        # cascade="all, delete-orphan",
        # lazy="select"
    )

    fields = relationship(
        "DigitalFormFieldModel",
        primaryjoin="DigitalFormModel.id==DigitalFormFieldModel.form_id",
        uselist=True,
        init=True,
    )

    permissions = relationship(
        "DigitalFormPermissionModel",
        back_populates="form",
        uselist=True,
        init=True,
        cascade="save-update"
    )
    
async def load_form_structure(session, form_id):
    from .DigitalFormSectionModel import DigitalFormSectionModel as FormSec
    from .DigitalFormFieldModel import DigitalFormFieldModel as FormField
    sec_stmt = select(FormSec).where(FormSec.form_id == form_id)
    fld_stmt = select(FormField).where(FormField.form_id == form_id)

    sec_res = await session.execute(sec_stmt)
    fld_res = await session.execute(fld_stmt)

    form_sections = list(sec_res.scalars())
    form_fields = list(fld_res.scalars())
    return form_sections, form_fields