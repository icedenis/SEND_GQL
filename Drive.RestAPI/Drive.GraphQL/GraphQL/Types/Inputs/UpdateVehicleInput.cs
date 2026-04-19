namespace Drive.GraphQL.GraphQL.Types.Inputs;

public record UpdateVehicleInput(
    long Id,
    string? Make = null,
    string? Model = null,
    int? Year = null,
    string? RegistrationNumber = null,
    string? Vin = null,
    string? ImageUrl = null
);