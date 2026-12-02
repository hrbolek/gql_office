import asyncio
import uuid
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
from ....ApplicationInfo import ApplicationInfo

DigitalFormSectionGQLModel = typing.Annotated["DigitalFormSectionGQLModel", strawberry.lazy(".DigitalFormSectionGQLModel")]
DigitalFormGQLModel = typing.Annotated["DigitalFormGQLModel", strawberry.lazy(".DigitalFormGQLModel")]
DigitalFormFieldPermissionGQLModel = typing.Annotated["DigitalFormFieldPermissionGQLModel", strawberry.lazy(".DigitalFormFieldPermissionGQLModel")]
DigitalFormSectionPermissionGQLModel = typing.Annotated["DigitalFormSectionPermissionGQLModel", strawberry.lazy(".DigitalFormSectionPermissionGQLModel")]
DigitalFormPermissionGQLModel = typing.Annotated["DigitalFormPermissionGQLModel", strawberry.lazy(".DigitalFormPermissionGQLModel")]

@createInputs2
class DigitalFormFieldInputFilter:
    name: str = strawberry.field(description="name of the field")
    name_en: str = strawberry.field(description="english name of the field")
    description: str = strawberry.field(description="description of the field")
    id: IDType = strawberry.field(description="primary key")
    parent_id: IDType = strawberry.field(description="id of the field owner")


