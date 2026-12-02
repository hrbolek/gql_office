import asyncio
import uuid
import dataclasses
import datetime
import typing
import strawberry

import strawberry.types
from uoishelpers.gqlpermissions import (
    OnlyForAuthentized,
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
from ....ApplicationInfo import ApplicationInfo

from src.GraphTypeDefinitions.Domain_UG.StateGQLModel import StateGQLModel
from src.GraphTypeDefinitions.Domain_UG.RoletTypeGQLModel import RoleTypeGQLModel

from .PermissionGQLModel import PermissionGQLModel

DigitalFormGQLModel = typing.Annotated["DigitalFormGQLModel", strawberry.lazy(".DigitalFormGQLModel")]

@strawberry.federation.type(
    keys=["id"], description="""Represents a permission for the section in a digital form."""
)
class DigitalFormPermissionGQLModel(PermissionGQLModel):
    @classmethod
    def getLoader(cls, info: strawberry.types.Info):
        return getLoadersFromInfo(info).DigitalFormPermissionModel


    form_id: typing.Optional[IDType] = strawberry.field(description="ID of the form this permission applies to.", default=None)

    form: typing.Optional["DigitalFormGQLModel"] = strawberry.field(
        description="The form this permission applies to.",       
        resolver=ScalarResolver["DigitalFormGQLModel"](fkey_field_name="form_id")
    )


@strawberry.input(description="DigitalFormPermission insert mutation")
class DigitalFormPermissionInsertGQLModel:
    form_id: IDType = strawberry.field(
        description="ID of the form this permission applies to."
    )
    state_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the state this permission applies to.",
        default=None
    )
    role_type_id: IDType = strawberry.field(
        description="ID of the role type this permission applies to."
    )
    operation_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the operation this permission allows.",
        default=None
    )
    id: typing.Optional[IDType] = strawberry.field(
        description="Client generated primary key",
        default=None
    )

    createdby_id: strawberry.Private[IDType] = None
    rbacobject_id: strawberry.Private[IDType] = None


@strawberry.input(description="DigitalFormPermission update mutation")
class DigitalFormPermissionUpdateGQLModel:
    id: IDType = strawberry.field(
        description="DigitalFormPermission id"
    )
    lastchange: datetime.datetime = strawberry.field(
        description="Timestamp for concurrent update"
    )
    state_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the state this permission applies to.",
        default=strawberry.UNSET
    )
    role_type_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the role type this permission applies to.",
        default=strawberry.UNSET
    )
    operation_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the operation this permission allows.",
        default=strawberry.UNSET
    )

    changedby_id: strawberry.Private[IDType] = None


@strawberry.input(description="DigitalFormPermission delete mutation")
class DigitalFormPermissionDeleteGQLModel:
    id: IDType = strawberry.field(
        description="DigitalFormPermission id"
    )
    lastchange: datetime.datetime = strawberry.field(
        description="Timestamp for concurrent delete"
    )


@strawberry.interface(description="DigitalFormPermission mutations")
class DigitalFormPermissionMutation:
    from .DigitalFormGQLModel import DigitalFormGQLModel

    @strawberry.mutation(
        description="Insert a DigitalFormPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[InsertError, DigitalFormPermissionGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[InsertError, DigitalFormPermissionGQLModel](),
            RbacProviderExtension[InsertError, DigitalFormPermissionGQLModel](),
            LoadDataExtension[InsertError, DigitalFormPermissionGQLModel](
                getLoader=DigitalFormGQLModel.getLoader,
                primary_key_name="form_id"
            )
        ],
    )
    async def digital_form_permission_insert(
        self,
        info: ApplicationInfo,
        permission: DigitalFormPermissionInsertGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalFormPermissionGQLModel,
        InsertError[DigitalFormPermissionGQLModel]
    ]:
        FormPermissionService = info.ServiceCtx.Services.FormPermissionService

        permission.rbacobject_id = rbacobject_id

        return await FormPermissionService.ExecuteServiceMethod(
            FormPermissionService.Create(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormPermissionService.CreateErrorCallback(
                ErrorClass=InsertError[DigitalFormPermissionGQLModel],
                code="2551f726-83ce-4d88-832e-27d9b1dba7fb",
                location="digital_form_permission_insert",
                _input=permission
            ),
            OK=DigitalFormPermissionGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="Update a DigitalFormPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, DigitalFormPermissionGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[UpdateError, DigitalFormPermissionGQLModel](),
            RbacProviderExtension[UpdateError, DigitalFormPermissionGQLModel](),
            LoadDataExtension[UpdateError, DigitalFormPermissionGQLModel]()
        ],
    )
    async def digital_form_permission_update(
        self,
        info: ApplicationInfo,
        permission: DigitalFormPermissionUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalFormPermissionGQLModel,
        UpdateError[DigitalFormPermissionGQLModel]
    ]:
        FormPermissionService = info.ServiceCtx.Services.FormPermissionService

        return await FormPermissionService.ExecuteServiceMethod(
            FormPermissionService.Update(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormPermissionService.CreateErrorCallback(
                ErrorClass=UpdateError[DigitalFormPermissionGQLModel],
                code="6b8f33f4-b21f-441d-9866-5531f4d06d23",
                location="digital_form_permission_update",
                _input=permission,
                _entity=DigitalFormPermissionGQLModel.from_dataclass(db_row)
            ),
            OK=DigitalFormPermissionGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="Delete a DigitalFormPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[DeleteError, DigitalFormPermissionGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[DeleteError, DigitalFormPermissionGQLModel](),
            RbacProviderExtension[DeleteError, DigitalFormPermissionGQLModel](),
            LoadDataExtension[DeleteError, DigitalFormPermissionGQLModel]()
        ],
    )
    async def digital_form_permission_delete(
        self,
        info: ApplicationInfo,
        permission: DigitalFormPermissionDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[DigitalFormPermissionGQLModel]]:
        FormPermissionService = info.ServiceCtx.Services.FormPermissionService

        return await FormPermissionService.ExecuteServiceMethod(
            FormPermissionService.Delete(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormPermissionService.CreateErrorCallback(
                ErrorClass=DeleteError[DigitalFormPermissionGQLModel],
                code="f2385a17-45c1-49eb-8ea9-53ef889e89d7",
                location="digital_form_permission_delete",
                _input=permission,
                _entity=DigitalFormPermissionGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )