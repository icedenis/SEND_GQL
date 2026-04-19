namespace Drive.GraphQL.GraphQL.Types.Inputs;

public record LoginInput(
    string Email,
    string Password,
    string DeviceId
);