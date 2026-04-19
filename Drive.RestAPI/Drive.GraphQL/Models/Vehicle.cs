namespace Drive.GraphQL.Models;

public class Vehicle
{
    public long Id { get; set; }
    public string Make { get; set; } = string.Empty;
    public string Model { get; set; } = string.Empty;
    public int? Year { get; set; }
    public string RegistrationNumber { get; set; } = string.Empty;
    public string? Vin { get; set; }
    public string? ImageUrl { get; set; }
    public long? UserId { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime UpdatedAt { get; set; }

    public User? User { get; set; }
}
