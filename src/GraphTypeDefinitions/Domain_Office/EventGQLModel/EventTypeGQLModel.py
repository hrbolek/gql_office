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
from uoishelpers.gqlpermissions.UserAbsoluteAccessControlExtension import UserAbsoluteAccessControlExtension

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType
from ...ApplicationInfo import ApplicationInfo

EventGQLModel = typing.Annotated["EventGQLModel", strawberry.lazy(".EventGQLModel")]
EventInputFilter = typing.Annotated["EventInputFilter", strawberry.lazy(".EventGQLModel")]

@createInputs
@dataclasses.dataclass
class EventTypeInputFilter:
    name: str
    name_en: str
    id: IDType
    parent_id: IDType


@strawberry.federation.type(
    keys=["id"], description="""Entity representing a Event Type"""
)
class EventTypeGQLModel(BaseGQLModel):

    @classmethod
    def getLoader(cls, info: ApplicationInfo):
        return getLoadersFromInfo(info).EventTypeModel
  
    path: typing.Optional[str] = strawberry.field(
        description="""Materialized path .""",
        default=None,
        permission_classes=[OnlyForAuthentized]
    )

    name: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Event Type name""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    name_en: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Event Type eng name""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    description: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Event Type description""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    parent_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="""Event Type parent id""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    parent: typing.Optional["EventTypeGQLModel"] = strawberry.field(
        description="""Event Type parent""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["EventTypeGQLModel"](fkey_field_name="parent_id")
    )

    children: typing.List["EventTypeGQLModel"] = strawberry.field(
        description="""Event Type children""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["EventTypeGQLModel"](fkey_field_name="parent_id", whereType=EventTypeInputFilter)
    )

    # from .EventGQLModel import EventInputFilter
    events: typing.List["EventGQLModel"] = strawberry.field(
        description="""Event Type events""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["EventGQLModel"](fkey_field_name="type_id", whereType=EventInputFilter)
    )


@strawberry.federation.type(description="")
class EventTypeQuery:

    event_type_by_id: typing.Optional[EventTypeGQLModel] = strawberry.field(
        description="Event type by its id",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=EventTypeGQLModel.load_with_loader
    )

    event_type_page: typing.List[EventTypeGQLModel] = strawberry.field(
        description="return list of event types",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=PageResolver[EventTypeGQLModel](whereType=EventTypeInputFilter)
    )

from uoishelpers.resolvers import InputModelMixin, TreeInputStructureMixin

@strawberry.input(description="Input definition for EventType create")
class EventTypeInsertGQLModel:
    name: str = strawberry.field(description="name of the type")
    name_en: typing.Optional[str] = strawberry.field(description="eng name of the type", default=None)
    parent_id: typing.Optional[IDType] = strawberry.field(description="for which type this type belongs", default=None)
    id: typing.Optional[IDType] = strawberry.field(description="client generated primary key", default=None)
    createdby_id: strawberry.Private[IDType] = None

@strawberry.input(description="Input definition for EventType update")
class EventTypeUpdateGQLModel:
    id: IDType = strawberry.field(description="client generated primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")
    name: typing.Optional[str] = strawberry.field(description="name of the type", default=strawberry.UNSET)
    name_en: typing.Optional[str] = strawberry.field(description="eng name of the type", default=strawberry.UNSET)
    changedby_id: strawberry.Private[IDType] = None

@strawberry.input(description="Input definition for EventType delete")
class EventTypeDeleteGQLModel:
    id: IDType = strawberry.field(description="client generated primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")

@strawberry.federation.type(description="")
class EventTypeMutation:

    @strawberry.mutation(
        description="standard insert operation",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAbsoluteAccessControlExtension[InsertError, EventTypeGQLModel](
                roles=["superadmin"]
            )
        ],
    )
    async def event_type_insert(
        self, 
        info: ApplicationInfo, 
        event_type: EventTypeInsertGQLModel,
        user_roles: typing.List[dict],
    ) -> typing.Union[EventTypeGQLModel, InsertError[EventTypeGQLModel]]:
        EventTypeService = info.ServiceCtx.Services.EventTypeService

        result = await EventTypeService.ExecuteServiceMethod(
            EventTypeService.Create(
                ctx=info.ServiceCtx,
                entity=event_type
            ),
            Error=EventTypeService.CreateErrorCallback(
                ErrorClass=InsertError[EventTypeGQLModel],
                code="737a0c8e-62a5-46a2-90ab-c853e1c09798",
                location="event_type_insert",
                _input=event_type
            ),
            OK=EventTypeGQLModel.from_dataclass
        )
        return result

    
    @strawberry.mutation(
        description="standard update operation",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAbsoluteAccessControlExtension[UpdateError, EventTypeGQLModel](
                roles=["superadmin"]
            )
        ],
    )
    async def event_type_update(
        self, 
        info: ApplicationInfo, 
        event_type: EventTypeUpdateGQLModel,
        user_roles: typing.List[dict],
    ) -> typing.Union[EventTypeGQLModel, UpdateError[EventTypeGQLModel]]:
        EventTypeService = info.ServiceCtx.Services.EventTypeService

        result = await EventTypeService.ExecuteServiceMethod(
            EventTypeService.Update(
                ctx=info.ServiceCtx,
                entity=event_type
            ),
            Error=EventTypeService.CreateErrorCallback(
                ErrorClass=UpdateError[EventTypeGQLModel],
                code="737a0c8e-62a5-46a2-90ab-c853e1c09798",
                location="event_type_update",
                _input=event_type,
                _entity=EventTypeGQLModel.load_with_loader(info=info, id=event_type.id)
            ),
            OK=EventTypeGQLModel.from_dataclass
        )
        return result


    @strawberry.mutation(
        description="standard delete operation",
        permission_classes=[
            OnlyForAuthentized,
        ],
        extensions=[
            UserAbsoluteAccessControlExtension[InsertError, EventTypeGQLModel](
                roles=["superadmin"]
            )
        ]
    )
    async def event_type_delete(
        self, 
        info: ApplicationInfo, 
        event_type: EventTypeDeleteGQLModel,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[EventTypeGQLModel]]:
        EventTypeService = info.ServiceCtx.Services.EventTypeService

        result = await EventTypeService.ExecuteServiceMethod(
            EventTypeService.Delete(
                ctx=info.ServiceCtx,
                entity=event_type
            ),
            Error=EventTypeService.CreateErrorCallback(
                ErrorClass=DeleteError[EventTypeGQLModel],
                code="8bd38a19-ff17-41bd-be6b-291b16872b5d",
                location="event_type_delete",
                _input=event_type,
                _entity=EventTypeGQLModel.load_with_loader(info=info, id=event_type.id)
            ),
            OK=lambda result: None
        )
        return result

        