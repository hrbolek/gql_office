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
from ....DBDefinitions import DigitalSubmissionFieldModel


class SubmissionFieldCreateProtocol(BaseCreateProtocol):

    field_id: uuid.UUID
    section_id: uuid.UUID
    submission_id: uuid.UUID
    value: str
    state_id: uuid.UUID
    

class SubmissionFieldService(BaseService[IDLoader[DigitalSubmissionFieldModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[DigitalSubmissionFieldModel]:
        return ctx.loaders.DigitalSubmissionSectionModel
    
