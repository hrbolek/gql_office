import typing
import uuid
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
from ....DBDefinitions import EventModel

class EventService(BaseService[IDLoader[EventModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[EventModel]:
        return ctx.loaders.EventModel
    
    @classmethod
    async def EnsureInvitations(cls, ctx: ServiceContext, event) -> typing.Optional[EventModel]:
        EventInvitationService = ctx.Services.EventInvitationService

        #TODO use sql statement here to speedup loading
        loader = await cls.getLoader(ctx)
        result = await loader.load(event.id)

        if result is None:
            raise ServiceExceptionWithCode(
                msg="the event does not exists",
                code="c14fc794-47eb-4dcf-88b3-95a80a89400c",
                location="EnsureInvitations"
            )

        user_invitations = event.user_invitations
        # user_ids = [invitation.user_id for invitation in user_invitations]
        related_users = await EventInvitationService.GetInvitedUsers(
            ctx=ctx,
            entity=event
        )
        related_users_as_set = set(related_users)

        for invitation in user_invitations:
            if invitation.user_id in related_users_as_set:
                continue
            await EventInvitationService.Create(
                ctx=ctx,
                entity=invitation
            )

        return result
        
    @classmethod
    async def EnsureReservations(cls, ctx: ServiceContext, event) -> typing.Optional[EventModel]:
        EventFacilityReservationService = ctx.Services.EventFacilityReservationService

        loader = await cls.getLoader(ctx)
        result = await loader.load(event.id)

        if result is None:
            raise ServiceExceptionWithCode(
                msg="the event does not exists",
                code="c14fc794-47eb-4dcf-88b3-95a80a89400c",
                location="EnsureReservations"
            )

        facility_ids = await EventFacilityReservationService.GetFacilityReservations(
            ctx=ctx,
            event=event
        )
        facility_ids = set(facility_ids)

        facility_reservations = event.facility_reservations
        for reservation in facility_reservations:
            if reservation.facility_id in facility_ids:
                continue
            await EventFacilityReservationService.Create(
                ctx=ctx,
                entity=reservation
            )

        return result