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
from uoishelpers.gqlpermissions.LoadDataExtension import LoadDataExtension
from uoishelpers.gqlpermissions.RbacProviderExtension import RbacProviderExtension
from uoishelpers.gqlpermissions.RbacInsertProviderExtension import RbacInsertProviderExtension
from uoishelpers.gqlpermissions.UserRoleProviderExtension import UserRoleProviderExtension
from uoishelpers.gqlpermissions.UserAccessControlExtension import UserAccessControlExtension
from uoishelpers.gqlpermissions.UserAbsoluteAccessControlExtension import UserAbsoluteAccessControlExtension
from uoishelpers.gqlpermissions.StatefulPermissionAccessControlExtension import StatefulPermissionAccessControlExtension

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType
from ....ApplicationInfo import ApplicationInfo

DigitalFormFieldGQLModel = typing.Annotated["DigitalFormFieldGQLModel", strawberry.lazy(".DigitalFormFieldGQLModel")]
DigitalSubmissionGQLModel = typing.Annotated["DigitalSubmissionGQLModel", strawberry.lazy(".DigitalSubmissionGQLModel")]
DigitalSubmissionSectionGQLModel = typing.Annotated["DigitalSubmissionSectionGQLModel", strawberry.lazy(".DigitalSubmissionSectionGQLModel")]
StateGQLModel = typing.Annotated["StateGQLModel", strawberry.lazy("src.GraphTypeDefinitions.Domain_UG.StateGQLModel")]

DigitalSubmissionInputFilter_ = typing.Annotated["DigitalSubmissionInputFilter", strawberry.lazy(".DigitalSubmissionGQLModel")]
@createInputs
@dataclasses.dataclass
class DigitalSubmissionFieldInputFilter:
    name: str
    name_en: str
    description: str
    id: IDType
    state_id: IDType
    field_id: IDType
    section_id: IDType
    submission_id: IDType

    from .DigitalFormFieldGQLModel import DigitalFormFieldInputFilter
    form_field: DigitalFormFieldInputFilter
    from .DigitalSubmissionSectionGQLModel import DigitalSubmissionSectionInputFilter
    submission_section: DigitalSubmissionSectionInputFilter
    # from .DigitalSubmissionGQLModel import DigitalSubmissionInputFilter
    # # submission: DigitalSubmissionInputFilter_
    # submission: DigitalSubmissionInputFilter



