namespace Drive.GraphQL.GraphQL.Types.Inputs;

public record CreateVehicleInput(
    string Make,
    string Model,
    int Year,
    string RegistrationNumber,
    string? Vin = null,
    string? ImageUrl = null
);