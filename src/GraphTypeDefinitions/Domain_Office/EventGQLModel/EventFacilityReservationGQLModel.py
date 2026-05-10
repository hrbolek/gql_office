import asyncio
import dataclasses
import datetime
import typing
import strawberry

import strawberry.types
from uoishelpers.gqlpermissions import (
    OnlyForAuthentized,
    SimpleInsertPermission, 
    SimpleUpdatePermission, 
    SimpleDeletePermission
)    
from uoishelpers.resolvers import (
    getLoadersFromInfo, 
    createInputs2,

    InsertError, 
    Insert, 
    UpdateError, 
    Update, 
    DeleteError, 
    Delete,

    PageResolver,
    VectorResolver,
    ScalarResolver
)

from uoishelpers.gqlpermissions.LoadDataExtension import LoadDataExtension
from uoishelpers.gqlpermissions.RbacProviderExtension import RbacProviderExtension
from uoishelpers.gqlpermissions.RbacInsertProviderExtension import RbacInsertProviderExtension
from uoishelpers.gqlpermissions.UserRoleProviderExtension import UserRoleProviderExtension
from uoishelpers.gqlpermissions.UserAccessControlExtension import UserAccessControlExtension
from uoishelpers.gqlpermissions.UserAbsoluteAccessControlExtension import UserAbsoluteAccessControlExtension

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType

EventGQLModel = typing.Annotated["EventGQLModel", strawberry.lazy(".EventGQLModel")]
EventInputFilter = typing.Annotated["EventInputFilter", strawberry.lazy(".EventGQLModel")]
FacilityGQLModel = typing.Annotated["FacilityGQLModel", strawberry.lazy("..FacilityGQLModel")]
StateGQLModel = typing.Annotated["StateGQLModel", strawberry.lazy("src.GraphTypeDefinitions.Domain_UG.StateGQLModel")]

@createInputs2
class EventFacilityReservationInputFilter:
    id: IDType
    event_id: IDType
    facility_id: IDType
    state_id: IDType


