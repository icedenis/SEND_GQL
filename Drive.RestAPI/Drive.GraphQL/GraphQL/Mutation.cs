using Drive.GraphQL.Data;
using Drive.GraphQL.GraphQL.Types.Inputs;
using Drive.GraphQL.GraphQL.Types.Outputs;
using Drive.GraphQL.Helpers;
using Drive.GraphQL.Models;
using HotChocolate;
using Microsoft.AspNetCore.Http;
using Microsoft.EntityFrameworkCore;
using System.Security.Claims;

namespace Drive.GraphQL.GraphQL;

public class Mutation
{
    public async Task<AuthPayload> Login(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        [Service] JwtUtils jwtUtils,
        LoginInput input)
    {
        using var context = await contextFactory.CreateDbContextAsync();
        var user = await context.Users.FirstOrDefaultAsync(u => u.Email == input.Email);

        if (user == null)
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("Invalid email or password")
                .SetCode("AUTHENTICATION_ERROR")
                .Build());
        }

        bool passwordValid = false;
        try
        {
            passwordValid = BCrypt.Net.BCrypt.Verify(input.Password, user.HashedPassword);
        }
        catch
        {
            if (user.HashedPassword.StartsWith("pbkdf2_sha256$"))
            {
                var parts = user.HashedPassword.Split('$');
                if (parts.Length == 4)
                {
                    var iterations = int.Parse(parts[1]);
                    var salt = System.Text.Encoding.UTF8.GetBytes(parts[2]);
                    var storedHash = parts[3];

                    using var pbkdf2 = new System.Security.Cryptography.Rfc2898DeriveBytes(
                        input.Password, salt, iterations, System.Security.Cryptography.HashAlgorithmName.SHA256);
                    var hashBytes = pbkdf2.GetBytes(32);
                    var computedHash = Convert.ToBase64String(hashBytes);

                    passwordValid = computedHash == storedHash;
                }
            }
        }

        if (!passwordValid)
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("Invalid email or password")
                .SetCode("AUTHENTICATION_ERROR")
                .Build());
        }

        user.LastLogin = DateTime.UtcNow;
        await context.SaveChangesAsync();

        var accessToken = jwtUtils.GenerateJwtToken(user);
        var refreshToken = await GenerateRefreshToken(context, user.Id, input.DeviceId);

        return new AuthPayload(
            accessToken,
            refreshToken,
            new UserPayload(
                user.Id,
                user.Email,
                user.Name,
                user.FirstName,
                user.LastName,
                user.CreatedAt
            )
        );
    }

    [GraphQLDescription("Create a new vehicle")]
    public async Task<Vehicle> CreateVehicle(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        [Service] IHttpContextAccessor httpContextAccessor,
        CreateVehicleInput input)
    {
        using var context = await contextFactory.CreateDbContextAsync();

        var claimsPrincipal = httpContextAccessor.HttpContext?.User;
        var userIdClaim = claimsPrincipal?.FindFirst(ClaimTypes.NameIdentifier)?.Value;
        if (string.IsNullOrEmpty(userIdClaim) || !long.TryParse(userIdClaim, out var userId))
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("User not authenticated")
                .SetCode("AUTHENTICATION_ERROR")
                .Build());
        }

        var vehicle = new Vehicle
        {
            Make = input.Make,
            Model = input.Model,
            Year = input.Year,
            RegistrationNumber = input.RegistrationNumber,
            Vin = input.Vin,
            ImageUrl = input.ImageUrl,
            UserId = userId,
            CreatedAt = DateTime.UtcNow,
            UpdatedAt = DateTime.UtcNow
        };

        context.Vehicles.Add(vehicle);
        await context.SaveChangesAsync();

        return vehicle;
    }

    [GraphQLDescription("Update an existing vehicle")]
    public async Task<Vehicle?> UpdateVehicle(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        [Service] IHttpContextAccessor httpContextAccessor,
        UpdateVehicleInput input)
    {
        using var context = await contextFactory.CreateDbContextAsync();

        var claimsPrincipal = httpContextAccessor.HttpContext?.User;
        var userIdClaim = claimsPrincipal?.FindFirst(ClaimTypes.NameIdentifier)?.Value;
        if (string.IsNullOrEmpty(userIdClaim) || !long.TryParse(userIdClaim, out var userId))
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("User not authenticated")
                .SetCode("AUTHENTICATION_ERROR")
                .Build());
        }

        var vehicle = await context.Vehicles.FindAsync(input.Id);

        if (vehicle == null)
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("Vehicle not found")
                .SetCode("NOT_FOUND")
                .Build());
        }

        if (vehicle.UserId != userId)
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("You don't have permission to update this vehicle")
                .SetCode("PERMISSION_DENIED")
                .Build());
        }

        if (input.Make != null) vehicle.Make = input.Make;
        if (input.Model != null) vehicle.Model = input.Model;
        if (input.Year.HasValue) vehicle.Year = input.Year.Value;
        if (input.RegistrationNumber != null) vehicle.RegistrationNumber = input.RegistrationNumber;
        if (input.Vin != null) vehicle.Vin = input.Vin;
        if (input.ImageUrl != null) vehicle.ImageUrl = input.ImageUrl;

        vehicle.UpdatedAt = DateTime.UtcNow;

        await context.SaveChangesAsync();

        return vehicle;
    }

    [GraphQLDescription("Delete a vehicle")]
    public async Task<bool> DeleteVehicle(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        [Service] IHttpContextAccessor httpContextAccessor,
        long id)
    {
        using var context = await contextFactory.CreateDbContextAsync();

        var claimsPrincipal = httpContextAccessor.HttpContext?.User;
        var userIdClaim = claimsPrincipal?.FindFirst(ClaimTypes.NameIdentifier)?.Value;
        if (string.IsNullOrEmpty(userIdClaim) || !long.TryParse(userIdClaim, out var userId))
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("User not authenticated")
                .SetCode("AUTHENTICATION_ERROR")
                .Build());
        }

        var vehicle = await context.Vehicles.FindAsync(id);

        if (vehicle == null)
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("Vehicle not found")
                .SetCode("NOT_FOUND")
                .Build());
        }

        if (vehicle.UserId != userId)
        {
            throw new GraphQLException(ErrorBuilder.New()
                .SetMessage("You don't have permission to delete this vehicle")
                .SetCode("PERMISSION_DENIED")
                .Build());
        }

        context.Vehicles.Remove(vehicle);
        await context.SaveChangesAsync();

        return true;
    }

    private static async Task<string> GenerateRefreshToken(ApplicationDbContext context, long userId, string deviceId)
    {
        var refreshToken = new RefreshToken
        {
            Id = Guid.NewGuid(),
            Token = Guid.NewGuid().ToString(),
            ExpiresAt = DateTime.UtcNow.AddDays(7),
            IsActive = true,
            DeviceId = deviceId,
            UserId = userId
        };

        context.RefreshTokens.Add(refreshToken);
        await context.SaveChangesAsync();

        return refreshToken.Token;
    }
}
