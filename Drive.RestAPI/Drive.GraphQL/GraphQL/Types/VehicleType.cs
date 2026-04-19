using Drive.GraphQL.Data;
using Drive.GraphQL.Models;
using HotChocolate;
using HotChocolate.Types;
using Microsoft.EntityFrameworkCore;

namespace Drive.GraphQL.GraphQL.Types;

public class VehicleType : ObjectType<Vehicle>
{
    protected override void Configure(IObjectTypeDescriptor<Vehicle> descriptor)
    {
        descriptor.Description("Represents a vehicle in the system");

        descriptor.Field(v => v.Id).Type<NonNullType<IdType>>();
        descriptor.Field(v => v.Make).Type<NonNullType<StringType>>();
        descriptor.Field(v => v.Model).Type<NonNullType<StringType>>();
        descriptor.Field(v => v.Year).Type<NonNullType<IntType>>();
        descriptor.Field(v => v.RegistrationNumber).Type<NonNullType<StringType>>();
        descriptor.Field(v => v.Vin).Type<StringType>();
        descriptor.Field(v => v.ImageUrl).Type<StringType>();
        descriptor.Field(v => v.UserId).Type<IdType>();

        descriptor.Field(v => v.User)
            .ResolveWith<VehicleResolvers>(r => r.GetUser(default!, default!))
            .Description("The user who owns this vehicle");
    }

    private class VehicleResolvers
    {
        public User? GetUser(
            [Parent] Vehicle vehicle,
            [Service] IDbContextFactory<ApplicationDbContext> contextFactory)
        {
            if (vehicle.UserId == null)
                return null;

            using var context = contextFactory.CreateDbContext();
            return context.Users.FirstOrDefault(u => u.Id == vehicle.UserId);
        }
    }
}
