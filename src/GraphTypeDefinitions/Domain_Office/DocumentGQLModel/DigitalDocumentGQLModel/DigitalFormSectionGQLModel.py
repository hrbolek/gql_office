import asyncio
import dataclasses
import datetime
import typing
import strawberry
import uuid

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


from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType
from ....ApplicationInfo import ApplicationInfo

DigitalFormGQLModel = typing.Annotated["DigitalFormGQLModel", strawberry.lazy(".DigitalFormGQLModel")]
DigitalFormFieldGQLModel = typing.Annotated["DigitalFormFieldGQLModel", strawberry.lazy(".DigitalFormFieldGQLModel")]
DigitalFormFieldInputFilter = typing.Annotated["DigitalFormFieldInputFilter", strawberry.lazy(".DigitalFormFieldGQLModel")]
DigitalFormSectionPermissionGQLModel = typing.Annotated["DigitalFormSectionPermissionGQLModel", strawberry.lazy(".DigitalFormSectionPermissionGQLModel")]

@createInputs2
class DigitalFormSectionInputFilter:
    id: IDType = strawberry.field(description="primary key")
    label: str = strawberry.field(description="label for section")
    name: str = strawberry.field(description="name of section")
    label_en: str = strawberry.field(description="english label for section")
    description: str = strawberry.field(description="description of section")
    
    section_id: IDType
    form_id: IDType

