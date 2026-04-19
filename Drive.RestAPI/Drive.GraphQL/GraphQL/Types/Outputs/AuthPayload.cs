namespace Drive.GraphQL.GraphQL.Types.Outputs;

public record AuthPayload(
    string AccessToken,
    string RefreshToken,
    UserPayload User
);