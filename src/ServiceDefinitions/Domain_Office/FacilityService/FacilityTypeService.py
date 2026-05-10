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
from ....DBDefinitions import FacilityTypeModel

class FacilityTypeService(BaseService[IDLoader[FacilityTypeModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[FacilityTypeModel]:
        return ctx.loaders.FacilityTypeModel
    
