import asyncio
import uuid
import dataclasses
import datetime
import typing
import strawberry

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
from uoishelpers.gqlpermissions.UserRoleProviderExtension import UserRoleProviderExtension
from uoishelpers.gqlpermissions.UserAccessControlExtension import UserAccessControlExtension
from uoishelpers.gqlpermissions.UserAbsoluteAccessControlExtension import UserAbsoluteAccessControlExtension

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType
from ....ApplicationInfo import ApplicationInfo
from ..DocumentInterfaceGQLModel import DocumentInterfaceGQLModel

DigitalFormSectionGQLModel = typing.Annotated["DigitalFormSectionGQLModel", strawberry.lazy(".DigitalFormSectionGQLModel")]
DigitalFormFieldGQLModel = typing.Annotated["DigitalFormFieldGQLModel", strawberry.lazy(".DigitalFormFieldGQLModel")]
DigitalFormSectionInputFilter = typing.Annotated["DigitalFormSectionInputFilter", strawberry.lazy(".DigitalFormSectionGQLModel")]
DigitalSubmissionGQLModel = typing.Annotated["DigitalSubmissionGQLModel", strawberry.lazy(".DigitalSubmissionGQLModel")]
DigitalSubmissionInputFilter = typing.Annotated["DigitalSubmissionInputFilter", strawberry.lazy(".DigitalSubmissionGQLModel")]
DigitalFormPermissionGQLModel = typing.Annotated["DigitalFormPermissionGQLModel", strawberry.lazy(".DigitalFormPermissionGQLModel")]

@createInputs2
class DigitalFormInputFilter:
    name: str = strawberry.field(description="name of the form", default=None)
    name_en: str = strawberry.field(description="english name of the form", default=None)
    description: str = strawberry.field(description="description, use case of the form", default=None)
    id: IDType = strawberry.field(description="primary key", default=None)
    parent_id: IDType = strawberry.field(description="parent of this form", default=None)

    sections: DigitalFormSectionInputFilter = strawberry.field(description="filter based on sections", default=None)


