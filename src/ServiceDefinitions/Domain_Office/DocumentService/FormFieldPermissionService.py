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
    ServiceExceptionWithCode,
    BaseService, 
    BaseCreateProtocol, 
    TreeCreateProtocol,
    BaseUpdateProtocol, 
    BaseDeleteProtocol
)
from ....DBDefinitions import DigitalFormFieldPermissionModel, DigitalFormFieldModel, DigitalFormSectionModel, DigitalFormModel

class FormFieldPermissionService(BaseService[IDLoader[DigitalFormFieldPermissionModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalFormFieldPermissionModel]:
        return ctx.loaders.DigitalFormFieldPermissionModel
    
    @classmethod
    async def Permissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> set(uuid.UUID):
        loader = await cls.getLoader(ctx=ctx)

        stmt = (
            select(DigitalFormFieldPermissionModel)
            .where(
                DigitalFormFieldPermissionModel.form_field_id == id,
            )
            .options(
                selectinload(DigitalFormFieldPermissionModel.form_field)
                .joinedload(DigitalFormFieldModel.form_section)
                .selectinload(DigitalFormSectionModel.permissions),

                selectinload(DigitalFormFieldPermissionModel.form_field)
                .joinedload(DigitalFormFieldModel.form)
                .selectinload(DigitalFormModel.permissions),
            )
        )

        # db_rows = await loader.filter_by(form_field_id=id)
        db_rows = await loader.execute_select(stmt)
        role_type_ids = set(
            row.role_type_id for row in db_rows 
            if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        )
        if role_type_ids:
            return role_type_ids
        
        return await cls.SectionPermissions(
            ctx=ctx,
            id=id,
            state_id=state_id,
            operation_id=operation_id
        )

    @classmethod
    async def SectionPermissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> set(uuid.UUID):
        FormFieldService = ctx.Services.FormFieldService
        field_db_row = await FormFieldService.ReadById(
            ctx=ctx,
            id=id
        )
        if field_db_row is None:
            raise ServiceExceptionWithCode(
                msg=f"Form field {id} not found",
                code="5bdffbda-354d-45ea-aa1b-5dabcc90741f"
            )
        
        form_section_id = field_db_row.form_section_id
        if form_section_id is None:
            return set()
        
        FormSectionPermissionService = ctx.Services.FormSectionPermissionService
        result = await FormSectionPermissionService.Permissions(
            ctx=ctx,
            id=form_section_id,
            state_id=state_id,
            operation_id=operation_id
        )
        return result                
