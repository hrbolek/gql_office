import strawberry

from src.GraphTypeDefinitions.Domain_Office import Query_Domain_Office


@strawberry.type(description='Root query')
class Query(Query_Domain_Office):
    pass
