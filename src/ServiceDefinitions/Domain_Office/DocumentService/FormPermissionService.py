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
from ....DBDefinitions import DigitalFormPermissionModel

class FormPermissionService(BaseService[IDLoader[DigitalFormPermissionModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalFormPermissionModel]:
        return ctx.loaders.DigitalFormPermissionModel
    
    @classmethod
    async def Permissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> set(uuid.UUID):
        loader = await cls.getLoader(ctx=ctx)

        db_rows = await loader.filter_by(form_id=id)
        role_type_ids = set(
            row.role_type_id for row in db_rows 
            if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        )
        print(f"DigitalFormGQLModel.permissions: \nform_id={id}, \nstate_id={state_id}, \noperation_id={operation_id} => \nrole_type_ids={role_type_ids}")
        return role_type_ids

    @classmethod
    async def FormPermissions(cls, ctx: ServiceContext, id: uuid.UUID, state_id: uuid.UUID, operation_id: uuid.UUID) -> typing.List[DigitalFormPermissionModel]:
        loader = await cls.getLoader(ctx=ctx)

        db_rows = await loader.filter_by(form_id=id)
        role_types = list(
            row for row in db_rows 
            if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        )
        
        return role_types

    