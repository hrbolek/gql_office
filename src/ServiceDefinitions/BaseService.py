import inspect
import uuid
import datetime
import typing
import sqlalchemy
import traceback
from uoishelpers.dataloaders.IDLoader import IDLoader

from .ServiceContext  import ServiceContext

T = typing.TypeVar("T", bound=IDLoader)

class ServiceExceptionWithCode(Exception):
    def __init__(self, msg: str, code: typing.Union[str, int] = "unknown"):
        super().__init__(msg)
        self.code = code

class BaseCreateProtocol(typing.Protocol):
    id: uuid.UUID
    
    rbacobject_id: uuid.UUID
    createdby_id: uuid.UUID

class TreeCreateProtocol(typing.Protocol):
    id: uuid.UUID
    path: str
    parent_id: uuid.UUID
    children: list[typing.Self]
    rbacobject_id: uuid.UUID
    createdby_id: uuid.UUID

class BaseUpdateProtocol(typing.Protocol):
    id: uuid.UUID
    lastchange: datetime.datetime
    
    rbacobject_id: uuid.UUID
    changedby_id: uuid.UUID

class BaseDeleteProtocol(typing.Protocol):
    id: uuid.UUID
    lastchange: datetime.datetime
    
    rbacobject_id: uuid.UUID


async def maybe_await(value):
    if inspect.isawaitable(value):
        return await value
    return value


def filter_kwargs_for_callable(callable_, kwargs: dict):
    target = callable_
    if inspect.isclass(callable_):
        target = callable_.__init__

    signature = inspect.signature(target)
    parameters = signature.parameters

    accepts_kwargs = any(
        p.kind == inspect.Parameter.VAR_KEYWORD
        for p in parameters.values()
    )

    if accepts_kwargs:
        return kwargs

    return {
        key: value
        for key, value in kwargs.items()
        if key in parameters
    }

