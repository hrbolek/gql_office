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
from ....DBDefinitions import EventFacilityReservationModel

class EventFacilityReservationService(BaseService[IDLoader[EventFacilityReservationModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[EventFacilityReservationModel]:
        return ctx.loaders.EventFacilityReservationModel
    

    @classmethod
    async def GetFacilityReservations(cls, ctx: ServiceContext, event):
        loader = await cls.getLoader(ctx)

        reservations = await loader.filter_by(event_id = event.id)
        result = [reservation.facility_id for reservation in reservations]
        return result