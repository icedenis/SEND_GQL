namespace Drive.RestAPI.Models.DTOs;

public class VehicleDTO
{
    public long Id { get; set; }
    public string Make { get; set; } = string.Empty;
    public string Model { get; set; } = string.Empty;
    public int? Year { get; set; }
    public string RegistrationNumber { get; set; } = string.Empty;
    public string? Vin { get; set; }
    public string? ImageUrl { get; set; }
}

public class CreateVehicleDTO
{
    public string Make { get; set; } = string.Empty;
    public string Model { get; set; } = string.Empty;
    public int Year { get; set; }
    public string RegistrationNumber { get; set; } = string.Empty;
    public string? Vin { get; set; }
    public string? ImageUrl { get; set; }
}

public class UpdateVehicleDTO
{
    public string? Make { get; set; }
    public string? Model { get; set; }
    public int? Year { get; set; }
    public string? RegistrationNumber { get; set; }
    public string? Vin { get; set; }
    public string? ImageUrl { get; set; }
}