namespace Drive.GraphQL.GraphQL.Types.Outputs;

public record UserPayload(
    long Id,
    string Email,
    string Name,
    string FirstName,
    string LastName,
    DateTime CreatedAt
);