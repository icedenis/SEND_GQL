import graphene
from authentication.schema import AuthQuery, AuthMutation
from vehicles.schema import VehicleQuery, VehicleMutation

class Query(AuthQuery, VehicleQuery, graphene.ObjectType):
    pass

class Mutation(AuthMutation, VehicleMutation, graphene.ObjectType):
    pass

schema = graphene.Schema(query=Query, mutation=Mutation) 