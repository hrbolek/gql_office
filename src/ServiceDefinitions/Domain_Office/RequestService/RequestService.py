import typing
import uuid
from uoishelpers.dataloaders.IDLoader import IDLoader

from ...BaseService import BaseService, ServiceContext, BaseCreateProtocol, BaseUpdateProtocol
from ....DBDefinitions import RequestModel

class RequestCreateProtocol(BaseCreateProtocol):
    request_type_id: uuid.UUID

    name: str
    name_en: str

class RequestCreateForProtocol(RequestCreateProtocol):
    user_id: uuid.UUID

class RequestChangeState(BaseUpdateProtocol):
    target_state_id: uuid.UUID
    msg: str


class RequestService(BaseService[IDLoader[RequestModel]]):

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[RequestModel]:
        return ctx.loaders.RequestModel

    @classmethod
    async def Create(cls, ctx: ServiceContext, request: RequestCreateProtocol) -> RequestModel:
        from ...BaseOuterService import BaseOuterService
        from .RequestTypeService import RequestTypeService
        from ..DocumentService.SubmissionService import SubmissionService

        actinguser = ctx.user
        user_id = uuid.UUID(actinguser["id"])
        gqlClient = ctx.ug_client

        from ...Domain_UG.RBACService import RBACService
        rbacobject = await RBACService.Create(
            ctx=ctx,
            masterrbacobject_id=request.rbacobject_id,
            name=f"RBAC: {request.name}",
            roles=[
                {
                    # TODO place here roletype "Zadatel"
                    "roletypeId": "b8dcb508-77a5-4385-bba6-ba55f4ecbeeb", # superadmin
                    # TODO place here current user
                    "userId": "51d101a0-81f1-44ca-8366-6cf51432e8d6", # Zdenka
                    # "groupId": child_rbacobject_id, # doplni se v Service
                    "startdate": "2026-01-01T00:01:01",
                    "enddate": None
                }
            ]
        )
        request.rbacobject_id = uuid.UUID(rbacobject.get("id"))

        form_definition = await RequestTypeService.LoadFormDefinition(ctx, requesttype_id=request.request_type_id)

        form_id = form_definition.get("form_id")
        form_section_map = form_definition.get("form_section_map")
        state_id = None
        submission = await SubmissionService.Model(
            id = uuid.uuid4(),
            name = f"Form: {request.name}",
            form_id = form_id,
            rbacobject_id = request.rbacobject_id,
            createdby_id = user_id,
            state_id = state_id,
            sections = list(form_section_map.values())
        )

        # result = await SubmissionService.Create(ctx, submission=submission)
        result = await BaseService.Create(
            ctx=ctx,
            active_submission = submission,
            rbacobject_id = request.rbacobject_id,
            state = state_id,
        )
        return result

    async def CreateFor(cls, ctx: ServiceContext, request: RequestCreateForProtocol) -> RequestModel:
        pass

    async def MoveToState(cls, ctx: ServiceContext, request: RequestChangeState) -> RequestModel:
        from ..DocumentService.SubmissionService import SubmissionService
        pass