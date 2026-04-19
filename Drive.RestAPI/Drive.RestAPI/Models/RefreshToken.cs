namespace Drive.RestAPI.Models;

public class RefreshToken
{
    public Guid Id { get; set; }
    public string Token { get; set; } = string.Empty;

    public DateTime CreatedAt { get; set; }
    public DateTime ExpiresAt { get; set; }
 
     public bool IsActive {  get; set; }

    public string DeviceId { get; set; } = string.Empty;
    public long UserId { get; set; }

    
    public User User { get; set; } = null!;
}