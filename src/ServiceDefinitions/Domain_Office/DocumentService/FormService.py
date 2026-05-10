import typing
import uuid
import dataclasses
from sqlalchemy import select
from sqlalchemy.orm import (
    Session,
    selectinload,
    joinedload,
)
from sqlalchemy.ext.asyncio import AsyncSession


from uoishelpers.dataloaders.IDLoader import IDLoader

from ...BaseService import (
    ServiceContext, 
    BaseService, 
    BaseCreateProtocol, 
    TreeCreateProtocol,
    BaseUpdateProtocol, 
    BaseDeleteProtocol
)
from ....DBDefinitions import DigitalFormModel

class FormService(BaseService[IDLoader[DigitalFormModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalFormModel]:
        return ctx.loaders.DigitalFormModel
    
    @classmethod
    async def DecodeFormDefinition(cls, ctx: ServiceContext, form: DigitalFormModel) -> dict:
        """returns dict of full definition of form from DBModel(DigitalFormModel)"""
        form_section_map = {
            section.id: {
                "section": dataclasses.asdict(section),
                "name": section.name,
                "sections": [],
                "fields": []
            } for section in form.sections
        }

        for section in form_section_map.values():
            parent_id = section["section"]["section_id"]
            if parent_id is None:
                continue
            form_section_map[parent_id]["sections"].append(
                section
            )

        form_field_map = {
            field.id: {
                "field": dataclasses.asdict(field),
                "name": field.name,
                "section": form_section_map[field.form_section_id]
            }
            for field in form.fields
        }

        for field in form_field_map.values():
            form_section_id = field["field"]["form_section_id"]
            form_section_map[form_section_id]["fields"].append(field)

        return {
            # **dataclasses.asdict(),
            "form_id": form.id,
            "section_map": form_section_map
        }