class BaseService(typing.Generic[T]):

    @classmethod
    async def getLoader(cls, ctx) -> T:
        # return T
        raise NotImplementedError("getLoader method must be implemented by subclass of BaseService")
    
    @classmethod
    def EnsureId(cls, ctx, entity: BaseCreateProtocol) -> BaseCreateProtocol:
        if entity.id is None:
            entity.id = uuid.uuid4()
        return entity
    
    @classmethod
    async def Model(cls, ctx, **attributes) -> typing.Any:
        loader = await cls.getLoader(ctx)
        model = loader.getModel()(**attributes)
        return model
    
    @classmethod
    async def Create(cls, ctx: ServiceContext, entity, extraAttributes=None) -> typing.Any:
        extraAttributes = extraAttributes or {}
        loader = await cls.getLoader(ctx)
        result = await loader.insert(entity=entity, extraAttributes=extraAttributes)
        return result
        
    @classmethod
    async def ReadById(cls, ctx: ServiceContext, id) -> typing.Any:
        loader = await cls.getLoader(ctx)
        result = await loader.load(id)
        return result
    
    @classmethod
    async def ReadPage(
        cls, 
        ctx: ServiceContext, 
        skip: int = 0, 
        limit: int = 10, 
        where: typing.Any = None,
        orderby: str = None,
        desc: bool = None,
        extendedfilter: dict= None
    ) -> list[typing.Any]:
        loader = await cls.getLoader(ctx)
        result = await loader.page(
            skip=skip, 
            limit=limit, 
            where=where,
            orderby=orderby,
            desc=desc,
            extendedfilter=extendedfilter
        )
        return result
    
    @classmethod
    async def Update(cls, ctx: ServiceContext, entity, extraValues=None) -> typing.Any:
        extraValues = extraValues or {}
        loader = await cls.getLoader(ctx)
        
        result = await loader.update(entity=entity, extraValues=extraValues)
        print(f"BaseService.Update\nsource={entity}\nresult={result}", entity.id, type(entity.id))
        return result
    
    @classmethod
    async def Delete(cls, ctx: ServiceContext, entity) -> typing.Any:
        loader = await cls.getLoader(ctx)
        result = await loader.delete(entity.id)
        return result

    @classmethod
    async def ExecuteServiceMethod(
        cls,
        coroutine,
        *,
        Error,
        OK=lambda result: result,
    ):
        """
Spustí zadanou asynchronní corutinu a sjednotí zpracování výsledků i chyb.

Metoda obaluje volání asynchronní služby (`coroutine`) a zajišťuje:
- předání úspěšného výsledku callbacku `OK`,
- zachycení databázových chyb (`SQLAlchemyError`),
- zachycení doménových chyb (`ServiceExceptionWithCode`),
- zachycení neočekávaných výjimek včetně informace o místě vzniku.

Args:
    coroutine:
        Awaitable objekt nebo coroutine určená ke spuštění.

    Error:
        Callback volaný při chybě.
        Callback může být synchronní i asynchronní a přijímá pojmenované argumenty
        podle typu chyby (`msg`, `exception`, `exception_type`, `code`, `filename`, `lineno`).

    OK:
        Callback volaný při úspěšném dokončení.
        Výchozí implementace vrací původní výsledek bez úprav.
        Callback přijímá argument `result`.

Returns:
    Výsledek callbacku `OK` při úspěchu nebo callbacku `Error` při chybě.

Handled exceptions:
    sqlalchemy.exc.SQLAlchemyError:
        Databázová chyba obsahující SQLAlchemy specifické informace.

    ServiceExceptionWithCode:
        Aplikační/doménová chyba s vlastním kódem.

    Exception:
        Obecná neočekávaná výjimka. Součástí odpovědi je také
        soubor a číslo řádku, kde chyba vznikla.

Examples:
    return await EventTypeService.ExecuteServiceMethod(

        EventTypeService.Update(
            ctx=info.ServiceCtx,
            entity=event_type
        ),
        Error=EventTypeService.CreateErrorCallback(
            ErrorClass=UpdateError[EventTypeGQLModel],
            code="737a0c8e-62a5-46a2-90ab-c853e1c09798",
            location="event_type_update",
            _input=event_type,
            _entity=EventTypeGQLModel.load_with_loader(info=info, id=event_type.id)
        ),
        OK=EventTypeGQLModel.from_dataclass
    )
        
"""
        try:
            result = await coroutine
            return await cls.call_callback(OK, result)

        except sqlalchemy.exc.SQLAlchemyError as e:
            return await cls.call_callback(
                Error,
                msg=f"Database error: {e} code({getattr(e, 'code', 'unknown')})",
                exception=e,
                code = getattr(e, 'code', 'unknown')
            )

        except ServiceExceptionWithCode as e:
            return await cls.call_callback(
                Error,
                msg=f"Service error: {e} code({e.code})",
                exception=e,
                code=e.code,
            )

        except Exception as e:
            print(f"ERR\tresult = {result}")
            print(f"ERR\tOK = {OK}")
            print(f"ERR\tError = {Error}")
            for origin in traceback.extract_tb(e.__traceback__):
                print(f"ERR\t{origin.filename}:{origin.lineno}")

            origin = traceback.extract_tb(e.__traceback__)[-1]
            code = getattr(e, "code", "unknown")

            return await cls.call_callback(
                Error,
                msg=f"{origin.filename}:{origin.lineno} => {type(e).__name__}: {e} code({code})",
                exception=e,
                filename=origin.filename,
                lineno=origin.lineno,
                code=code,
            )

    @classmethod
    async def call_callback(cls, callback, *args, **kwargs):
        print(f"call_callback\n{args}\n{kwargs}")
        safe_kwargs = filter_kwargs_for_callable(callback, kwargs)
        result = callback(*args, **safe_kwargs)
        return await maybe_await(result)

    @classmethod
    async def CreateError(
        cls,
        *,
        ErrorClass,
        code,
        location,
        msg,
        _input=None,
        _entity=None,
        exception=None,
        filename=None,
        lineno=None,
        extraParams=None,
    ):
        _entity=await maybe_await(
            _entity() if callable(_entity) else _entity
        )
        location_text = location if filename is None or lineno is None else f"{location} (File {filename}, line {lineno})"
        params = {
            "code": code,
            "location": location_text,
            "msg": msg,
            "_input": _input,
            "_entity": _entity,
            **(extraParams or {}),
        }

        safe_params = filter_kwargs_for_callable(ErrorClass, params)
        return ErrorClass(**safe_params)
        
    @classmethod
    def CreateErrorCallback(
        cls,
        *,
        ErrorClass,
        **predefinedParams
    ):
        async def result(**args):
            allParams = {
                **predefinedParams,
                **args
            }
            return await cls.CreateError(
                ErrorClass=ErrorClass,
                **allParams)
        return result