import strawberry

from src.GraphTypeDefinitions.Domain_Office import Mutation_Domain_Office


@strawberry.type(description='Root mutation')
class Mutation(Mutation_Domain_Office):
    pass
