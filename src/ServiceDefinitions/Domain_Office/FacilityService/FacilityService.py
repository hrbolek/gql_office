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
from ....DBDefinitions import FacilityModel

class FacilityService(BaseService[IDLoader[FacilityModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[FacilityModel]:
        return ctx.loaders.FacilityModel
    
