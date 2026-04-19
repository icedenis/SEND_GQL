namespace Drive.GraphQL.GraphQL.Types.Inputs;

public record RegisterInput(
    string Email,
    string Password,
    string Name,
    string FirstName,
    string LastName
);