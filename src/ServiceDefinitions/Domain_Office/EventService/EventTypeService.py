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
from ....DBDefinitions import EventTypeModel

class EventTypeService(BaseService[IDLoader[EventTypeModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[EventTypeModel]:
        return ctx.loaders.EventTypeModel
    
