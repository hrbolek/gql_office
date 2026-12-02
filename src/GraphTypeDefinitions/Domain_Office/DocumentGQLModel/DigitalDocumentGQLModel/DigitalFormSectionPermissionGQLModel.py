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
from uoishelpers.gqlpermissions.UserRoleProviderExtension import UserRoleProviderExtension
from uoishelpers.gqlpermissions.UserAccessControlExtension import UserAccessControlExtension
from uoishelpers.gqlpermissions.UserAbsoluteAccessControlExtension import UserAbsoluteAccessControlExtension

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType
from ....ApplicationInfo import ApplicationInfo
from src.GraphTypeDefinitions.Domain_UG.StateGQLModel import StateGQLModel
from src.GraphTypeDefinitions.Domain_UG.RoletTypeGQLModel import RoleTypeGQLModel

from .PermissionGQLModel import PermissionGQLModel


DigitalFormSectionGQLModel = typing.Annotated["DigitalFormSectionGQLModel", strawberry.lazy(".DigitalFormSectionGQLModel")]

@strawberry.federation.type(
    keys=["id"], description="""Represents a permission for the section in a digital form."""
)
class DigitalFormSectionPermissionGQLModel(PermissionGQLModel):
    @classmethod
    def getLoader(cls, info: strawberry.types.Info):
        return getLoadersFromInfo(info).DigitalFormSectionPermissionModel

    form_section_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the form section this permission applies to.", 
        default=None
    )
    form_section: typing.Optional["DigitalFormSectionGQLModel"] = strawberry.field(
        description="The form section this permission applies to.",       
        resolver=ScalarResolver["DigitalFormSectionGQLModel"](fkey_field_name="form_section_id")
    )

@strawberry.input(description="DigitalFormSectionPermission insert mutation")
class DigitalFormSectionPermissionInsertGQLModel:
    form_section_id: IDType = strawberry.field(
        description="ID of the form section this permission applies to."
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


@strawberry.input(description="DigitalFormSectionPermission update mutation")
class DigitalFormSectionPermissionUpdateGQLModel:
    id: IDType = strawberry.field(description="DigitalFormSectionPermission id")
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


@strawberry.input(description="DigitalFormSectionPermission delete mutation")
class DigitalFormSectionPermissionDeleteGQLModel:
    id: IDType = strawberry.field(description="DigitalFormSectionPermission id")
    lastchange: datetime.datetime = strawberry.field(
        description="Timestamp for concurrent delete"
    )


@strawberry.interface(description="DigitalFormSectionPermission mutations")
class DigitalFormSectionPermissionMutation:
    from .DigitalFormSectionGQLModel import DigitalFormSectionGQLModel

    @strawberry.mutation(
        description="Insert a DigitalFormSectionPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[
                InsertError,
                DigitalFormSectionPermissionGQLModel
            ](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[
                InsertError,
                DigitalFormSectionPermissionGQLModel
            ](),
            RbacProviderExtension[
                InsertError,
                DigitalFormSectionPermissionGQLModel
            ](),
            LoadDataExtension[
                InsertError,
                DigitalFormSectionPermissionGQLModel
            ](
                getLoader=DigitalFormSectionGQLModel.getLoader,
                primary_key_name="form_section_id"
            )
        ],
    )
    async def digital_form_section_permission_insert(
        self,
        info: ApplicationInfo,
        permission: DigitalFormSectionPermissionInsertGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalFormSectionPermissionGQLModel,
        InsertError[DigitalFormSectionPermissionGQLModel]
    ]:
        FormSectionPermissionService = info.ServiceCtx.Services.FormSectionPermissionService

        permission.rbacobject_id = rbacobject_id

        return await FormSectionPermissionService.ExecuteServiceMethod(
            FormSectionPermissionService.Create(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormSectionPermissionService.CreateErrorCallback(
                ErrorClass=InsertError[DigitalFormSectionPermissionGQLModel],
                code="6b82006c-75cf-4661-97a7-797a5b222af2",
                location="digital_form_section_permission_insert",
                _input=permission
            ),
            OK=DigitalFormSectionPermissionGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="Update a DigitalFormSectionPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[
                UpdateError,
                DigitalFormSectionPermissionGQLModel
            ](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[
                UpdateError,
                DigitalFormSectionPermissionGQLModel
            ](),
            RbacProviderExtension[
                UpdateError,
                DigitalFormSectionPermissionGQLModel
            ](),
            LoadDataExtension[
                UpdateError,
                DigitalFormSectionPermissionGQLModel
            ]()
        ],
    )
    async def digital_form_section_permission_update(
        self,
        info: ApplicationInfo,
        permission: DigitalFormSectionPermissionUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalFormSectionPermissionGQLModel,
        UpdateError[DigitalFormSectionPermissionGQLModel]
    ]:
        FormSectionPermissionService = info.ServiceCtx.Services.FormSectionPermissionService

        return await FormSectionPermissionService.ExecuteServiceMethod(
            FormSectionPermissionService.Update(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormSectionPermissionService.CreateErrorCallback(
                ErrorClass=UpdateError[DigitalFormSectionPermissionGQLModel],
                code="ef0b5af4-00d6-44f7-b3cb-194287e71c15",
                location="digital_form_section_permission_update",
                _input=permission,
                _entity=DigitalFormSectionPermissionGQLModel.from_dataclass(db_row)
            ),
            OK=DigitalFormSectionPermissionGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="Delete a DigitalFormSectionPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[
                DeleteError,
                DigitalFormSectionPermissionGQLModel
            ](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[
                DeleteError,
                DigitalFormSectionPermissionGQLModel
            ](),
            RbacProviderExtension[
                DeleteError,
                DigitalFormSectionPermissionGQLModel
            ](),
            LoadDataExtension[
                DeleteError,
                DigitalFormSectionPermissionGQLModel
            ]()
        ],
    )
    async def digital_form_section_permission_delete(
        self,
        info: ApplicationInfo,
        permission: DigitalFormSectionPermissionDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[DigitalFormSectionPermissionGQLModel]]:
        FormSectionPermissionService = info.ServiceCtx.Services.FormSectionPermissionService

        return await FormSectionPermissionService.ExecuteServiceMethod(
            FormSectionPermissionService.Delete(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormSectionPermissionService.CreateErrorCallback(
                ErrorClass=DeleteError[DigitalFormSectionPermissionGQLModel],
                code="57434560-4b78-42e7-a6f8-66856bdc486c",
                location="digital_form_section_permission_delete",
                _input=permission,
                _entity=DigitalFormSectionPermissionGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )
    # 9f221bd5-f7e5-478e-a216-768df734feed