@strawberry.federation.type(
    keys=["id"], description="""Represents a section (group) of a digital form.
Supports nested sections and repetition. Contains fields definition""")
class DigitalFormSectionGQLModel(BaseGQLModel):
    @classmethod
    def getLoader(cls, info: ApplicationInfo):
        return getLoadersFromInfo(info).DigitalFormSectionModel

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
        Get role type ids which have permissions for this form section in the given state. 
        If state_id is None, get role type ids which have permissions for this form section in any state.
        If there are no permissions defined for this form section, get permissions from the form.
        """
        FormSectionPermissionService = info.ServiceCtx.Services.FormSectionPermissionService
        result = await FormSectionPermissionService.Permissions(
            ctx=info.ServiceCtx,
            id=id,
            state_id=state_id,
            operation_id=operation_id
        )
        return result
        # from .DigitalFormSectionPermissionGQLModel import DigitalFormSectionPermissionGQLModel
        # loader = DigitalFormSectionPermissionGQLModel.getLoader(info=info)
        # db_rows = await loader.filter_by(form_section_id=id)
        # role_type_ids = set(
        #     row.role_type_id for row in db_rows 
        #     if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        # )
        # if role_type_ids:
        #     return role_type_ids
        # section_loader = cls.getLoader(info=info)
        # section_db_row = await section_loader.load(id)
        # assert section_db_row is not None, "Form section not found"
        # section_id = section_db_row.section_id
        # if section_id is not None:
        #     result = await cls.permissions(info=info, id=section_id, state_id=state_id)
        # else:
        #     form_id = section_db_row.form_id
        #     from .DigitalFormGQLModel import DigitalFormGQLModel
        #     result = await DigitalFormGQLModel.permissions(info=info, id=form_id, state_id=state_id)
        # print(f"DigitalFormSectionGQLModel.permissions: \nsection_id={id}, \nstate_id={state_id}, \noperation_id={operation_id} => \nrole_type_ids={result}")
        # return result

    name: typing.Optional[str] = strawberry.field(
        default=None,
        description="""name for reference, must be unique and must start with a capitalized letter""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    path: typing.Optional[str] = strawberry.field(
        description="aka materialized path",
        default=None,
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    label: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Label for display""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    label_en: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Label for display in english""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    description: typing.Optional[str] = strawberry.field(
        default=None,
        description="""Explanation of the form section""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    # section_id: strawberry.Private[IDType] = None
    # form_id: strawberry.Private[IDType] = None

    section_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="""Digital document form section parent id which this section belongs to""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    form_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="""Digital document form parent id which this section belongs to""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    form: typing.Optional[DigitalFormGQLModel] = strawberry.field(
        description="""Digital document form parent which this section belongs to""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver[DigitalFormGQLModel](fkey_field_name="form_id")
    )

    section: typing.Optional["DigitalFormSectionGQLModel"] = strawberry.field(
        description="""Digital document form section parent which this section belongs to""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["DigitalFormSectionGQLModel"](fkey_field_name="section_id")
    )

    # parent: typing.Optional["DigitalFormSectionGQLModel"] = strawberry.field(
    #     description="""Digital document form section parent which this section belongs to""",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ],
    #     resolver=ScalarResolver["DigitalFormSectionGQLModel"](fkey_field_name="parent_id")
    # )

    @strawberry.field(
        description=""""form section or document """,
        permission_classes=[
            OnlyForAuthentized
        ]
    )
    async def parent(self, info: ApplicationInfo) -> typing.Union["DigitalFormSectionGQLModel", DigitalFormGQLModel, None]:
        from .DigitalFormGQLModel import DigitalFormGQLModel

        futures = [DigitalFormGQLModel.load_with_loader(info=info, id=self.form_id), DigitalFormSectionGQLModel.load_with_loader(info=info, id=self.section_id)]
        [document, section] = await asyncio.gather(*futures)
        return document or section
    

    sections: typing.List["DigitalFormSectionGQLModel"] = strawberry.field(
        description="""Digital document form section children""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["DigitalFormSectionGQLModel"](fkey_field_name="section_id", whereType=DigitalFormSectionInputFilter)
    )

    fields: typing.List["DigitalFormFieldGQLModel"] = strawberry.field(
        description="""Digital document form section fields""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["DigitalFormFieldGQLModel"](fkey_field_name="form_section_id", whereType=DigitalFormFieldInputFilter)
    )

    order: typing.Optional[int] = strawberry.field(
        default=None,
        description="""Order of the section""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    repeatable_min: typing.Optional[int] = strawberry.field(
        default=None,
        description="""Minimum number of repetitions""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    repeatable_max: typing.Optional[int] = strawberry.field(
        default=None,
        description="""Maximum number of repetitions""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    repeatable: typing.Optional[bool] = strawberry.field(
        default=None,
        description="""Is section repeatable""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    # permissions_: typing.List["DigitalFormSectionPermissionGQLModel"] = strawberry.field(
    #     name="permissions",
    #     description="Permissions for this form section",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ],
    #     resolver=VectorResolver["DigitalFormSectionPermissionGQLModel"](fkey_field_name="form_section_id", whereType=None)
    # )
    
    @strawberry.field(
        description=""""form section or document """,
        name="permissions",
        permission_classes=[
            OnlyForAuthentized
        ]
    )
    async def permissions_(self, info: ApplicationInfo) -> typing.List["DigitalFormSectionPermissionGQLModel"]:
        from .DigitalFormSectionPermissionGQLModel import DigitalFormSectionPermissionGQLModel
        loader = DigitalFormSectionPermissionGQLModel.getLoader(info)
        db_rows = await loader.filter_by(form_section_id=self.id)
        return [DigitalFormSectionPermissionGQLModel.from_dataclass(row) for row in db_rows]
    
    

@strawberry.interface(
    description=""""""
)
class DigitalFormSectionQuery:
    digital_form_section_by_id: typing.Optional[DigitalFormSectionGQLModel] = strawberry.field(
        description="""Get a DigitalFormSection by id""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=DigitalFormSectionGQLModel.load_with_loader
    )

    digital_form_section_page: typing.List[DigitalFormSectionGQLModel] = strawberry.field(
        description="""Get a page of DigitalFormSections""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=PageResolver[DigitalFormSectionInputFilter](whereType=DigitalFormSectionInputFilter)
    )

from uoishelpers.resolvers import InputModelMixin, TreeInputStructureMixin
@strawberry.input(
    description="""DigitalFormSection insert mutation"""
)
class DigitalFormSectionInsertGQLModel(TreeInputStructureMixin):
    getLoader = DigitalFormSectionGQLModel.getLoader 

    form_id: IDType = strawberry.field(
        description="""DigitalForm id which the section will be part of"""
    )

    name: typing.Optional[str] = strawberry.field(
        description="""DigitalFormSection name""",
        default=None
    )
    label: typing.Optional[str] = strawberry.field(
        description="""DigitalFormSection label""",
        default=None
    )
    label_en: typing.Optional[str] = strawberry.field(
        description="""DigitalFormSection eng label""",
        default=None
    )
    description: typing.Optional[str] = strawberry.field(
        description="""DigitalFormSection description / explanation""",
        default=None
    )
    order: typing.Optional[int] = strawberry.field(
        description="""DigitalFormSection order""",
        default=None
    )

    section_id: typing.Optional[IDType] = strawberry.field(
        description="""DigitalFormSection master id""",
        default=None
    )
    
    id: typing.Optional[IDType] = strawberry.field(
        description="""DigitalFormSection id client generated""",
        default=None,
        # default_factory=lambda: uuid.uuid4()
    )

    repeatable_min: typing.Optional[int] = strawberry.field(
        description="""Minimum number of repetitions""",
        default=None
    )
    repeatable_max: typing.Optional[int] = strawberry.field(
        description="""Maximum number of repetitions""",
        default=None
    )
    repeatable: typing.Optional[bool] = strawberry.field(
        description="""Is section repeatable""",
        default=False
    )

    from .DigitalFormFieldGQLModel import DigitalFormFieldInsertGQLModel

    fields: typing.Optional[typing.List[DigitalFormFieldInsertGQLModel]] = strawberry.field(
        description="fields inside this section",
        default_factory=list
    )
    sections: typing.Optional[typing.List["DigitalFormSectionInsertGQLModel"]] = strawberry.field(
        description="sections inside this section",
        default_factory=list
    )

    path: strawberry.Private[str] = None

    rbacobject_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None

    # from ...utils import intoModel

# def from_FieldInputIntoFieldModel(info: ApplicationInfo, field):
#     from .DigitalFormFieldGQLModel import DigitalFormFieldGQLModel
#     FieldLoader = DigitalFormFieldGQLModel.getLoader(info=info)
#     FieldDBModel = FieldLoader.getModel()

#     result = {**strawberry.asdict(field)}
#     return FieldDBModel(**result)


# def from_SectionInputIntoSectionModel(info: ApplicationInfo, section: DigitalFormSectionInsertGQLModel) -> DigitalFormSectionGQLModel:
#     from .DigitalFormFieldGQLModel import DigitalFormFieldGQLModel
#     SectionLoader = DigitalFormSectionGQLModel.getLoader(info=info)
#     SectionDBModel = SectionLoader.getModel()
#     # FieldLoader = DigitalFormFieldGQLModel.getLoader(info=info)
#     # FieldDBModel = FieldLoader.getModel()
#     if section.id is None:
#         section.id = uuid.uuid4()
#     result = {**strawberry.asdict(section)}
#     sections = result.pop("sections", None)
#     fields = result.pop("fields", None)
#     if sections:
#         result["sections"] = [from_SectionInputIntoSectionModel(info, section) for section in sections]
#     if fields:
#         result["fields"] = [from_FieldInputIntoFieldModel(info, field) for field in fields]
#     return SectionDBModel(**result)
    
# async def digital_form_section_insert_internal(
#         self,
#         info: ApplicationInfo,
#         digital_form_section: DigitalFormSectionInsertGQLModel
#     ) -> typing.Union[DigitalFormSectionGQLModel, InsertError[DigitalFormSectionGQLModel]]:
#         from .DigitalFormFieldGQLModel import digital_form_field_insert_internal
#         error_msg = None

#         #TODO check what parent_id is

#         if digital_form_section.id is None:
#             digital_form_section.id = uuid.uuid4()
#         sections = digital_form_section.sections
#         fields = digital_form_section.fields
        
#         digital_form_section.sections = [from_SectionInputIntoSectionModel(info=info, section=section) for section in sections]
#         digital_form_section.fields = [from_FieldInputIntoFieldModel(info=info, field=field) for field in fields]

#         masterresult = await Insert[DigitalFormSectionGQLModel].DoItSafeWay(info=info, entity=digital_form_section)
#         # failed = getattr(masterresult, "failed", False)
#         # if failed:
#         #     error_msg = getattr(masterresult, "msg", None)
#         #     return InsertError[DigitalFormSectionGQLModel](msg=error_msg, _input=digital_form_section)

#         # for form_field in fields:
#         #     if form_field.id is None:
#         #         form_field.id = uuid.uuid4()
#         #     form_field.form_section_id = digital_form_section.id

#         # for form_field in fields:
#         #     form_field.form_id = digital_form_section.form_id
#         #     form_field.form_section_id = digital_form_section.id
#         #     result = await digital_form_field_insert_internal(self, info=info, form_field=form_field)
#         #     failed = getattr(result, "failed", False)
#         #     if failed:
#         #         error_msg = getattr(result, "msg", None)
#         #         break

#         # for form_section in sections:
#         #     if form_section.id is None:
#         #         form_section.id = uuid.uuid4()
            
#         #     result = await digital_form_section_insert_internal(self, info=info, digital_form_section=form_section)
#         #     failed = getattr(result, "failed", False)
#         #     if failed:
#         #         error_msg = getattr(result, "msg", None)
#         #         break

#         # if error_msg:
#         #     return InsertError[DigitalFormSectionGQLModel](msg=error_msg, _input=digital_form_section)
        
#         return masterresult

@strawberry.input(
    description="""DigitalFormSection update mutation"""
)
class DigitalFormSectionUpdateGQLModel:
    id: IDType = strawberry.field(
        description="""DigitalFormSection id"""
    )
    lastchange: datetime.datetime = strawberry.field(
        description="""DigitalFormSection lastchange"""
    )

    name: typing.Optional[str] = strawberry.field(
        description="""DigitalFormSection name""",
        default=strawberry.UNSET
    )
    label: typing.Optional[str] = strawberry.field(
        description="""visual label""",
        default=strawberry.UNSET
    )
    label_en: typing.Optional[str] = strawberry.field(
        description="""visual label in english""",
        default=strawberry.UNSET
    )
    description: typing.Optional[str] = strawberry.field(
        description="""detailed description""",
        default=strawberry.UNSET
    )
    order: typing.Optional[int] = strawberry.field(
        description="""parameter for ordering within siblings""",
        default=strawberry.UNSET
    )
    repeatable_min: typing.Optional[int] = strawberry.field(
        description="""Minimum number of repetitions""",
        default=strawberry.UNSET
    )
    repeatable_max: typing.Optional[int] = strawberry.field(
        description="""Maximum number of repetitions""",
        default=strawberry.UNSET
    )
    repeatable: typing.Optional[bool] = strawberry.field(
        description="""Is section repeatable""",
        default=strawberry.UNSET
    )

@strawberry.input(
    description="""DigitalFormSection delete mutation"""
)
class DigitalFormSectionDeleteGQLModel:
    id: IDType = strawberry.field(
        description="""DigitalFormSection id"""
    )
    lastchange: datetime.datetime = strawberry.field(
        description="""DigitalFormSection lastchange"""
    )



@strawberry.interface(
    description="""DigitalFormSection mutation"""
)
class DigitalFormSectionMutation:
    from .DigitalFormGQLModel import DigitalFormGQLModel

    @strawberry.mutation(
        description="""Insert a DigitalFormSection""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[InsertError, DigitalFormSectionGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[InsertError, DigitalFormSectionGQLModel](),
            RbacProviderExtension[InsertError, DigitalFormSectionGQLModel](),
            LoadDataExtension[InsertError, DigitalFormSectionGQLModel](
                getLoader=DigitalFormGQLModel.getLoader,
                primary_key_name="form_id"
            )
        ]
    )
    async def digital_form_section_insert(
        self,
        info: ApplicationInfo,
        digital_form_section: typing.Annotated[
            DigitalFormSectionInsertGQLModel,
            strawberry.argument(
                description="form section attributes, including fields to be inserted"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[DigitalFormSectionGQLModel, InsertError[DigitalFormSectionGQLModel]]:
        DigitalFormSectionService = info.ServiceCtx.Services.FormSectionService

        digital_form_section.rbacobject_id = rbacobject_id

        result = await DigitalFormSectionService.ExecuteServiceMethod(
            DigitalFormSectionService.Create(
                ctx=info.ServiceCtx,
                entity=digital_form_section
            ),
            Error=DigitalFormSectionService.CreateErrorCallback(
                ErrorClass=InsertError[DigitalFormSectionGQLModel],
                code="51d1858a-7605-4c52-b784-3d0fc62507c2",
                location="digital_form_section_insert",
                _input=digital_form_section
            ),
            OK=DigitalFormSectionGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="""Update a DigitalFormSection""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, DigitalFormSectionGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[UpdateError, DigitalFormSectionGQLModel](),
            RbacProviderExtension[UpdateError, DigitalFormSectionGQLModel](),
            LoadDataExtension[UpdateError, DigitalFormSectionGQLModel]()
        ]
    )
    async def digital_form_section_update(
        self,
        info: ApplicationInfo,
        digital_form_section: typing.Annotated[
            DigitalFormSectionUpdateGQLModel,
            strawberry.argument(
                description="form section attributes, to be updated"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[DigitalFormSectionGQLModel, UpdateError[DigitalFormSectionGQLModel]]:
        DigitalFormSectionService = info.ServiceCtx.Services.FormSectionService

        result = await DigitalFormSectionService.ExecuteServiceMethod(
            DigitalFormSectionService.Update(
                ctx=info.ServiceCtx,
                entity=digital_form_section
            ),
            Error=DigitalFormSectionService.CreateErrorCallback(
                ErrorClass=UpdateError[DigitalFormSectionGQLModel],
                code="94e0d3da-8e3f-4e7c-94c1-d243b3fa197b",
                location="digital_form_section_update",
                _input=digital_form_section,
                _entity=DigitalFormSectionGQLModel.from_dataclass(db_row)
            ),
            OK=DigitalFormSectionGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="""Delete a DigitalFormSection""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[DeleteError, DigitalFormSectionGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[DeleteError, DigitalFormSectionGQLModel](),
            RbacProviderExtension[DeleteError, DigitalFormSectionGQLModel](),
            LoadDataExtension[DeleteError, DigitalFormSectionGQLModel]()
        ]
    )
    async def digital_form_section_delete(
        self,
        info: ApplicationInfo,
        digital_form_section: typing.Annotated[
            DigitalFormSectionDeleteGQLModel,
            strawberry.argument(
                description="id and lastchange of form section to be deleted"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[DigitalFormSectionGQLModel]]:
        DigitalFormSectionService = info.ServiceCtx.Services.FormSectionService

        result = await DigitalFormSectionService.ExecuteServiceMethod(
            DigitalFormSectionService.Delete(
                ctx=info.ServiceCtx,
                entity=digital_form_section
            ),
            Error=DigitalFormSectionService.CreateErrorCallback(
                ErrorClass=DeleteError[DigitalFormSectionGQLModel],
                code="401a7272-9389-41ee-9e76-62047d9142f5",
                location="digital_form_section_delete",
                _input=digital_form_section,
                _entity=DigitalFormSectionGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )
        return result