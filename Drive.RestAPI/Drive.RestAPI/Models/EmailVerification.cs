namespace Drive.RestAPI.Models;

public class EmailVerification
{
    public long Id { get; set; }
    public string Token { get; set; } = string.Empty;
    public DateTime ExpiresAt { get; set; }
    public bool Used { get; set; }
    public long UserId { get; set; }

    public User User { get; set; } = null!;
}