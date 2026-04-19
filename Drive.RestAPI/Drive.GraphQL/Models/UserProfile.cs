namespace Drive.GraphQL.Models;

public class UserProfile
{
    public long Id { get; set; }
    public string? PhoneNumber { get; set; }
    public string? Country { get; set; }
    public string? Language { get; set; }
    public bool RegistrationCompleted { get; set; }
    public bool IsTermsAccepted { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime UpdatedAt { get; set; }
    public long UserId { get; set; }
    public string? PhotoUrl { get; set; }

    public User? User { get; set; }
}

