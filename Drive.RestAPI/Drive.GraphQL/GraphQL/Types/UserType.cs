using Drive.GraphQL.Data;
using Drive.GraphQL.Models;
using HotChocolate;
using HotChocolate.Types;
using Microsoft.EntityFrameworkCore;

namespace Drive.GraphQL.GraphQL.Types;

public class UserType : ObjectType<User>
{
    protected override void Configure(IObjectTypeDescriptor<User> descriptor)
    {
        descriptor.Description("Represents a user in the system");

        descriptor.Field(u => u.Id).Type<NonNullType<IdType>>();
        descriptor.Field(u => u.Email).Type<NonNullType<StringType>>();
        descriptor.Field(u => u.Name).Type<NonNullType<StringType>>();
        descriptor.Field(u => u.FirstName).Type<StringType>();
        descriptor.Field(u => u.LastName).Type<StringType>();
        descriptor.Field(u => u.CreatedAt).Type<NonNullType<DateTimeType>>();
        descriptor.Field(u => u.IsStaff).Type<NonNullType<BooleanType>>();
        descriptor.Field(u => u.IsSuperuser).Type<NonNullType<BooleanType>>();
        descriptor.Field(u => u.LastLogin).Type<DateTimeType>();

        descriptor.Ignore(u => u.HashedPassword);

        descriptor.Field(u => u.Vehicles)
            .ResolveWith<UserResolvers>(r => r.GetVehicles(default!, default!))
            .Description("The vehicles owned by this user");

        descriptor.Field(u => u.Profile)
            .ResolveWith<UserResolvers>(r => r.GetProfile(default!, default!))
            .Description("The profile of this user");
    }

    private class UserResolvers
    {
        public IEnumerable<Vehicle> GetVehicles(
            [Parent] User user,
            [Service] IDbContextFactory<ApplicationDbContext> contextFactory)
        {
            using var context = contextFactory.CreateDbContext();
            return context.Vehicles.Where(v => v.UserId == user.Id).ToList();
        }

        public UserProfile? GetProfile(
            [Parent] User user,
            [Service] IDbContextFactory<ApplicationDbContext> contextFactory)
        {
            using var context = contextFactory.CreateDbContext();
            return context.UserProfiles.FirstOrDefault(p => p.UserId == user.Id);
        }
    }
}
