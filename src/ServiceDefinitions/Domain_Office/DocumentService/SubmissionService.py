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
from ....DBDefinitions import (
    DigitalSubmissionModel, 
    DigitalSubmissionSectionModel,
    DigitalSubmissionFieldModel,
    RequestModel
)
from .SubmissionSectionService import SubmissionSectionCreateProtocol, SubmissionSectionService
class SubmissionCreateProtocol(BaseCreateProtocol):
    form_id: uuid.UUID
    parent_id: uuid.UUID
    id: uuid.UUID

    name: str
    name_en: str

    sections: list[SubmissionSectionCreateProtocol]

class SubmissionService(BaseService[IDLoader[DigitalSubmissionModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalSubmissionModel]:
        return ctx.loaders.DigitalSubmissionModel
    
    @classmethod
    async def Model(cls, ctx, sections: list[SubmissionSectionCreateProtocol], **attributes) -> typing.Any:
        model: DigitalSubmissionModel = BaseService.Model(**attributes)
        model.sections = [
            SubmissionSectionService.Model(**section) for section in sections
        ]
        return model

    @classmethod
    async def FindRequest(cls, ctx: ServiceContext, submission_id: uuid.UUID) -> typing.Optional[RequestModel]:
        request_loader = ctx.loaders.RequestModel

        request_rows = await request_loader.filter_by(active_submission_id=submission_id)
        request_rows = list(request_rows)
        if request_rows:
            request_row = request_rows[0]
            return request_row
        
        history_loader = ctx.loaders.HistoryModel
        
        history_rows = history_loader.filter_by(submission_id=submission_id)
        history_rows = list(history_rows)
        if history_rows:
            history_row = history_rows[0]
            return history_row
        return None        

    
    @classmethod
    async def Create(cls, ctx: ServiceContext, submission: SubmissionCreateProtocol) -> typing.Optional[DigitalSubmissionModel]:
        # from .
        assert dataclasses.is_dataclass(submission), f"{submission} must be dataclass"
        
        d = dataclasses.asdict(submission)
        d["sections"] = []
        d["fields"] = []


        await cls.LoadSubmissionDefinition(ctx, submission=submission)


        model: DigitalSubmissionModel = cls.Model(**d)
        
        if model.id is None:
            model.id = uuid.uuid4()

        result = await BaseService.Create(
            ctx=ctx, 
            entity=model
        )
        return result
    
    @classmethod
    async def LoadSubmissionDefinition(cls, ctx: ServiceContext, submission: BaseUpdateProtocol) -> dict:
        loader = await cls.getLoader(ctx=ctx)
        session: AsyncSession = loader.session

        stmt = (
            select(DigitalSubmissionModel)
            .where(DigitalSubmissionModel.id == submission.id)
            .options(        
                selectinload(DigitalSubmissionModel.sections),
                selectinload(DigitalSubmissionModel.fields),
            )
        )
        
        data: DigitalSubmissionModel = await session.execute(stmt).scalar_one()

        section_map = {
            section.id: {
                "section": dataclasses.asdict(section),
                "sections": [],
                "fields": []
            }
            for section in data.sections
        }

        for section in section_map.values():
            parent_id = section["section"]["section_id"]
            if parent_id is None:
                continue
            section_map[parent_id]["sections"].append(
                section
            )

        field_map = {
            field.id: {
                "field": dataclasses.asdict(field),
                "name": field.name,
                "section": section_map[field.section_id]
            }
            for field in data.fields
        }

        for field in field_map.values():
            section_id = field["field"]["section_id"]
            section_map[section_id]["fields"].append(field)


        return {
            **dataclasses.asdict(data),
            "sections": list(section_map.values())
        }    
        pass

    @classmethod
    async def Create(cls, ctx: ServiceContext, submission) -> DigitalSubmissionModel:
        
        entity = DigitalSubmissionModel()
        result = await BaseService.Create(ctx, entity=entity)
        return result
        