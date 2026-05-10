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
    createInputs,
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

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType, Relation
from ...ApplicationInfo import ApplicationInfo
from .TimeUnit import TimeUnit

EventTypeGQLModel = typing.Annotated["EventTypeGQLModel", strawberry.lazy(".EventTypeGQLModel")]
EventInvitationGQLModel = typing.Annotated["EventInvitationGQLModel", strawberry.lazy(".EventInvitationGQLModel")]
EventInvitationInputFilter = typing.Annotated["EventInvitationInputFilter", strawberry.lazy(".EventInvitationGQLModel")]
FacilityGQLModel = typing.Annotated["FacilityGQLModel", strawberry.lazy("..FacilityGQLModel")]

EventFacilityReservationGQLModel = typing.Annotated["EventFacilityReservationGQLModel", strawberry.lazy(".EventFacilityReservationGQLModel")]
EventFacilityReservationInputFilter = typing.Annotated["EventFacilityReservationInputFilter", strawberry.lazy(".EventFacilityReservationGQLModel")]


# from ..TreeGQLModel import TreeGQLModel

@createInputs2
class EventInputFilter:
    name: str
    name_en: str
    description: str
    startdate: datetime.datetime
    enddate: datetime.datetime
    id: IDType
    type_id: IDType
    valid: bool
    
    from .EventTypeGQLModel import EventTypeInputFilter
    type_: EventTypeInputFilter = strawberry.field(name="type", description="Event type", default=None)


