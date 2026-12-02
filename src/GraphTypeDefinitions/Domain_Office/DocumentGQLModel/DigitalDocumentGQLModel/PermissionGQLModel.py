import strawberry
import typing

from uoishelpers.resolvers import (
    ScalarResolver
)

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType
from src.GraphTypeDefinitions.Domain_UG.StateGQLModel import StateGQLModel
from src.GraphTypeDefinitions.Domain_UG.RoletTypeGQLModel import RoleTypeGQLModel

@strawberry.federation.interface(
    keys=["id"], description="""Represents a permission for the section in a digital form."""
)
class PermissionGQLModel(BaseGQLModel):

    state_id: typing.Optional[IDType] = strawberry.field(description="ID of the state this permission applies to.", default=None)
    role_type_id: typing.Optional[IDType] = strawberry.field(description="ID of the role type this permission applies to.", default=None)
    operation_id: typing.Optional[IDType] = strawberry.field(description="ID of the operation this permission allows.", default=None)

    state: typing.Optional["StateGQLModel"] = strawberry.field(
        description="The state this permission applies to.",
        resolver=ScalarResolver["StateGQLModel"](fkey_field_name="state_id")
    )

    role_type: typing.Optional["RoleTypeGQLModel"] = strawberry.field(
        description="The role type this permission applies to.",
        resolver=ScalarResolver["RoleTypeGQLModel"](fkey_field_name="role_type_id")
    )