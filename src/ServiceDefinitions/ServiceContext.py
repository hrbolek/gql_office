import dataclasses
import typing

from ..Dataloaders import LoaderMap

if typing.TYPE_CHECKING:
    from .Domain_Office.DocumentService.SubmissionService import SubmissionService as _SubmissionService
    from .Domain_Office.DocumentService.SubmissionSectionService import SubmissionSectionService as _SubmissionSectionService
    from .Domain_Office.DocumentService.SubmissionFieldService import SubmissionFieldService as _SubmissionFieldService
    
    from .Domain_Office.DocumentService.FormService import FormService as _FormService
    from .Domain_Office.DocumentService.FormSectionService import FormSectionService as _FormSectionService
    from .Domain_Office.DocumentService.FormFieldService import FormFieldService as _FormFieldService
    
    from .Domain_Office.DocumentService.FormPermissionService import FormPermissionService as _FormPermissionService
    from .Domain_Office.DocumentService.FormSectionPermissionService import FormSectionPermissionService as _FormSectionPermissionService
    from .Domain_Office.DocumentService.FormFieldPermissionService import FormFieldPermissionService as _FormFieldPermissionService

    from .Domain_Office.EventService.EventService import EventService as _EventService
    from .Domain_Office.EventService.EventFacilityReservationService import EventFacilityReservationService as _EventFacilityReservationService
    from .Domain_Office.EventService.EventInvitationService import EventInvitationService as _EventInvitationService
    from .Domain_Office.EventService.EventTypeService import EventTypeService as _EventTypeService

    from .Domain_Office.FacilityService.FacilityService import FacilityService as _FacilityService
    from .Domain_Office.FacilityService.FacilityTypeService import FacilityTypeService as _FacilityTypeService

    from .Domain_Office.RequestService.RequestService import RequestService as _RequestService
    from .Domain_Office.RequestService.RequestTypeService import RequestTypeService as _RequestTypeService

    from .Domain_UG.GroupService import GroupService as _GroupService
    from .Domain_UG.RBACService import RBACService as _RBACService

    pass

@dataclasses.dataclass(frozen=True)
class ServiceRegistry:

    @property
    def EventService(self) -> type["_EventService"]:
        from .Domain_Office.EventService.EventService import EventService
        return EventService

    @property
    def EventFacilityReservationService(self) -> type["_EventFacilityReservationService"]:
        from .Domain_Office.EventService.EventFacilityReservationService import EventFacilityReservationService
        return EventFacilityReservationService

    @property
    def EventInvitationService(self) -> type["_EventInvitationService"]:
        from .Domain_Office.EventService.EventInvitationService import EventInvitationService
        return EventInvitationService

    @property
    def EventTypeService(self) -> type["_EventTypeService"]:
        from .Domain_Office.EventService.EventTypeService import EventTypeService
        return EventTypeService


    @property
    def SubmissionService(self) -> type["_SubmissionService"]:
        from .Domain_Office.DocumentService.SubmissionService import SubmissionService
        return SubmissionService
    
    @property
    def SubmissionSectionService(self) -> type["_SubmissionSectionService"]:
        from .Domain_Office.DocumentService.SubmissionSectionService import SubmissionSectionService
        return SubmissionSectionService
    
    @property
    def SubmissionFieldService(self) -> type["_SubmissionFieldService"]:
        from .Domain_Office.DocumentService.SubmissionFieldService import SubmissionFieldService
        return SubmissionFieldService
    
    @property
    def FormService(self) -> type["_FormService"]:
        from .Domain_Office.DocumentService.FormService import FormService
        return FormService

    @property
    def DigitalFormService(self) -> type["_FormService"]:
        """Alias used by the DigitalForm resolvers."""
        from .Domain_Office.DocumentService.FormService import FormService
        return FormService
    
    @property
    def FormSectionService(self) -> type["_FormSectionService"]:
        from .Domain_Office.DocumentService.FormSectionService import FormSectionService
        return FormSectionService
    
    @property
    def FormFieldService(self) -> type["_FormFieldService"]:
        from .Domain_Office.DocumentService.FormFieldService import FormFieldService
        return FormFieldService

    @property
    def FormPermissionService(self) -> type["_FormPermissionService"]:
        from .Domain_Office.DocumentService.FormPermissionService import FormPermissionService
        return FormPermissionService

    @property
    def FormSectionPermissionService(self) -> type["_FormSectionPermissionService"]:
        from .Domain_Office.DocumentService.FormSectionPermissionService import FormSectionPermissionService
        return FormSectionPermissionService

    @property
    def FormFieldPermissionService(self) -> type["_FormFieldPermissionService"]:
        from .Domain_Office.DocumentService.FormFieldPermissionService import FormFieldPermissionService
        return FormFieldPermissionService

    @property
    def FacilityService(self) -> type["_FacilityService"]:
        from .Domain_Office.FacilityService.FacilityService import FacilityService
        return FacilityService

    @property
    def FacilityTypeService(self) -> type["_FacilityTypeService"]:
        from .Domain_Office.FacilityService.FacilityTypeService import FacilityTypeService
        return FacilityTypeService

    @property
    def RequestService(self) -> type["_RequestService"]:
        from .Domain_Office.RequestService.RequestService import RequestService
        return RequestService

    @property
    def RequestTypeService(self) -> type["_RequestTypeService"]:
        from .Domain_Office.RequestService.RequestTypeService import RequestTypeService
        return RequestTypeService

    @property
    def GroupService(self) -> type["_GroupService"]:
        from .Domain_UG.GroupService import GroupService
        return GroupService

    @property
    def RBACService(self) -> type["_RBACService"]:
        from .Domain_UG.RBACService import RBACService
        return RBACService

    pass


SERVICES = ServiceRegistry()

@dataclasses.dataclass
class ServiceContext:
    # sem pride cokoliv, co chcete mit k dispozici v resolverech a mutacich, napr. dataloadery, informace o prihlasenem uzivateli, atd.
    # vsechny tyto informace budou dostupne v resolverech a mutacich pres info.context
    # info.context je instance teto tridy, tedy ServiceContext
    # pokud budete chtit mit v resolverech a mutacich pristup k dataloaderum, muzete do teto tridy pridat property "loaders" a tam dat svoje dataloadery
    # pak se k nim dostanete v resolverech a mutacich pres info.context.loaders


    loaders: LoaderMap
    user: typing.Any = None
    ug_client: typing.Callable[..., typing.Awaitable[typing.Any]] = None
    request: typing.Any = None
    session: typing.Any = None

    Services: ServiceRegistry = SERVICES

    # uoishelpers helpers commonly expect info.context to behave like a dict
    # with at least the key "loaders". Keeping these methods lets us pass a
    # typed ServiceContext directly as Strawberry context.
    @property
    def context(self) -> "ServiceContext":
        """``uoishelpers`` input models call ``info.context``; expose self."""
        return self

    def __getitem__(self, key: str) -> typing.Any:
        return getattr(self, key)

    def get(self, key: str, default: typing.Any = None) -> typing.Any:
        return getattr(self, key, default)

    def __contains__(self, key: str) -> bool:
        return hasattr(self, key)
    

