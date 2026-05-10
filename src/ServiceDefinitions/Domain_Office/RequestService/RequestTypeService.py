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

from ...BaseService import BaseService, ServiceContext, BaseCreateProtocol
from ....DBDefinitions import RequestTypeModel, DigitalFormModel

class RequestCreateProtocol(BaseCreateProtocol):
    request_type_id: uuid.UUID

    name: str
    name_en: str

    
class RequestTypeService(BaseService[IDLoader[RequestTypeModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[RequestTypeModel]:
        return ctx.loaders.RequestTypeModel


    @classmethod
    async def LoadFormDefinition(cls, ctx: ServiceContext, requesttype_id: uuid.UUID) -> dict:
        from ..DocumentService.SubmissionService import SubmissionService
        from ..DocumentService.FormService import FormService
        loader = await cls.getLoader(ctx=ctx)
        session: AsyncSession = loader.session

        form_loader = joinedload(RequestTypeModel.initial_form)

        stmt = (
            select(RequestTypeModel)
            .where(RequestTypeModel.id == requesttype_id)
            .options(
                form_loader.selectinload(DigitalFormModel.fields),
                form_loader.selectinload(DigitalFormModel.sections),
            )
        )

        data: RequestTypeModel = await session.execute(stmt).scalar_one()
        formdata: DigitalFormModel = data.initial_form

        result = await FormService.DecodeFormDefinition(ctx, form=formdata)
        return result
