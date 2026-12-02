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

from src.GraphTypeDefinitions.Domain_UG.StateGQLModel import StateGQLModel
from src.GraphTypeDefinitions.Domain_UG.RoletTypeGQLModel import RoleTypeGQLModel
from ....ApplicationInfo import ApplicationInfo
from .PermissionGQLModel import PermissionGQLModel
# DigitalFormGQLModel = typing.Annotated["DigitalFormGQLModel", strawberry.lazy(".DigitalFormGQLModel")]
DigitalFormFieldGQLModel = typing.Annotated["DigitalFormFieldGQLModel", strawberry.lazy(".DigitalFormFieldGQLModel")]

@strawberry.federation.type(
    keys=["id"], description="""Represents a permission for the field in a digital form."""
)
class DigitalFormFieldPermissionGQLModel(PermissionGQLModel):
    @classmethod
    def getLoader(cls, info: strawberry.types.Info):
        return getLoadersFromInfo(info).DigitalFormFieldPermissionModel


    form_field_id: typing.Optional[IDType] = strawberry.field(
        description="ID of the form field this permission applies to.", 
        default=None
    )

    form_field: typing.Optional["DigitalFormFieldGQLModel"] = strawberry.field(
        description="The form field this permission applies to.",       
        resolver=ScalarResolver["DigitalFormFieldGQLModel"](fkey_field_name="form_field_id")
    )




