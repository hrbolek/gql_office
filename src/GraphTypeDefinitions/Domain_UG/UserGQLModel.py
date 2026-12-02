import typing
import strawberry

from uoishelpers.gqlpermissions import OnlyForAuthentized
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
from ..BaseGQLModel import IDType

EventInvitationInputFilter = typing.Annotated["EventInvitationInputFilter", strawberry.lazy("src.GraphTypeDefinitions.Domain_Office.EventGQLModel.EventInvitationGQLModel")]
EventInvitationGQLModel = typing.Annotated["EventInvitationGQLModel", strawberry.lazy("src.GraphTypeDefinitions.Domain_Office.EventGQLModel.EventInvitationGQLModel")]

@createInputs2
class UserInvitationInputFilter:
    id: IDType
    event_id: IDType
    user_id: IDType
    state_id: IDType

@strawberry.federation.type(extend=True, keys=["id"])
class UserGQLModel:
    id: IDType = strawberry.federation.field(external=True)

    from ..BaseGQLModel import resolve_reference

    # @strawberry.field(
    #     description="Invitations which the user has",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ]
    # )
    # async def invitations(
    #     self, 
    #     info: strawberry.types.Info, 
    #     skip: int = 0,
    #     limit: int = 0,
    # ):
    #     pass

    invitations: typing.Optional[EventInvitationGQLModel] = strawberry.field(
        description="Invitations related to the user",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver[EventInvitationGQLModel](fkey_field_name="user_id", whereType=UserInvitationInputFilter)
    )