@strawberry.federation.type(
    keys=["id"], description="""Represents a field in a digital form.
Defines properties of an individual input, including support for computed values."""
)
class DigitalFormFieldGQLModel(BaseGQLModel):
    @classmethod
    def getLoader(cls, info: ApplicationInfo):
        return getLoadersFromInfo(info).DigitalFormFieldModel

    @classmethod
    async def permissions(
        cls, 
        *,
        info: ApplicationInfo, 
        id: IDType,
        state_id: typing.Optional[IDType] = None,
        operation_id: typing.Optional[IDType] = None
    ) -> typing.Set[IDType]:
        """
        Metoda pro vyhodnoceni opravneni pristupu k danemu policku formulare, 
        vraci mnozinu id roli, ktere maji pristup. 
        Pokud jsou definovana opravneni pro pole, vraci se na zaklade nich, pokud nejsou, hledaji se opravneni pro sekci, pokud nejsou, hledaji se opravneni pro formular.
        """

        FormFieldPermissionService = info.ServiceCtx.Services.FormFieldPermissionService
        result = await FormFieldPermissionService.Permissions(
            ctx=info.ServiceCtx,
            id=id,
            state_id=state_id,
            operation_id=operation_id
        )
        return result
         
        # from .DigitalFormFieldPermissionGQLModel import DigitalFormFieldPermissionGQLModel
        # loader = DigitalFormFieldPermissionGQLModel.getLoader(info=info)
        # db_rows = await loader.filter_by(form_field_id=id)
        # role_type_ids = set(
        #     row.role_type_id for row in db_rows 
        #     if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        # )
        # if role_type_ids:
        #     return role_type_ids
        # field_loader = cls.getLoader(info=info)
        # field_db_row = await field_loader.load(id)
        # assert field_db_row is not None, "Form field not found"
        # if field_db_row is None:
        #     return set()
        # form_section_id = field_db_row.form_section_id
        # if form_section_id is None:
        #     return set()
        
        # from .DigitalFormSectionGQLModel import DigitalFormSectionGQLModel
        # result = await DigitalFormSectionGQLModel.permissions(
        #     info=info,
        #     id=form_section_id,
        #     state_id=state_id
        # )
        # print(f"DigitalFormFieldGQLModel.permissions: \nfield_id={id}, \nstate_id={state_id}, \noperation_id={operation_id} => \nrole_type_ids={result}")
        # return result


    name: typing.Optional[str] = strawberry.field(
        description="""name for reference, must be unique and must start with a lower letter""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    label: typing.Optional[str] = strawberry.field(
        description="""Digital Form Field label for display""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    label_en: typing.Optional[str] = strawberry.field(
        description="""Digital Form Field label for display in english""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    description: typing.Optional[str] = strawberry.field(
        description="""Digital Form Field placeholder""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    form_section_id: typing.Optional[IDType] = strawberry.field(
        description="""Digital form section where this field belongs""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    form_section: typing.Optional["DigitalFormSectionGQLModel"] = strawberry.field(
        description="""Digital form section where this field belongs""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["DigitalFormSectionGQLModel"](fkey_field_name="form_section_id")
    )

    form_id: typing.Optional[IDType] = strawberry.field(
        description="""Digital form where this field belongs""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    form: typing.Optional["DigitalFormGQLModel"] = strawberry.field(
        description="""Digital form where this field belongs""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["DigitalFormGQLModel"](fkey_field_name="form_id")
    )

    required: typing.Optional[bool] = strawberry.field(
        description="Indicates whether this field is mandatory.",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    order: typing.Optional[int] = strawberry.field(
        description="Order index to determine the field's position within its section.",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    computed: typing.Optional[int] = strawberry.field(
        description="""Indicates whether the field's value is computed automatically from other fields.
Probably alias for `formula is not None`""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    formula: typing.Optional[str] = strawberry.field(
        description="""A mathematical formula (as a string) for computing the field's value.
Example: "price * quantity" where "price" and "quantity" reference other fields.""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    type_id: typing.Optional[IDType] = strawberry.field(
        description="""Specifies the type of input (e.g., "text", "number", "date", "boolean", "select").""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    backend_formula: typing.Optional[str] = strawberry.field(
        description="""Specifies the backend payload constant(s).""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    flatten_formula: typing.Optional[str] = strawberry.field(
        description="""Specifies the operation on incomming data.""",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    @strawberry.field(
        description=""""Permissions for this form field""",
        name="permissions",
        permission_classes=[
            OnlyForAuthentized
        ]
    )
    async def permissions_(self, info: ApplicationInfo) -> typing.List["DigitalFormFieldPermissionGQLModel"]:
        from .DigitalFormFieldPermissionGQLModel import DigitalFormFieldPermissionGQLModel
        loader = DigitalFormFieldPermissionGQLModel.getLoader(info=info)
        db_rows = await loader.filter_by(form_field_id=self.id)
        return [DigitalFormFieldPermissionGQLModel.from_dataclass(row) for row in db_rows]

    @strawberry.field(
        description=""
    )
    async def section_permissions(self, info: ApplicationInfo) -> typing.List[
        DigitalFormSectionPermissionGQLModel
    ]:
        if self.form_section_id is None:
            return []
        
        from .DigitalFormSectionPermissionGQLModel import DigitalFormSectionPermissionGQLModel
        FormSectionPermissionService = info.ServiceCtx.Services.FormSectionPermissionService
        
        permissions = await FormSectionPermissionService.SectionPermissions(
            ctx=info.ServiceCtx,
            id=self.form_section_id,
            state_id=None,
            operation_id=None
        )

        return [
            DigitalFormSectionPermissionGQLModel.from_dataclass(row)
            for row in permissions
        ]
    
    @strawberry.field(
        description=""
    )
    async def form_permissions(self, info: ApplicationInfo) -> typing.List["DigitalFormPermissionGQLModel"]:
        if self.form_id is None:
            return []
        
        from .DigitalFormPermissionGQLModel import DigitalFormPermissionGQLModel
        FormPermissionService = info.ServiceCtx.Services.FormPermissionService
        permissions = await FormPermissionService.FormPermissions(
            ctx=info.ServiceCtx,
            id=self.form_id,
            state_id=None,
            operation_id=None,
        )

        return [
            DigitalFormPermissionGQLModel.from_dataclass(row)
            for row in permissions
        ]

@strawberry.type(
    description=""
)
class DigitalFormFieldQuery:
    digital_form_field_by_id: typing.Optional[DigitalFormFieldGQLModel] = strawberry.field(
        description="finds a form field by its id",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=DigitalFormFieldGQLModel.load_with_loader
    )

    digital_form_field_page: typing.List[DigitalFormFieldGQLModel] = strawberry.field(
        description="finds form fields by filter",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=PageResolver[DigitalFormFieldGQLModel](whereType=DigitalFormFieldInputFilter)
    )
    pass

from uoishelpers.resolvers import InputModelMixin, TreeInputStructureMixin
@strawberry.input(description="DigitalFormField insert parameter description")
class DigitalFormFieldInsertGQLModel(InputModelMixin):
    # type_id: IDType = strawberry.field(description="type id of the field")
    getLoader = DigitalFormFieldGQLModel.getLoader
    
    form_id: IDType = strawberry.field(
        description="form id where the field is placed"
    )
    form_section_id: IDType = strawberry.field(
        description="section id where the field is placed"
    )
    type_id: typing.Optional[IDType] = strawberry.field(
        description="id of the field type",
        default=None
    )
    id: typing.Optional[IDType] = strawberry.field(
        description="client side generated id", 
        default=None
        # default_factory=uuid.uuid4
    )
    name: typing.Optional[str] = strawberry.field(
        description="variable name", 
        default=None
    )
    label: typing.Optional[str] = strawberry.field(
        description="label - visual description", 
        default=None
    )
    label_en: typing.Optional[str] = strawberry.field(
        description="label - visual description", 
        default=None
    )
    description: typing.Optional[str] = strawberry.field(
        description="description - visual placeholder", 
        default=None
    )
    required: typing.Optional[bool] = strawberry.field(
        description="if the field is mandatory", 
        default=False
    )
    order: typing.Optional[int] = strawberry.field(
        description="field order for visual presentation", 
        default=0
    )
    computed: typing.Optional[int] = strawberry.field(
        description="statement of computation", 
        default=None
    )
    
    rbacobject_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None

@strawberry.input(description="DigitalFormField update parameter description")
class DigitalFormFieldUpdateGQLModel:
    id: IDType = strawberry.field(description="primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")
    name: typing.Optional[str] = strawberry.field(
        description="variable name", 
        default=strawberry.UNSET
    )
    label: typing.Optional[str] = strawberry.field(
        description="label - visual description", 
        default=strawberry.UNSET
    )
    label_en: typing.Optional[str] = strawberry.field(
        description="label - visual description", 
        default=strawberry.UNSET
    )
    description: typing.Optional[str] = strawberry.field(
        description="description - visual placeholder", 
        default=strawberry.UNSET
    )
    required: typing.Optional[bool] = strawberry.field(
        description="", 
        default=strawberry.UNSET
    )
    order: typing.Optional[int] = strawberry.field(
        description="", 
        default=strawberry.UNSET
    )
    computed: typing.Optional[int] = strawberry.field(
        description="", 
        default=strawberry.UNSET
    )
    type_id: typing.Optional[IDType] = strawberry.field(
        description="id of the field type",
        default=strawberry.UNSET
    )
    formula: typing.Optional[str] = strawberry.field(
        description="for client computation, usage depends on typeId", 
        default=strawberry.UNSET
    )
    backend_formula: typing.Optional[str] = strawberry.field(
        description="for backend computation, usage depends on typeId", 
        default=strawberry.UNSET
    )
    flatten_formula: typing.Optional[str] = strawberry.field(
        description="for client and backend computation, usage depends on typeId", 
        default=strawberry.UNSET
    )

    form_section_id: strawberry.Private[IDType] = strawberry.UNSET
    form_id: strawberry.Private[IDType] = strawberry.UNSET
    changedby_id: strawberry.Private[IDType] = None
    
    
@strawberry.input(description="DigitalFormField insert parameter description")
class DigitalFormFieldDeleteGQLModel:
    id: IDType = strawberry.field(description="primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")


# async def digital_form_field_insert_internal(self, info: ApplicationInfo, form_field: DigitalFormFieldInsertGQLModel):
#     return await Insert[DigitalFormFieldGQLModel].DoItSafeWay(info=info, entity=form_field)
@strawberry.interface(
    description="set of mutations"
)
class DigitalFormFieldMutations:
    from .DigitalFormGQLModel import DigitalFormGQLModel

    @strawberry.mutation(
        description="""Insert a DigitalFormField""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[InsertError, DigitalFormFieldGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[InsertError, DigitalFormFieldGQLModel](),
            RbacProviderExtension[InsertError, DigitalFormFieldGQLModel](),
            LoadDataExtension[InsertError, DigitalFormFieldGQLModel](
                getLoader=DigitalFormGQLModel.getLoader,
                primary_key_name="form_id"
            )
        ]
    )
    async def digital_form_field_insert(
        self,
        info: ApplicationInfo,
        form_field: typing.Annotated[
            DigitalFormFieldInsertGQLModel,
            strawberry.argument(
                description="form field attributes to be inserted"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[DigitalFormFieldGQLModel, InsertError[DigitalFormFieldGQLModel]]:
        DigitalFormFieldService = info.ServiceCtx.Services.FormFieldService 

        form_field.rbacobject_id = rbacobject_id

        return await DigitalFormFieldService.ExecuteServiceMethod(
            DigitalFormFieldService.Create(
                ctx=info.ServiceCtx,
                entity=form_field
            ),
            Error=DigitalFormFieldService.CreateErrorCallback(
                ErrorClass=InsertError[DigitalFormFieldGQLModel],
                code="bb1e0da7-c2e2-4e6b-becb-099b5d904425",
                location="digital_form_field_insert",
                _input=form_field
            ),
            OK=DigitalFormFieldGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="""Update a DigitalFormField""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, DigitalFormFieldGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[UpdateError, DigitalFormFieldGQLModel](),
            RbacProviderExtension[UpdateError, DigitalFormFieldGQLModel](),
            LoadDataExtension[UpdateError, DigitalFormFieldGQLModel]()
        ]
    )
    async def digital_form_field_update(
        self,
        info: ApplicationInfo,
        form_field: typing.Annotated[
            DigitalFormFieldUpdateGQLModel,
            strawberry.argument(
                description="form field attributes to be updated"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[DigitalFormFieldGQLModel, UpdateError[DigitalFormFieldGQLModel]]:
        DigitalFormFieldService = info.ServiceCtx.Services.FormFieldService

        return await DigitalFormFieldService.ExecuteServiceMethod(
            DigitalFormFieldService.Update(
                ctx=info.ServiceCtx,
                entity=form_field
            ),
            Error=DigitalFormFieldService.CreateErrorCallback(
                ErrorClass=UpdateError[DigitalFormFieldGQLModel],
                code="e2ad4f24-0654-4f73-8a16-74340ebcb375",
                location="digital_form_field_update",
                _input=form_field,
                _entity=DigitalFormFieldGQLModel.from_dataclass(db_row)
            ),
            OK=DigitalFormFieldGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="""Delete a DigitalFormField""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[DeleteError, DigitalFormFieldGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[DeleteError, DigitalFormFieldGQLModel](),
            RbacProviderExtension[DeleteError, DigitalFormFieldGQLModel](),
            LoadDataExtension[DeleteError, DigitalFormFieldGQLModel]()
        ]
    )
    async def digital_form_field_delete(
        self,
        info: ApplicationInfo,
        form_field: typing.Annotated[
            DigitalFormFieldDeleteGQLModel,
            strawberry.argument(
                description="id and lastchange of form field to be deleted"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[DigitalFormFieldGQLModel]]:
        DigitalFormFieldService = info.ServiceCtx.Services.FormFieldService

        return await DigitalFormFieldService.ExecuteServiceMethod(
            DigitalFormFieldService.Delete(
                ctx=info.ServiceCtx,
                entity=form_field
            ),
            Error=DigitalFormFieldService.CreateErrorCallback(
                ErrorClass=DeleteError[DigitalFormFieldGQLModel],
                code="7d404c14-dcf0-4790-a8da-565c818fc852",
                location="digital_form_field_delete",
                _input=form_field,
                _entity=DigitalFormFieldGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )