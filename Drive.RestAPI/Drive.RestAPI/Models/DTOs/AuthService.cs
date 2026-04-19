using Drive.RestAPI.Data;
using Drive.RestAPI.Models;
using Drive.RestAPI.Models.DTOs;
using Drive.RestAPI.Helpers;
using Microsoft.EntityFrameworkCore;

namespace Drive.RestAPI.Services;

public class AuthService
{
    private readonly IDbContextFactory<ApplicationDbContext> _contextFactory;
    private readonly JwtUtils _jwtUtils;
    private readonly UserService _userService;

    public AuthService(IDbContextFactory<ApplicationDbContext> contextFactory, JwtUtils jwtUtils, UserService userService)
    {
        _contextFactory = contextFactory;
        _jwtUtils = jwtUtils;
        _userService = userService;
    }

    public async Task<AuthResponseDTO?> Login(LoginDTO loginDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var user = await context.Users.FirstOrDefaultAsync(u => u.Email == loginDto.Email);

        if (user == null || !PasswordHasher.VerifyPassword(loginDto.Password, user.HashedPassword))
            return null;

        user.LastLogin = DateTime.UtcNow;

        var accessToken = _jwtUtils.GenerateJwtToken(user);
        var refreshToken = await GenerateRefreshToken(user.Id, loginDto.DeviceId);

        await context.SaveChangesAsync();

        return new AuthResponseDTO
        {
            AccessToken = accessToken,
            RefreshToken = refreshToken,
            User = new UserDTO
            {
                Id = user.Id,
                Email = user.Email,
                Name = user.Name,
                CreatedAt = user.CreatedAt
            }
        };
    }

    public async Task<AuthResponseDTO> Register(RegisterDTO registerDto)
    {
        var userDto = await _userService.CreateUser(new CreateUserDTO
        {
            Email = registerDto.Email,
            Password = registerDto.Password,
            Name = registerDto.Name
        });

        using var context = await _contextFactory.CreateDbContextAsync();
        var user = await context.Users.FindAsync(userDto.Id);

        var accessToken = _jwtUtils.GenerateJwtToken(user!);
        var refreshToken = await GenerateRefreshToken(user!.Id, Guid.NewGuid().ToString());

        return new AuthResponseDTO
        {
            AccessToken = accessToken,
            RefreshToken = refreshToken,
            User = userDto
        };
    }

    public async Task<AuthResponseDTO?> RefreshToken(RefreshTokenDTO refreshTokenDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var refreshToken = await context.RefreshTokens
            .Include(rt => rt.User)
            .FirstOrDefaultAsync(rt => rt.Token == refreshTokenDto.RefreshToken && rt.DeviceId == refreshTokenDto.DeviceId);

        if (refreshToken == null || refreshToken.ExpiresAt < DateTime.UtcNow)
            return null;

        var user = refreshToken.User;

        var accessToken = _jwtUtils.GenerateJwtToken(user);
        var newRefreshToken = await GenerateRefreshToken(user.Id, refreshTokenDto.DeviceId);

        await context.SaveChangesAsync();

        return new AuthResponseDTO
        {
            AccessToken = accessToken,
            RefreshToken = newRefreshToken,
            User = new UserDTO
            {
                Id = user.Id,
                Email = user.Email,
                Name = user.Name,
                CreatedAt = user.CreatedAt
            }
        };
    }

    private async Task<string> GenerateRefreshToken(long userId, string deviceId)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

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
