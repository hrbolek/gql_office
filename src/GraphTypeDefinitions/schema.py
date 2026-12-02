"""Consumer subgraph schema.

``gql_office`` is a consumer of the ``gql_ug`` identity provider: the acting
user is resolved by ``uoishelpers.schema.WhoAmIExtension``, which forwards the
JWT to ``GQLUG_ENDPOINT_URL``. There is no local ``readonlyschema`` because this
subgraph does not own the ``me`` query.
"""

import datetime

import strawberry
from uoishelpers.gqlpermissions import RBACObjectGQLModel
from uoishelpers.schema import WhoAmIExtension

from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel
from src.GraphTypeDefinitions.Domain_UG.StateGQLModel import StateGQLModel
from src.GraphTypeDefinitions.schema_factory import create_schema

schema = create_schema(
    identity_extension=WhoAmIExtension,
    scalar_map={
        datetime.timedelta: strawberry.scalar(
            name="timedelta",
            serialize=lambda v: v.total_seconds() / 60,
            parse_value=lambda v: datetime.timedelta(minutes=v),
        ),
    },
    extra_types=[RBACObjectGQLModel, BaseGQLModel, StateGQLModel],
)

__all__ = ['schema']