@strawberry.federation.type(
    description="""Entity representing a reservation of a Facility for the Event """
)
class EventFacilityReservationGQLModel(BaseGQLModel):

    @classmethod
    def getLoader(cls, info: strawberry.types.Info):
        return getLoadersFromInfo(info).EventFacilityReservationModel
  

    event_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="""Event id""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    event: typing.Optional[EventGQLModel] = strawberry.field(
        description="event linked to this reservation",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver[EventGQLModel](fkey_field_name="event_id")
    )

    facility_id: typing.Optional[IDType] = strawberry.field(
        description="""facility id""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    facility: typing.Optional[FacilityGQLModel] = strawberry.field(
        description="facility linked to this reservation",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver[FacilityGQLModel](fkey_field_name="facility_id")
    )

    state_id: typing.Optional[IDType] = strawberry.field(
        description="""state of reservation""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    state: typing.Optional[StateGQLModel] = strawberry.field(
        description="state of this reservation",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver[StateGQLModel](fkey_field_name="state_id")
    )



@strawberry.federation.type(
    keys=["id"], description="Reservation of factility to particular event")
class EventFacilityReservationQuery:

    facility_reservation_by_id: typing.Optional[EventFacilityReservationGQLModel] = strawberry.field(
        description="Facility reservation for Event by its id",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=EventFacilityReservationGQLModel.load_with_loader
    )

    facility_reservation_page: typing.List[EventFacilityReservationGQLModel] = strawberry.field(
        description="Facility reservations for Event ",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=PageResolver[EventFacilityReservationGQLModel](whereType=EventFacilityReservationInputFilter)
    )

from uoishelpers.resolvers import InputModelMixin, TreeInputStructureMixin

@strawberry.input(description="Input definition for EventFacilityReservation create")
class EventFacilityReservationInsertGQLModel:
    facility_id: IDType = strawberry.field(description="facility")
    event_id: IDType = strawberry.field(description="event")
    state_id: IDType = strawberry.field(description="reservation state")
    id: typing.Optional[IDType] = strawberry.field(description="client generated primary key", default=None)
    createdby_id: strawberry.Private[IDType] = None
    rbacobject_id: strawberry.Private[IDType] = None

@strawberry.input(description="Input definition for EventFacilityReservation update")
class EventFacilityReservationUpdateGQLModel:
    id: IDType = strawberry.field(description="client generated primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")
    state_id: typing.Optional[IDType] = strawberry.field(description="reservation state")
    changedby_id: strawberry.Private[IDType] = None

@strawberry.input(description="Input definition for EventFacilityReservation delete")
class EventFacilityReservationDeleteGQLModel:
    id: IDType = strawberry.field(description="client generated primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")

@strawberry.federation.type(description="")
class EventFacilityReservationMutation:
    from ..FacilityGQLModel import FacilityGQLModel

    @strawberry.mutation(
        description="standard insert operation",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[InsertError, EventFacilityReservationGQLModel](
                roles=[
                    "nemovitostní administrátor",
                ]
            ),
            UserRoleProviderExtension[InsertError, EventFacilityReservationGQLModel](),
            RbacProviderExtension[InsertError, EventFacilityReservationGQLModel](),
            LoadDataExtension[InsertError, EventFacilityReservationGQLModel](
                getLoader=FacilityGQLModel.getLoader,
                primary_key_name="facility_id"
            )
        ]
    )
    async def event_facility_insert(
        self,
        info: strawberry.types.Info,
        reservation: EventFacilityReservationInsertGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        EventFacilityReservationGQLModel,
        InsertError[EventFacilityReservationGQLModel]
    ]:
        EventFacilityReservationService = info.ServiceCtx.Services.EventFacilityReservationService

        reservation.rbacobject_id = rbacobject_id

        result = await EventFacilityReservationService.ExecuteServiceMethod(
            EventFacilityReservationService.Create(
                ctx=info.ServiceCtx,
                entity=reservation
            ),
            Error=EventFacilityReservationService.CreateErrorCallback(
                ErrorClass=InsertError[EventFacilityReservationGQLModel],
                code="c3a9e4d0-447f-4c0d-b208-event-facility-insert",
                location="event_facility_insert",
                _input=reservation
            ),
            OK=EventFacilityReservationGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="standard update operation",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, EventFacilityReservationGQLModel](
                roles=[
                    "nemovitostní administrátor",
                ]
            ),
            UserRoleProviderExtension[UpdateError, EventFacilityReservationGQLModel](),
            RbacProviderExtension[UpdateError, EventFacilityReservationGQLModel](),
            LoadDataExtension[UpdateError, EventFacilityReservationGQLModel]()
        ]
    )
    async def event_facility_update(
        self,
        info: strawberry.types.Info,
        reservation: EventFacilityReservationUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        EventFacilityReservationGQLModel,
        UpdateError[EventFacilityReservationGQLModel]
    ]:
        EventFacilityReservationService = info.ServiceCtx.Services.EventFacilityReservationService

        result = await EventFacilityReservationService.ExecuteServiceMethod(
            EventFacilityReservationService.Update(
                ctx=info.ServiceCtx,
                entity=reservation
            ),
            Error=EventFacilityReservationService.CreateErrorCallback(
                ErrorClass=UpdateError[EventFacilityReservationGQLModel],
                code="8f8d6d70-0db5-4b70-bac5-event-facility-update",
                location="event_facility_update",
                _input=reservation,
                _entity=EventFacilityReservationGQLModel.from_dataclass(db_row)
            ),
            OK=EventFacilityReservationGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="standard delete operation",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[DeleteError, EventFacilityReservationGQLModel](
                roles=[
                    "nemovitostní administrátor",
                ]
            ),
            UserRoleProviderExtension[DeleteError, EventFacilityReservationGQLModel](),
            RbacProviderExtension[DeleteError, EventFacilityReservationGQLModel](),
            LoadDataExtension[DeleteError, EventFacilityReservationGQLModel]()
        ]
    )
    async def event_facility_delete(
        self,
        info: strawberry.types.Info,
        reservation: EventFacilityReservationDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[EventFacilityReservationGQLModel]]:
        EventFacilityReservationService = info.ServiceCtx.Services.EventFacilityReservationService

        result = await EventFacilityReservationService.ExecuteServiceMethod(
            EventFacilityReservationService.Delete(
                ctx=info.ServiceCtx,
                entity=reservation
            ),
            Error=EventFacilityReservationService.CreateErrorCallback(
                ErrorClass=DeleteError[EventFacilityReservationGQLModel],
                code="d6b5fc60-6c27-43ce-9e8e-event-facility-delete",
                location="event_facility_delete",
                _input=reservation,
                _entity=EventFacilityReservationGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )
        return result   