namespace Drive.RestAPI.Models.DTOs;

public class UserProfileDTO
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
}

public class CreateUserProfileDTO
{
    public string? PhoneNumber { get; set; }
    public string? Country { get; set; }
    public string? Language { get; set; }
    public bool IsTermsAccepted { get; set; }
    public string? PhotoUrl { get; set; }
}

public class UpdateUserProfileDTO
{
    public string? PhoneNumber { get; set; }
    public string? Country { get; set; }
    public string? Language { get; set; }
    public string? PhotoUrl { get; set; }
}