@strawberry.federation.type(
    keys=["id"], description="""Represents a digital form used to capture user input.
Defines the overall structure of the form it does not contain filled data."""
)
class DigitalFormGQLModel(BaseGQLModel, DocumentInterfaceGQLModel):
    @classmethod
    def getLoader(cls, info: ApplicationInfo):
        return getLoadersFromInfo(info).DigitalFormModel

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
        Returns set of role_type_ids, which have permission to do operation 
        defined by state_id in form defined by form_id
        """
        FormPermissionService = info.ServiceCtx.Services.FormPermissionService
        role_type_ids = await FormPermissionService.Permissions(
            ctx=info.ServiceCtx,
            id=id,
            state_id=state_id,
            operation_id=operation_id
        )
        return role_type_ids
    
        # from .DigitalFormPermissionGQLModel import DigitalFormPermissionGQLModel
        # loader = DigitalFormPermissionGQLModel.getLoader(info=info)
        # db_rows = await loader.filter_by(form_id=id)
        # role_type_ids = set(
        #     row.role_type_id for row in db_rows 
        #     if (row.role_type_id is not None) and (row.state_id == state_id or state_id is None)
        # )
        # print(f"DigitalFormGQLModel.permissions: \nform_id={id}, \nstate_id={state_id}, \noperation_id={operation_id} => \nrole_type_ids={role_type_ids}")
        # return role_type_ids
    
    @strawberry.field(
        description="""Digital Document sections""",
        permission_classes=[
            OnlyForAuthentized
        ],
    )
    async def sections(self, info: ApplicationInfo) -> typing.List["DigitalFormSectionGQLModel"]:
        from .DigitalFormSectionGQLModel import DigitalFormSectionGQLModel
        loader = DigitalFormSectionGQLModel.getLoader(info)
        db_rows = await loader.filter_by(form_id=self.id)
        #TODO optimize filtering at loader level
        results = (r for r in db_rows if r.section_id is None)
        # results = [r for r in db_rows]
        # print("DigitalFormGQLModel.sections", results)

        return (DigitalFormSectionGQLModel.from_dataclass(row) for row in results)

    @strawberry.field(
        description="""Digital Document sections regardless the deep of nesting""",
        permission_classes=[
            OnlyForAuthentized
        ],
    )
    async def all_sections(self, info: ApplicationInfo) -> typing.List["DigitalFormSectionGQLModel"]:
        from .DigitalFormSectionGQLModel import DigitalFormSectionGQLModel
        loader = DigitalFormSectionGQLModel.getLoader(info)
        db_rows = await loader.filter_by(form_id=self.id)
        return (DigitalFormSectionGQLModel.from_dataclass(row) for row in db_rows)

    @strawberry.field(
        description="Digital Document fields",
        permission_classes=[
            OnlyForAuthentized
        ]
    )
    async def fields(self, info: ApplicationInfo) -> typing.List["DigitalFormFieldGQLModel"]:
        from .DigitalFormFieldGQLModel import DigitalFormFieldGQLModel
        loader = DigitalFormFieldGQLModel.getLoader(info)
        db_rows = await loader.filter_by(form_id=self.id)
        return (
            DigitalFormFieldGQLModel.from_dataclass(row)
            for row in db_rows
        )
        pass
        
    # sections: typing.List["DigitalFormSectionGQLModel"] = strawberry.field(
    #     description="""Digital Document sections""",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ],
    #     resolver=VectorResolver["DigitalFormSectionGQLModel"](fkey_field_name="form_id", whereType=DigitalFormSectionInputFilter)
    # )

    # all_sections: typing.List["DigitalFormSectionGQLModel"] = strawberry.field(
    #     description="""Digital Document sections regadless structure of document (all subsections, nested sections, ...)""",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ],
    #     resolver=VectorResolver["DigitalFormSectionGQLModel"](fkey_field_name="form_id", whereType=DigitalFormSectionInputFilter)
    # )
    # @strawberry.field(
    #     description="""Digital Document sections""",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ]
    # )
    # async def sections(
    #     self, 
    #     info: ApplicationInfo,
    #     skip: typing.Annotated[typing.Optional[int], strawberry.argument(description="how many entities will be ignored")]=0, 
    #     limit: typing.Annotated[typing.Optional[int], strawberry.argument(description="how many entities will be taken")]=10, 
    #     orderby: typing.Annotated[typing.Optional[str], strawberry.argument(description="name of field which will determite the order")]=None, 
    #     where: typing.Annotated[typing.Optional[DigitalFormSectionInputFilter], strawberry.argument(description="filter")]=None,         
    # ) -> typing.List[DigitalFormSectionGQLModel]:
    #     from .DigitalFormSectionGQLModel import DigitalFormSectionGQLModel
    #     extendedfilter = {"form_id": self.id}
    #     loader = DigitalFormSectionGQLModel.getLoader(info=info)
    #     where = None if where is None else strawberry.asdict(where)
    #     results = await loader.page(
    #         skip=skip, 
    #         limit=limit, 
    #         orderby=orderby, 
    #         where=where, 
    #         extendedfilter=extendedfilter
    #     )
    #     return (DigitalFormSectionGQLModel.from_dataclass(result) for result in results)        
        


    submissions: typing.List["DigitalSubmissionGQLModel"] = strawberry.field(
        description="""Digital Document submissions""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=VectorResolver["DigitalSubmissionGQLModel"](fkey_field_name="form_id", whereType=DigitalSubmissionInputFilter)
    )


    @strawberry.field(
        description="""Permissions for sections in this form""",
        name="permissions",
        permission_classes=[
            OnlyForAuthentized
        ],
    )
    async def permissions_(self, info: ApplicationInfo) -> typing.List["DigitalFormPermissionGQLModel"]:
        from .DigitalFormPermissionGQLModel import DigitalFormPermissionGQLModel
        loader = DigitalFormPermissionGQLModel.getLoader(info)
        # print(f"DigitalFormGQLModel.permissions: loader={loader}, DBModel={loader.dbModel}, cls=DigitalFormPermissionGQLModel")
        # print(f"DigitalFormGQLModel.permissions: id={self.id}, {type(self.id)}")
        db_rows = await loader.filter_by(form_id=self.id)
        #TODO optimize filtering at loader level
        results = (r for r in db_rows if r.form_id is not None)
        return (DigitalFormPermissionGQLModel.from_dataclass(row) for row in results)
    

    # permissions: typing.List["DigitalFormPermissionGQLModel"] = strawberry.field(
    #     description="""Permissions for this form""",
    #     permission_classes=[
    #         OnlyForAuthentized
    #     ],
    #     resolver=VectorResolver["DigitalFormPermissionGQLModel"](fkey_field_name="form_id", whereType=None)
    # )

@strawberry.type(
    description=""""""
)
class DigitalFormQuery:
    digital_form_by_id: typing.Optional[DigitalFormGQLModel] = strawberry.field(
        description="""Get a DigitalForm by id""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=DigitalFormGQLModel.load_with_loader
    )

    digital_form_page: typing.List[DigitalFormGQLModel] = strawberry.field(
        description="""Get all DigitalForms with pagination""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=PageResolver["DigitalFormGQLModel"](whereType=DigitalFormInputFilter)
    )

from uoishelpers.resolvers import InputModelMixin, TreeInputStructureMixin

@strawberry.input(
    description="""DigitalForm insert mutation input type, can contain whole structure"""
)
class DigitalFormInsertGQLModel(InputModelMixin):
    getLoader = DigitalFormGQLModel.getLoader

    name: typing.Optional[str] = strawberry.field(
        description="""DigitalForm name""",
        default=None
    )
    name_en: typing.Optional[str] = strawberry.field(
        description="""DigitalForm eng name""",
        default=None
    )

    id: typing.Optional[IDType] = strawberry.field(
        description="""DigitalForm id client generated""",
        default=None
        # default_factory=uuid.uuid4
    )

    from .DigitalFormSectionGQLModel import DigitalFormSectionInsertGQLModel
    sections: typing.Optional[typing.List[DigitalFormSectionInsertGQLModel]] = strawberry.field(
        description="sections with fields and sections",
        default_factory=list
    )

    rbacobject_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None


