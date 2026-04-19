using System.Security.Cryptography;
using System.Text;

namespace Drive.RestAPI.Helpers;

public static class PasswordHasher
{
    public static string HashPassword(string password)
    {
        return BCrypt.Net.BCrypt.HashPassword(password);
    }

    public static bool VerifyPassword(string password, string hashedPassword)
    {
        try
        {
            if (BCrypt.Net.BCrypt.Verify(password, hashedPassword))
                return true;
        }
        catch
        {
        }

        if (hashedPassword.StartsWith("pbkdf2_sha256$"))
        {
            try
            {
                var parts = hashedPassword.Split('$');
                if (parts.Length == 4)
                {
                    var iterations = int.Parse(parts[1]);
                    var salt = Encoding.UTF8.GetBytes(parts[2]);
                    var storedHash = parts[3];

                    using var pbkdf2 = new Rfc2898DeriveBytes(password, salt, iterations, HashAlgorithmName.SHA256);
                    var hashBytes = pbkdf2.GetBytes(32);
                    var computedHash = Convert.ToBase64String(hashBytes);

                    return computedHash == storedHash;
                }
            }
            catch
            {
            }
        }

        return false;
    }
}
