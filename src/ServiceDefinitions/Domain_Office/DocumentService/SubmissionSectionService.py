import typing
import uuid
from uoishelpers.dataloaders.IDLoader import IDLoader

from ...BaseService import (
    ServiceContext, 
    BaseService, 
    BaseCreateProtocol, 
    TreeCreateProtocol,
    BaseUpdateProtocol, 
    BaseDeleteProtocol
)
from ....DBDefinitions import DigitalSubmissionSectionModel
from .SubmissionFieldService import SubmissionFieldCreateProtocol
class SubmissionSectionCreateProtocol(BaseCreateProtocol):
    submission_id: uuid.UUID
    form_section_id: uuid.UUID
    section_id: uuid.UUID

    path: str
    state_id: uuid.UUID
    rbacobject_id: uuid.UUID
    createdby_id: uuid.UUID

    index: int
    id: uuid.UUID
    
    sections: list[typing.Self]
    fields: list[SubmissionFieldCreateProtocol]



class SubmissionSectionService(BaseService[IDLoader[DigitalSubmissionSectionModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalSubmissionSectionModel]:
        return ctx.loaders.DigitalSubmissionSectionModel
    