@strawberry.federation.type(
    description="""Entity representing a Event""",
    keys=["id"]
)
class EventGQLModel(BaseGQLModel):
    @classmethod
    def getLoader(cls, info: strawberry.types.Info):
        return getLoadersFromInfo(info).EventModel

    path: typing.Optional[str] = strawberry.field(
        description="""Materialized path .""",
        default=None,
        permission_classes=[OnlyForAuthentized]
    )

    name: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Event name assigned by an administrator""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    name_en: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Event eng name assigned by an administrator""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    # parent_id: typing.Optional[IDType] = strawberry.field(
    #     description="Parent id",
    #     default=None,
    #     permission_classes=[OnlyForAuthentized]
    # )

    description: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Event description""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    startdate: typing.Optional[datetime.datetime] = strawberry.field(
        default=None,
        description="""Event start date""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    enddate: typing.Optional[datetime.datetime] = strawberry.field(
        default=None,
        description="""Event end date""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    # duration: strawberry.Private[object] = None
    duration: typing.Optional[datetime.timedelta] = strawberry.field(
        name="duration_raw",
        default=None,
        description="""len""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    valid: typing.Optional[bool] = strawberry.field(
        description="""If it intersects current date""",
        default=None,
        permission_classes=[OnlyForAuthentized]
    )

    @strawberry.field(
        name="duration",
        description="""Event duration, implicitly in minutes""",
        permission_classes=[
            # OnlyForAuthentized,
            # OnlyForAdmins
        ],
    )
    def _duration(self, unit: TimeUnit=TimeUnit.MINUTES) -> typing.Optional[float]:
        duration = self.duration
        if duration is None:
            if self.startdate is None or self.enddate is None:
                return None
            duration = (self.enddate - self.startdate)
        result = duration.total_seconds()
        if unit == TimeUnit.SECONDS:
            return result
        if unit == TimeUnit.MINUTES:
            return result / 60
        if unit == TimeUnit.HOURS:
            return result / 60 / 60
        if unit == TimeUnit.DAYS:
            return result / 60 / 60 / 24
        if unit == TimeUnit.WEEKS:
            return result / 60 / 60 / 24 / 7
        return result / 60
        # raise ValueError(f"Unknown unit for duration: {unit}")


    place: typing.Optional[str] = strawberry.field(
        default=None,
        description="where the event will happen",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    facility_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="place where the event will happen, defined by id",
        permission_classes=[
            OnlyForAuthentized
        ],
        directives=[Relation(to="FacilityGQLModel")]
    )

    facility: typing.Optional[FacilityGQLModel] = strawberry.field(
        description="place where the event will happen, defined by id",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver[FacilityGQLModel](fkey_field_name="facility_id")
    )

    facility_reservations: typing.List[EventFacilityReservationGQLModel] = strawberry.field(
        description="reservations for this event",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver[EventFacilityReservationGQLModel](fkey_field_name="event_id", whereType=EventFacilityReservationInputFilter)
    )

    masterevent_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="""Event parent id""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    masterevent: typing.Optional["EventGQLModel"] = strawberry.field(
        description="""Event which contains this event""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["EventGQLModel"](fkey_field_name="masterevent_id")
    )

    # parent: typing.Optional["EventGQLModel"] = strawberry.field(
    #     description="""Event parent""",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ],
    #     metadata={
    #         # "alchemy": lambda selectStatement, leftModel, rightModel: selectStatement.join(rightModel)
    #     },
    #     resolver=ScalarResolver["EventGQLModel"](fkey_field_name="masterevent_id")
    # )

    subevents: typing.List["EventGQLModel"] = strawberry.field(
        description="""Event children""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["EventGQLModel"](fkey_field_name="masterevent_id", whereType=EventInputFilter)
    )

    type_id: typing.Optional[IDType] = strawberry.field(
        description="""Event type id""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    type_: typing.Optional["EventTypeGQLModel"] = strawberry.field(
        name="type",
        description="""Event type""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["EventTypeGQLModel"](fkey_field_name="type_id")
    )

    user_invitations: typing.List["EventInvitationGQLModel"] = strawberry.field(
        description="""Event invitations""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["EventInvitationGQLModel"](fkey_field_name="event_id", whereType=EventInvitationInputFilter)
    )



@strawberry.interface(
    description="""Event queries"""
)
class EventQuery:
    event_by_id: typing.Optional[EventGQLModel] = strawberry.field(
        description="""get a event by its id""",
        permission_classes=[OnlyForAuthentized],
        resolver=EventGQLModel.load_with_loader
    )

    event_page: typing.List[EventGQLModel] = strawberry.field(
        description="""get a page of events""",
        permission_classes=[OnlyForAuthentized],
        resolver=PageResolver[EventGQLModel](whereType=EventInputFilter)
    )

from uoishelpers.resolvers import TreeInputStructureMixin, InputModelMixin
@strawberry.input(
    description="""Input type for creating a Event"""
)
class EventInsertGQLModel(TreeInputStructureMixin):
    getLoader = EventGQLModel.getLoader
    masterevent_id: IDType = strawberry.field(
        description="""Event parent id""",
        # default=None
    )
    name: typing.Optional[str] = strawberry.field(
        description="""Event name assigned by an administrator""",
        default=None
    )
    name_en: typing.Optional[str] = strawberry.field(
        description="""Event eng name assigned by an administrator""",
        default=None
    )
    description: typing.Optional[str] = strawberry.field(
        description="""Event description""",
        default=None
    )
    startdate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""Event start date""",
        default=None
    )
    enddate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""Event end date""",
        default=None
    )
    id: typing.Optional[IDType] = strawberry.field(
        description="""Event id""",
        default=None
    )
    subevents: typing.Optional[typing.List["EventInsertGQLModel"]] = strawberry.field(
        description="sub events",
        default_factory=list
    )


    rbacobject_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None


@strawberry.input(
    description="""Input type for creating a Plan"""
)
class EventPlanInsertGQLModel(TreeInputStructureMixin):
    getLoader = EventGQLModel.getLoader
    rbacobject_id: IDType = strawberry.field(
        description="""id of the group the plan is for""",
        # default=None
    )
    name: typing.Optional[str] = strawberry.field(
        description="""Event name assigned by an administrator""",
        default=None
    )
    name_en: typing.Optional[str] = strawberry.field(
        description="""Event eng name assigned by an administrator""",
        default=None
    )
    description: typing.Optional[str] = strawberry.field(
        description="""Event description""",
        default=None
    )
    startdate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""Plan start date""",
        default=None
    )
    enddate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""Plan end date""",
        default=None
    )
    masterevent_id: typing.Optional[IDType] = strawberry.field(
        description="""Plan parent id""",
        default=None
    )
    id: typing.Optional[IDType] = strawberry.field(
        description="""Event id""",
        default=None
    )
    subevents: typing.Optional[typing.List["EventInsertGQLModel"]] = strawberry.field(
        description="sub events",
        default_factory=list
    )

    
    createdby_id: strawberry.Private[IDType] = None

@strawberry.input(
    description="Invitation model"
)
class EventInvitationInsertModel(InputModelMixin):
    @staticmethod
    def getLoader(info):
        return getLoadersFromInfo(info).EventInvitationModel
    
    id: typing.Optional[IDType] = strawberry.field(
        description="""Event id""",
        default=None
    )
    user_id: IDType = strawberry.field(
        description="""invited user""",
    )
    state_id: IDType = strawberry.field(
        description="""invitation state""",
    )
    event_id: typing.Optional[IDType] = strawberry.field(
        description="""event inviting to""",
    )
    createdby_id: strawberry.Private[IDType] = None
    
@strawberry.input(
    description="Model for batch invitation to the event"
)
class EventEnsureUserInvitationsModel:
    getLoader = EventGQLModel.getLoader
    id: IDType = strawberry.field(
        description="""Event id""",
        # default=None
    )
    user_invitations: typing.Optional[typing.List[EventInvitationInsertModel]] = strawberry.field(
        description="",
        default_factory=list
    )
    
    pass

@strawberry.input(
    description=""
)
class EventReservationInsertModel(InputModelMixin):
    @staticmethod
    def getLoader(info):
        return getLoadersFromInfo(info).EventFacilityReservationModel
    
    facility_id: IDType = strawberry.field(
        description="""reserved facility""",
    )
    state_id: IDType = strawberry.field(
        description="""reservation state""",
    )
    event_id: typing.Optional[IDType] = strawberry.field(
        description="""event related to facility reservation""",
    )
    id: typing.Optional[IDType] = strawberry.field(
        description="""Event id""",
        default=None
    )
    createdby_id: strawberry.Private[IDType] = None

@strawberry.input(
    description=""
)
class EventEnsureFacilityReservationsModel():
    getLoader = EventGQLModel.getLoader
    id: typing.Optional[IDType] = strawberry.field(
        description="""Event id""",
        default=None
    )
    facility_reservations: typing.Optional[typing.List[EventReservationInsertModel]] = strawberry.field(
        description="",
        default_factory=list
    )
    pass

@strawberry.input(
    description="""Input type for updating a Event"""
)
class EventUpdateGQLModel:
    id: IDType = strawberry.field(
        description="""Event id""",
    )
    lastchange: datetime.datetime = strawberry.field(
        description="timestamp"
    )
    name: typing.Optional[str] = strawberry.field(
        description="""Event name assigned by an administrator""",
        default=strawberry.UNSET
    )
    name_en: typing.Optional[str] = strawberry.field(
        description="""Event eng name assigned by an administrator""",
        default=strawberry.UNSET
    )
    description: typing.Optional[str] = strawberry.field(
        description="""Event description""",
        default=strawberry.UNSET
    )
    startdate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""Event start date""",
        default=strawberry.UNSET
    )
    enddate: typing.Optional[datetime.datetime] = strawberry.field(
        description="""Event end date""",
        default=strawberry.UNSET
    )
    # parent_id: typing.Optional[IDType] = strawberry.field(
    #     description="""Event parent id""",
    #     default=strawberry.UNSET
    # )
    changedby_id: strawberry.Private[IDType] = None

