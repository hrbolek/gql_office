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
from ....DBDefinitions import DigitalFormSectionPermissionModel

class FormSectionPermissionService(BaseService[IDLoader[DigitalFormSectionPermissionModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalFormSectionPermissionModel]:
        return ctx.loaders.DigitalFormSectionPermissionModel

    @classmethod
    async def SectionPermissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> typing.List(DigitalFormSectionPermissionModel):
        # loader = ctx.loaders.DigitalFormSectionPermissionModel
        # TODO special select statement to get all info in one sql hit
        loader = await cls.getLoader(ctx=ctx)
        db_rows = await loader.filter_by(form_section_id=id)
        role_types = list(
            row for row in db_rows 
            if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        )
        return role_types


    @classmethod
    async def Permissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> set(uuid.UUID):
        loader = await cls.getLoader(ctx=ctx)
        db_rows = await loader.filter_by(form_section_id=id)
        role_type_ids = set(
            row.role_type_id for row in db_rows 
            if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        )

        if role_type_ids:
            return role_type_ids

        return await cls.FormPermissions(
            ctx=ctx,
            id=id,
            state_id=state_id,
            operation_id=operation_id
        )

    @classmethod
    async def FormPermissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> set(uuid.UUID):
        FormSectionService = ctx.Services.FormSectionService
        section_db_row = await FormSectionService.ReadById(ctx, id=id)
        if section_db_row is None:
            raise ServiceExceptionWithCode(
                msg=f"Form section id={id} not found",
                code="7c9aad12-d9c4-4518-bdf9-18bcfc82800b"
            )
        
        section_id = section_db_row.section_id
        if section_id is not None:
            result = await cls.Permissions(
                ctx=ctx,
                id=section_id,
                state_id=state_id,
                operation_id=operation_id
            )
        else:
            form_id = section_db_row.form_id

            FormPermissionService = ctx.Services.FormPermissionService
            result = await FormPermissionService.Permissions(
                ctx=ctx,
                id=form_id,
                state_id=state_id,
                operation_id=operation_id
            )
        return result