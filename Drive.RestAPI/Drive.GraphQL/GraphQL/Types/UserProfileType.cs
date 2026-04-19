using Drive.GraphQL.Models;
using HotChocolate.Types;

namespace Drive.GraphQL.GraphQL.Types;

public class UserProfileType : ObjectType<UserProfile>
{
    protected override void Configure(IObjectTypeDescriptor<UserProfile> descriptor)
    {
        descriptor.Description("Represents a user profile in the system");

        descriptor.Field(p => p.Id).Type<NonNullType<IdType>>();
        descriptor.Field(p => p.PhoneNumber).Type<StringType>();
        descriptor.Field(p => p.Country).Type<StringType>();
        descriptor.Field(p => p.Language).Type<StringType>();
        descriptor.Field(p => p.RegistrationCompleted).Type<NonNullType<BooleanType>>();
        descriptor.Field(p => p.IsTermsAccepted).Type<NonNullType<BooleanType>>();
        descriptor.Field(p => p.CreatedAt).Type<NonNullType<DateTimeType>>();
        descriptor.Field(p => p.UpdatedAt).Type<NonNullType<DateTimeType>>();
        descriptor.Field(p => p.UserId).Type<IdType>();
        descriptor.Field(p => p.PhotoUrl).Type<StringType>();
    }
}