@strawberry.input(
    description="""Input type for deleting a Event"""
)
class EventDeleteGQLModel:
    id: IDType = strawberry.field(
        description="""Event id""",
    )
    lastchange: datetime.datetime = strawberry.field(
        description="""last change""",
    )

@strawberry.interface(
    description="""Event mutations"""
)
class EventMutation:
    @strawberry.mutation(
        description="""Insert a Event""",
        permission_classes=[
            OnlyForAuthentized
            # SimpleInsertPermission[EventGQLModel](roles=["administrátor"])
        ],
        extensions=[
            # UpdatePermissionCheckRoleFieldExtension[GroupGQLModel](roles=["administrátor", "personalista"]),
            UserAccessControlExtension[InsertError, EventGQLModel](
                roles=[
                    "plánovací administrátor", 
                    # "personalista"
                ]
            ),
            UserRoleProviderExtension[InsertError, EventGQLModel](),
            RbacProviderExtension[InsertError, EventGQLModel](),
            LoadDataExtension[InsertError, EventGQLModel](
                getLoader=EventGQLModel.getLoader,
                primary_key_name="masterevent_id"
            )
        ],
    )
    async def event_insert(
        self,
        info: ApplicationInfo,
        event: EventInsertGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[EventGQLModel, InsertError[EventGQLModel]]:
        EventService = info.ServiceCtx.Services.EventService

        result = await EventService.ExecuteServiceMethod(
            EventService.Create(
                ctx=info.ServiceCtx,
                entity=event
            ),
            Error=EventService.CreateErrorCallback(
                ErrorClass=InsertError[EventGQLModel],
                code="c2980f1a-eb73-4cd7-960b-94bf16dfa993",
                location="event_insert",
                _input=event
            ),
            OK=EventGQLModel.from_dataclass
        )
        return result

    
    @strawberry.mutation(
        description="""Insert a plan, it could be connected to master plan, rbacobject_id is id of group the plan is for""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[InsertError, EventGQLModel](
                roles=[
                    "plánovací administrátor", 
                ]
            ),
            UserRoleProviderExtension[InsertError, EventGQLModel](),
            RbacInsertProviderExtension[InsertError, EventGQLModel](
                rbac_key_name="rbacobject_id" # TODO change authorization logic
            ),  
        ],
    )
    async def event_create_plan(
        self,
        info: ApplicationInfo,
        event: EventPlanInsertGQLModel,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[EventGQLModel, InsertError[EventGQLModel]]:
        EventService = info.ServiceCtx.Services.EventService

        result = await EventService.ExecuteServiceMethod(
            EventService.Create(
                ctx=info.ServiceCtx,
                entity=event
            ),
            Error=EventService.CreateErrorCallback(
                ErrorClass=InsertError[EventGQLModel],
                code="eff41288-6461-4be5-9c78-7f07696d2eae",
                location="event_create_plan",
                _input=event
            ),
            OK=EventGQLModel.from_dataclass
        )
        return result
    

    @strawberry.mutation(
        description="""Update a Event""",
        permission_classes=[
            OnlyForAuthentized
            # SimpleUpdatePermission[EventGQLModel](roles=["administrátor"])
        ],
        extensions=[
            # UpdatePermissionCheckRoleFieldExtension[GroupGQLModel](roles=["administrátor", "personalista"]),
            UserAccessControlExtension[UpdateError, EventGQLModel](
                roles=[
                    "plánovací administrátor", 
                    # "personalista"
                ]
            ),
            UserRoleProviderExtension[UpdateError, EventGQLModel](),
            RbacProviderExtension[UpdateError, EventGQLModel](),
            LoadDataExtension[UpdateError, EventGQLModel]()
        ],
    )
    async def event_update(
        self,
        info: ApplicationInfo,
        event: EventUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[EventGQLModel, UpdateError[EventGQLModel]]:
        EventService = info.ServiceCtx.Services.EventService

        result = await EventService.ExecuteServiceMethod(
            EventService.Update(
                ctx=info.ServiceCtx,
                entity=event
            ),
            Error=EventService.CreateErrorCallback(
                ErrorClass=UpdateError[EventGQLModel],
                code="665aecd2-16a4-4560-a828-e043ee61e6d0",
                location="event_update",
                _input=event,
                _entity=EventGQLModel.from_dataclass(db_row)
            ),
            OK=EventGQLModel.from_dataclass
        )
        return result

    

    @strawberry.mutation(
        description="Accepts multiple invitations and if that invitations do not exist they are created",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, EventGQLModel](
                roles=[
                    "plánovací administrátor", 
                    # "personalista"
                ]
            ),
            UserRoleProviderExtension[UpdateError, EventGQLModel](),
            RbacProviderExtension[UpdateError, EventGQLModel](),
            LoadDataExtension[UpdateError, EventGQLModel]()
        ]
    )
    async def event_ensure_invitations(
        self,
        info: ApplicationInfo,
        event: EventEnsureUserInvitationsModel,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
        db_row: typing.Any
    ) -> typing.Union[UpdateError[EventGQLModel], EventGQLModel]:
        EventService = info.ServiceCtx.Services.EventService

        result = await EventService.ExecuteServiceMethod(
            EventService.EnsureInvitations(
                ctx=info.ServiceCtx,
                entity=event
            ),
            Error=EventService.CreateErrorCallback(
                ErrorClass=UpdateError[EventGQLModel],
                code="738079fc-e737-4da3-b1ad-1795e9d83bec",
                location="event_ensure_invitations",
                _input=event,
                _entity=EventGQLModel.from_dataclass(db_row)
            ),
            OK=EventGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="Accepts multiple reservations and if that reservations do not exist they are created",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, EventGQLModel](
                roles=[
                    "plánovací administrátor", 
                    # "personalista"
                ]
            ),
            UserRoleProviderExtension[UpdateError, EventGQLModel](),
            RbacProviderExtension[UpdateError, EventGQLModel](),
            LoadDataExtension[UpdateError, EventGQLModel]()
        ]            
    )
    async def event_ensure_reservations(
        self,
        info: ApplicationInfo,
        event: EventEnsureFacilityReservationsModel,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
        db_row: typing.Any
    ) -> typing.Union[UpdateError[EventGQLModel], EventGQLModel]:
        EventService = info.ServiceCtx.Services.EventService

        result = await EventService.ExecuteServiceMethod(
            EventService.EnsureReservations(
                ctx=info.ServiceCtx,
                entity=event
            ),
            Error=EventService.CreateErrorCallback(
                ErrorClass=UpdateError[EventGQLModel],
                code="aae63e70-54c8-48ca-8147-029dcfecc3fd",
                location="event_ensure_reservations",
                _input=event,
                _entity=EventGQLModel.from_dataclass(db_row)
            ),
            OK=EventGQLModel.from_dataclass
        )
        return result
        

    @strawberry.mutation(
        description="""Delete a Event""",
        permission_classes=[
            OnlyForAuthentized,
            # SimpleDeletePermission[EventGQLModel](roles=["administrátor"])
        ],
        extensions=[
            # UpdatePermissionCheckRoleFieldExtension[GroupGQLModel](roles=["administrátor", "personalista"]),
            UserAccessControlExtension[DeleteError, EventGQLModel](
                roles=[
                    "plánovací administrátor", 
                    # "personalista"
                ]
            ),
            UserRoleProviderExtension[DeleteError, EventGQLModel](),
            RbacProviderExtension[DeleteError, EventGQLModel](),
            LoadDataExtension[DeleteError, EventGQLModel]()
        ],
    )   
    async def event_delete(
        self,
        info: ApplicationInfo,
        event: EventDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[EventGQLModel]]:
        EventService = info.ServiceCtx.Services.EventService

        result = await EventService.ExecuteServiceMethod(
            EventService.Delete(
                ctx=info.ServiceCtx,
                entity=event
            ),
            Error=EventService.CreateErrorCallback(
                ErrorClass=DeleteError[EventGQLModel],
                code="4e9caf74-4dce-4c11-bfe3-278f822c217c",
                location="event_delete",
                _input=event,
                _entity=EventGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )
        return result

    