@strawberry.federation.type(
    keys=["id"], description="""Represents a response for a specific submission field within a submission.
Links the user's provided value with the corresponding submission field."""
)
class DigitalSubmissionFieldGQLModel(BaseGQLModel):
    @classmethod
    def getLoader(cls, info: ApplicationInfo):
        return getLoadersFromInfo(info).DigitalSubmissionFieldModel

    @classmethod
    async def permissions(
        cls, 
        *,
        info: ApplicationInfo, 
        source: "DigitalSubmissionFieldGQLModel",
        operation_id: typing.Optional[IDType] = None,
        **kwargs
    ) -> typing.Set[IDType]:
        from .DigitalFormFieldGQLModel import DigitalFormFieldGQLModel
        result = await DigitalFormFieldGQLModel.permissions(
            info=info,
            id=source.field_id,
            state_id=source.state_id,
            operation_id=operation_id
        )
        return result

    path: typing.Optional[str] = strawberry.field(
        description="aka materialized path",
        permission_classes=[
            OnlyForAuthentized
        ]
    )
    
    value: typing.Optional[str] = strawberry.field(
        description="""Digital Field Response value typed by a user""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            StatefulPermissionAccessControlExtension.read()
        ]
    )

    field_id: typing.Optional[IDType] = strawberry.field(
        description="""Digital Field id""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    submission_id: typing.Optional[IDType] = strawberry.field(
        description="""Submission id for this field""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    section_id: typing.Optional[IDType] = strawberry.field(
        description="""Digital Submission Section id which is this field is associated to""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    field: typing.Optional['DigitalFormFieldGQLModel'] = strawberry.field(
        description="""Digital Field""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["DigitalFormFieldGQLModel"](fkey_field_name="field_id")
    )

    section: typing.Optional['DigitalSubmissionSectionGQLModel'] = strawberry.field(
        description="""Digital Submission Section which is this field is associated to""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["DigitalSubmissionSectionGQLModel"](fkey_field_name="section_id")
    )

    state_id: typing.Optional[IDType] = strawberry.field(
        description="""State id of this field""",
        permission_classes=[
            OnlyForAuthentized
        ]
    )

    state: typing.Optional['StateGQLModel'] = strawberry.field(
        description="""State of this field""",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=ScalarResolver["StateGQLModel"](fkey_field_name="state_id")
    )

@strawberry.federation.type(description="")
class SubmissionFieldQuery:

    digital_submission_field_by_id: typing.Optional[DigitalSubmissionFieldGQLModel] = strawberry.field(
        description="Submission field by its id",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=DigitalSubmissionFieldGQLModel.load_with_loader
    )

    digital_submission_field_page: typing.List[DigitalSubmissionFieldGQLModel] = strawberry.field(
        description="return list of Submission fields",
        permission_classes=[
            OnlyForAuthentized
        ],
        resolver=PageResolver[DigitalSubmissionFieldGQLModel](whereType=DigitalSubmissionFieldInputFilter)
    )

from uoishelpers.resolvers import InputModelMixin, TreeInputStructureMixin

@strawberry.input(description="DigitalFormField insert parameter description")
class DigitalSubmissionFieldInsertGQLModel(InputModelMixin):
    getLoader = DigitalSubmissionFieldGQLModel.getLoader
    field_id: IDType = strawberry.field(
        description="link to the form field"
        )
    section_id: IDType = strawberry.field(
        description="section id where the field is placed"
        )
    submission_id: IDType = strawberry.field(
        description="submission id where the field is placed"
        )
    id: typing.Optional[IDType] = strawberry.field(
        description="client side generated id", 
        default=None
        )
    value: typing.Optional[str] = strawberry.field(
        description="value of the field", 
        default=None
        )
    state_id: typing.Optional[IDType] = strawberry.field(
        description="client side generated id", 
        default=None
        )
    # value: typing.Optional[str] = strawberry.field(
    #     description="field value", 
    #     default=None
    #     )
    path: strawberry.Private[str] = None
    state_id: strawberry.Private[IDType] = None 
    rbacobject_id: strawberry.Private[IDType] = None
    createdby_id: strawberry.Private[IDType] = None
    
@strawberry.input(description="DigitalSubmissionField update parameter description")
class DigitalSubmissionFieldUpdateGQLModel:
    id: IDType = strawberry.field(description="primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")
    value: typing.Optional[str] = strawberry.field(description="value of the field", default=strawberry.UNSET)
    type_id: typing.Optional[IDType] = strawberry.field(description="type id of the field", default=strawberry.UNSET)
    
@strawberry.input(description="DigitalSubmissionField insert parameter description")
class DigitalSubmissionFieldDeleteGQLModel:
    id: IDType = strawberry.field(description="primary key")
    lastchange: datetime.datetime = strawberry.field(description="timestamp for concurrent update")

# def field_into_dbmodel(self, info: ApplicationInfo, submission_field: DigitalSubmissionFieldInsertGQLModel):
#     loader = DigitalSubmissionFieldGQLModel.getLoader(info)
#     Model = loader.getModel()
#     submission_field_dict = strawberry.asdict(submission_field)
#     result = Model(**submission_field_dict)
#     return result


# async def digital_submission_field_insert_internal(self, info: ApplicationInfo, submission_field: DigitalSubmissionFieldInsertGQLModel):
#     return await Insert[DigitalSubmissionFieldGQLModel].DoItSafeWay(info=info, entity=submission_field)


@strawberry.interface(
    description="Digital submission mutations"
)
class DigitalSubmissionFieldMutation:
    from .DigitalSubmissionGQLModel import DigitalSubmissionGQLModel

    @strawberry.mutation(
        description="""Insert a DigitalSubmissionField""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[InsertError, DigitalSubmissionFieldGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[InsertError, DigitalSubmissionFieldGQLModel](),
            RbacProviderExtension[InsertError, DigitalSubmissionFieldGQLModel](),
            LoadDataExtension[InsertError, DigitalSubmissionFieldGQLModel](
                getLoader=DigitalSubmissionGQLModel.getLoader,
                primary_key_name="submission_id"
            )
        ]
    )
    async def digital_submission_field_insert(
        self,
        info: ApplicationInfo,
        submission_field: typing.Annotated[
            DigitalSubmissionFieldInsertGQLModel,
            strawberry.argument(
                description="submission field attributes, to be inserted"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalSubmissionFieldGQLModel,
        InsertError[DigitalSubmissionFieldGQLModel]
    ]:
        SubmissionFieldService = info.ServiceCtx.Services.SubmissionFieldService

        return await SubmissionFieldService.ExecuteServiceMethod(
            SubmissionFieldService.Create(
                ctx=info.ServiceCtx,
                entity=submission_field
            ),
            Error=SubmissionFieldService.CreateErrorCallback(
                ErrorClass=InsertError[DigitalSubmissionFieldGQLModel],
                code="59cf7499-3e9f-4e78-a0f0-469fa857fbdb",
                location="digital_submission_field_insert",
                _input=submission_field
            ),
            OK=DigitalSubmissionFieldGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="""Update a DigitalSubmissionField""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            StatefulPermissionAccessControlExtension[
                UpdateError,
                DigitalSubmissionFieldGQLModel
            ].write(),
            UserRoleProviderExtension[UpdateError, DigitalSubmissionFieldGQLModel](),
            RbacProviderExtension[UpdateError, DigitalSubmissionFieldGQLModel](),
            LoadDataExtension[UpdateError, DigitalSubmissionFieldGQLModel]()
        ]
    )
    async def digital_submission_field_update(
        self,
        info: ApplicationInfo,
        submission_field: typing.Annotated[
            DigitalSubmissionFieldUpdateGQLModel,
            strawberry.argument(
                description="submission field attributes, to be updated"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[
        DigitalSubmissionFieldGQLModel,
        UpdateError[DigitalSubmissionFieldGQLModel]
    ]:
        SubmissionFieldService = info.ServiceCtx.Services.SubmissionFieldService
        if isinstance(submission_field.id, str):
            submission_field.id = uuid.UUID(submission_field.id)  
        return await SubmissionFieldService.ExecuteServiceMethod(
            SubmissionFieldService.Update(
                ctx=info.ServiceCtx,
                entity=submission_field
            ),
            Error=SubmissionFieldService.CreateErrorCallback(
                ErrorClass=UpdateError[DigitalSubmissionFieldGQLModel],
                code="c026fd20-6dbf-477a-88c6-505ad88a1619",
                location="digital_submission_field_update",
                _input=submission_field,
                _entity=DigitalSubmissionFieldGQLModel.from_dataclass(db_row)
            ),
            OK=DigitalSubmissionFieldGQLModel.from_dataclass
        )

    @strawberry.mutation(
        description="""Delete a DigitalSubmissionField""",
        permission_classes=[
            OnlyForAuthentized
        ],
        extensions=[
            UserAccessControlExtension[DeleteError, DigitalSubmissionFieldGQLModel](
                roles=[
                    "procesní administrátor",
                ]
            ),
            UserRoleProviderExtension[DeleteError, DigitalSubmissionFieldGQLModel](),
            RbacProviderExtension[DeleteError, DigitalSubmissionFieldGQLModel](),
            LoadDataExtension[DeleteError, DigitalSubmissionFieldGQLModel]()
        ]
    )
    async def digital_submission_field_delete(
        self,
        info: ApplicationInfo,
        submission_field: typing.Annotated[
            DigitalSubmissionFieldDeleteGQLModel,
            strawberry.argument(
                description="id and lastchange of submission field, to be deleted"
            )
        ],
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[DigitalSubmissionFieldGQLModel]]:
        SubmissionFieldService = info.ServiceCtx.Services.SubmissionFieldService

        return await SubmissionFieldService.ExecuteServiceMethod(
            SubmissionFieldService.Delete(
                ctx=info.ServiceCtx,
                entity=submission_field
            ),
            Error=SubmissionFieldService.CreateErrorCallback(
                ErrorClass=DeleteError[DigitalSubmissionFieldGQLModel],
                code="a6dd60c8-1fdb-4e92-943d-f587e274b86d",
                location="digital_submission_field_delete",
                _input=submission_field,
                _entity=DigitalSubmissionFieldGQLModel.from_dataclass(db_row)
            ),
            OK=lambda result: None
        )