@strawberry.input(
    description="""DigitalForm update mutation"""
)
class DigitalFormUpdateGQLModel:
    id: IDType = strawberry.field(
        description="""DigitalForm id"""
    )
    lastchange: datetime.datetime = strawberry.field(
        description="""DigitalForm lastchange"""
    )

    name: typing.Optional[str] = strawberry.field(
        description="""DigitalForm name""",
        default=strawberry.UNSET
    )
    name_en: typing.Optional[str] = strawberry.field(
        description="""DigitalForm eng name""",
        default=strawberry.UNSET
    )

@strawberry.input(
    description="""DigitalForm delete mutation"""
)
class DigitalFormDeleteGQLModel:
    id: IDType = strawberry.field(
        description="""DigitalForm id"""
    )
    lastchange: datetime.datetime = strawberry.field(
        description="""DigitalForm lastchange"""
    )


@strawberry.interface(
    description="""DigitalForm mutations"""
)
class DigitalFormMutation:
    @strawberry.mutation(
        description="""Insert a DigitalForm""",
        extensions=[
            UserAbsoluteAccessControlExtension[InsertError, DigitalFormGQLModel](
                roles=["superadmin"]
            ),
        ],
    )
    async def digital_form_insert(
        self,
        info: ApplicationInfo,
        digital_form: typing.Annotated[
            DigitalFormInsertGQLModel,
            strawberry.argument(
                description="full structure of the form, including sections and fields"
            )
        ],
        user_roles: typing.List[typing.Any],
    ) -> typing.Union[DigitalFormGQLModel, InsertError[DigitalFormGQLModel]]:
        DigitalFormService = info.ServiceCtx.Services.DigitalFormService

        result = await DigitalFormService.ExecuteServiceMethod(
            DigitalFormService.Create(
                ctx=info.ServiceCtx,
                entity=digital_form
            ),
            Error=DigitalFormService.CreateErrorCallback(
                ErrorClass=InsertError[DigitalFormGQLModel],
                code="8e8b7f9e-02e2-4c87-a2c6-0f17df8d8b6a",
                location="digital_form_insert",
                _input=digital_form
            ),
            OK=DigitalFormGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="""Update a DigitalForm""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[UpdateError, DigitalFormGQLModel](
                roles=[
                    "procesní administrátor"
                ]
            ),
            UserRoleProviderExtension[UpdateError, DigitalFormGQLModel](),
            RbacProviderExtension[UpdateError, DigitalFormGQLModel](),
            LoadDataExtension[UpdateError, DigitalFormGQLModel]()
        ]
    )
    async def digital_form_update(
        self,
        info: ApplicationInfo,
        digital_form: typing.Annotated[
            DigitalFormUpdateGQLModel,
            strawberry.argument(
                description="atributes of the form, which can be updated"
            )
        ],
        user_roles: typing.List[typing.Any],
        db_row: typing.Any,
        rbacobject_id: IDType
    ) -> typing.Union[DigitalFormGQLModel, UpdateError[DigitalFormGQLModel]]:
        DigitalFormService = info.ServiceCtx.Services.DigitalFormService

        result = await DigitalFormService.ExecuteServiceMethod(
            DigitalFormService.Update(
                ctx=info.ServiceCtx,
                entity=digital_form
            ),
            Error=DigitalFormService.CreateErrorCallback(
                ErrorClass=UpdateError[DigitalFormGQLModel],
                code="29d7cc82-4f9e-4703-b908-7fd31f73882d",
                location="digital_form_update",
                _input=digital_form,
                _entity=DigitalFormGQLModel.from_dataclass(db_row)
            ),
            OK=DigitalFormGQLModel.from_dataclass
        )
        return result

    @strawberry.mutation(
        description="""Delete a DigitalForm""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[DeleteError, DigitalFormGQLModel](
                roles=[
                    "procesní administrátor"
                ]
            ),
            UserRoleProviderExtension[DeleteError, DigitalFormGQLModel](),
            RbacProviderExtension[DeleteError, DigitalFormGQLModel](),
            LoadDataExtension[DeleteError, DigitalFormGQLModel]()
        ]
    )
    async def digital_form_delete(
        self,
        info: ApplicationInfo,
        digital_form: typing.Annotated[
            DigitalFormDeleteGQLModel,
            strawberry.argument(
                description="id and lastchange of the form, which will be deleted"
            )
        ],
        user_roles: typing.List[typing.Any],
        db_row: typing.Any,
        rbacobject_id: IDType
    ) -> typing.Optional[DeleteError[DigitalFormGQLModel]]:
        DigitalFormService = info.ServiceCtx.Services.DigitalFormService

        result = await DigitalFormService.ExecuteServiceMethod(
            DigitalFormService.Delete(
                ctx=info.ServiceCtx,
                entity=digital_form
            ),
            Error=DigitalFormService.CreateErrorCallback(
                ErrorClass=DeleteError[DigitalFormGQLModel],
                code="4c7024c0-7104-4a38-977e-e7ae3651dbec",
                location="digital_form_delete",
                _input=digital_form,
                _entity=DigitalFormGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )
        return result