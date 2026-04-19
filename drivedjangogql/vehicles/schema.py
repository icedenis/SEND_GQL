import graphene
from graphene_django import DjangoObjectType
from graphene_django.filter import DjangoFilterConnectionField
from .models import Vehicle
from graphql_jwt.decorators import login_required
from authentication.schema import UserType

class VehicleType(DjangoObjectType):
    user = graphene.Field(UserType)

    class Meta:
        model = Vehicle
        fields = ('id', 'make', 'model', 'year', 'license_plate', 'created_at', 'updated_at')
        filter_fields = ['make', 'model', 'year']

    def resolve_user(self, info):
        return self.user

class CreateVehicle(graphene.Mutation):
    class Arguments:
        make = graphene.String(required=True)
        model = graphene.String(required=True)
        year = graphene.Int(required=True)
        license_plate = graphene.String(required=True)

    vehicle = graphene.Field(VehicleType)

    @login_required
    def mutate(self, info, make, model, year, license_plate):
        from django.db import IntegrityError
        try:
            vehicle = Vehicle.objects.create(
                make=make,
                model=model,
                year=year,
                license_plate=license_plate,
                user=info.context.user
            )
            return CreateVehicle(vehicle=vehicle)
        except IntegrityError as e:
            if 'license_plate' in str(e) or 'registration_number' in str(e):
                raise Exception(f'A vehicle with license plate "{license_plate}" already exists')
            raise Exception(f'Could not create vehicle: {str(e)}')

class UpdateVehicle(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        make = graphene.String()
        model = graphene.String()
        year = graphene.Int()
        license_plate = graphene.String()
        status = graphene.String()

    vehicle = graphene.Field(VehicleType)

    @login_required
    def mutate(self, info, id, **kwargs):
        try:
            vehicle = Vehicle.objects.get(pk=id, user=info.context.user)
            for key, value in kwargs.items():
                if value is not None:
                    setattr(vehicle, key, value)
            vehicle.save()
            return UpdateVehicle(vehicle=vehicle)
        except Vehicle.DoesNotExist:
            raise Exception('Vehicle not found or you do not have permission to update it')

class DeleteVehicle(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()

    @login_required
    def mutate(self, info, id):
        try:
            vehicle = Vehicle.objects.get(pk=id, user=info.context.user)
            vehicle.delete()
            return DeleteVehicle(success=True)
        except Vehicle.DoesNotExist:
            raise Exception('Vehicle not found or you do not have permission to delete it')

class VehicleQuery(graphene.ObjectType):
    all_vehicles = graphene.List(VehicleType)
    my_vehicles = graphene.List(VehicleType)

    @login_required
    def resolve_my_vehicles(self, info, **kwargs):
        return Vehicle.objects.filter(user=info.context.user).select_related('user', 'user__profile')

    @login_required
    def resolve_all_vehicles(self, info, **kwargs):
        if info.context.user.is_staff or info.context.user.is_superuser:
            return Vehicle.objects.all().select_related('user', 'user__profile')
        return Vehicle.objects.filter(user=info.context.user).select_related('user', 'user__profile')

class VehicleMutation(graphene.ObjectType):
    create_vehicle = CreateVehicle.Field()
    update_vehicle = UpdateVehicle.Field()
    delete_vehicle = DeleteVehicle.Field()