@strawberry.input(description="DigitalFormFieldPermission insert mutation")
class DigitalFormFieldPermissionInsertGQLModel:
    form_field_id: IDType = strawberry.field(
        description="ID of the form field this permission applies to."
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


@strawberry.input(description="DigitalFormFieldPermission update mutation")
class DigitalFormFieldPermissionUpdateGQLModel:
    id: IDType = strawberry.field(
        description="DigitalFormFieldPermission id"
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


@strawberry.input(description="DigitalFormFieldPermission delete mutation")
class DigitalFormFieldPermissionDeleteGQLModel:
    id: IDType = strawberry.field(
        description="DigitalFormFieldPermission id"
    )

    lastchange: datetime.datetime = strawberry.field(
        description="Timestamp for concurrent delete"
    )


@strawberry.interface(description="DigitalFormFieldPermission mutations")
class DigitalFormFieldPermissionMutation:
    from .DigitalFormFieldGQLModel import DigitalFormFieldGQLModel

    @strawberry.mutation(
        description="Insert a DigitalFormFieldPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[
                InsertError,
                DigitalFormFieldPermissionGQLModel
            ](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[
                InsertError,
                DigitalFormFieldPermissionGQLModel
            ](),
            RbacProviderExtension[
                InsertError,
                DigitalFormFieldPermissionGQLModel
            ](),
            LoadDataExtension[
                InsertError,
                DigitalFormFieldPermissionGQLModel
            ](
                getLoader=DigitalFormFieldGQLModel.getLoader,
                primary_key_name="form_field_id"
            )
        ],
    )
    async def digital_form_field_permission_insert(
        self,
        info: ApplicationInfo,
        permission: DigitalFormFieldPermissionInsertGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalFormFieldPermissionGQLModel,
        InsertError[DigitalFormFieldPermissionGQLModel]
    ]:
        FormFieldPermissionService = (
            info.ServiceCtx.Services.FormFieldPermissionService
        )

        permission.rbacobject_id = rbacobject_id

        return await FormFieldPermissionService.ExecuteServiceMethod(
            FormFieldPermissionService.Create(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormFieldPermissionService.CreateErrorCallback(
                ErrorClass=InsertError[
                    DigitalFormFieldPermissionGQLModel
                ],
                code="dd4f7d65-cf50-4f88-84d0-91d6ef80e37c",
                location="digital_form_field_permission_insert",
                _input=permission
            ),
            OK=DigitalFormFieldPermissionGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="Update a DigitalFormFieldPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[
                UpdateError,
                DigitalFormFieldPermissionGQLModel
            ](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[
                UpdateError,
                DigitalFormFieldPermissionGQLModel
            ](),
            RbacProviderExtension[
                UpdateError,
                DigitalFormFieldPermissionGQLModel
            ](),
            LoadDataExtension[
                UpdateError,
                DigitalFormFieldPermissionGQLModel
            ]()
        ],
    )
    async def digital_form_field_permission_update(
        self,
        info: ApplicationInfo,
        permission: DigitalFormFieldPermissionUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalFormFieldPermissionGQLModel,
        UpdateError[DigitalFormFieldPermissionGQLModel]
    ]:
        FormFieldPermissionService = (
            info.ServiceCtx.Services.FormFieldPermissionService
        )

        return await FormFieldPermissionService.ExecuteServiceMethod(
            FormFieldPermissionService.Update(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormFieldPermissionService.CreateErrorCallback(
                ErrorClass=UpdateError[
                    DigitalFormFieldPermissionGQLModel
                ],
                code="7df7dd1f-2fd7-4698-8fef-54580b7cbff8",
                location="digital_form_field_permission_update",
                _input=permission,
                _entity=DigitalFormFieldPermissionGQLModel.from_dataclass(
                    db_row
                )
            ),
            OK=DigitalFormFieldPermissionGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="Delete a DigitalFormFieldPermission",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[
                DeleteError,
                DigitalFormFieldPermissionGQLModel
            ](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[
                DeleteError,
                DigitalFormFieldPermissionGQLModel
            ](),
            RbacProviderExtension[
                DeleteError,
                DigitalFormFieldPermissionGQLModel
            ](),
            LoadDataExtension[
                DeleteError,
                DigitalFormFieldPermissionGQLModel
            ]()
        ],
    )
    async def digital_form_field_permission_delete(
        self,
        info: ApplicationInfo,
        permission: DigitalFormFieldPermissionDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[
        DeleteError[DigitalFormFieldPermissionGQLModel]
    ]:
        FormFieldPermissionService = (
            info.ServiceCtx.Services.FormFieldPermissionService
        )

        return await FormFieldPermissionService.ExecuteServiceMethod(
            FormFieldPermissionService.Delete(
                ctx=info.ServiceCtx,
                entity=permission
            ),
            Error=FormFieldPermissionService.CreateErrorCallback(
                ErrorClass=DeleteError[
                    DigitalFormFieldPermissionGQLModel
                ],
                code="ee0ccf8d-2b3b-4a98-bc3d-59741b876ac3",
                location="digital_form_field_permission_delete",
                _input=permission,
                _entity=DigitalFormFieldPermissionGQLModel.from_dataclass(
                    db_row
                )
            ),
            OK=lambda result: None
        )
    


# query readfield {
#   digitalSubmissionFieldPage {
#     ...Field
#   }
# }

# fragment Field on DigitalSubmissionFieldGQLModel {
#   __typename
#   id
#   lastchange
#   value
#   field {
#     id
#     lastchange
#     typeId
#     name
#     formSection {
#       __typename
#       id
#       name
#       form {
#         __typename
#         id
#         name
#       }
#     }
#     permissions {
#       ...Permission
#     }
#     sectionPermissions {
#       ...Permission
#     }
#     formPermissions {
#       ...Permission
#     }
#     ...RBAC
#   }
#   ...RBAC
# }

# fragment Permission on PermissionGQLModel {
#   id
#   lastchange
#   roleTypeId
#   roleType {
#     name
#   }
#   stateId
#   operationId
# }

# fragment RBAC on BaseGQLModel {
#   rbacobject {
#     __typename
#     id
#     currentUserRoles {
#       userId
#       groupId
#       roletype {
#         __typename
#         id
#         name
#       }
#       valid
#       startdate
#     }
#   }
# }

# mutation digitalFormFieldPermissionInsert {
#   digitalFormFieldPermissionInsert(
#     permission: {
#       formFieldId: "bba1f6b1-2175-4106-a602-8e878fd48245", 
#       roleTypeId: "ced46aa4-3217-4fc1-b79d-f6be7d21c6b6"}
#   ) {
#     __typename
#     ... on DigitalFormFieldPermissionGQLModel {
#       ...Permission
#     }
#     ... on DigitalFormFieldPermissionGQLModelInsertError {
#       msg
#       code
#       location
#     }
#   }
# }

# mutation digitalFormSectionPermissionInsert {
#   digitalFormSectionPermissionInsert(
#     permission: {
#       formSectionId: "e8c28ee1-3504-4bd5-90c6-0d0f1b7fc3ef", 
#       roleTypeId: "ced46aa4-3217-4fc1-b79d-f6be7d21c6b6"}
#   ) {
#     __typename
#     ... on DigitalFormSectionPermissionGQLModel {
#       ...Permission
#     }
#     ... on DigitalFormSectionPermissionGQLModelInsertError {
#       msg
#       code
#       location
#     }
#   }
# }

# mutation digitalFormPermissionInsert {
#   digitalFormPermissionInsert(
#     permission: {
#       formId: "29617a51-e2d4-4ae1-aae9-8221b624683c", 
#       roleTypeId: "ced46aa4-3217-4fc1-b79d-f6be7d21c6b6"}
#   ) {
#     __typename
#     ... on DigitalFormPermissionGQLModel {
#       ...Permission
#     }
#     ... on DigitalFormPermissionGQLModelInsertError {
#       msg
#       code
#       location
#     }
#   }
# }