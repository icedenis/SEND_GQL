using Drive.RestAPI.Data;
using Drive.RestAPI.Models;
using Drive.RestAPI.Models.DTOs;
using Microsoft.EntityFrameworkCore;

namespace Drive.RestAPI.Services;

public class UserProfileService
{
    private readonly IDbContextFactory<ApplicationDbContext> _contextFactory;

    public UserProfileService(IDbContextFactory<ApplicationDbContext> contextFactory)
    {
        _contextFactory = contextFactory;
    }

    public async Task<UserProfileDTO?> GetProfileByUserId(long userId)
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var profile = await context.UserProfiles.FirstOrDefaultAsync(p => p.UserId == userId);
        return profile != null ? MapToDTO(profile) : null;
    }

    public async Task<UserProfileDTO> CreateProfile(long userId, CreateUserProfileDTO createDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        if (await context.UserProfiles.AnyAsync(p => p.UserId == userId))
        {
            throw new InvalidOperationException("Profile already exists for this user");
        }

        var now = DateTime.UtcNow;

        var profile = new UserProfile
        {
            UserId = userId,
            PhoneNumber = createDto.PhoneNumber,
            Country = createDto.Country,
            Language = createDto.Language,
            RegistrationCompleted = true,
            IsTermsAccepted = createDto.IsTermsAccepted,
            PhotoUrl = createDto.PhotoUrl,
            CreatedAt = now,
            UpdatedAt = now
        };

        context.UserProfiles.Add(profile);
        await context.SaveChangesAsync();

        return MapToDTO(profile);
    }

    public async Task<UserProfileDTO?> UpdateProfile(long userId, UpdateUserProfileDTO updateDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var profile = await context.UserProfiles.FirstOrDefaultAsync(p => p.UserId == userId);
        if (profile == null)
            return null;

        if (updateDto.PhoneNumber != null)
            profile.PhoneNumber = updateDto.PhoneNumber;
        if (updateDto.Country != null)
            profile.Country = updateDto.Country;
        if (updateDto.Language != null)
            profile.Language = updateDto.Language;
        if (updateDto.PhotoUrl != null)
            profile.PhotoUrl = updateDto.PhotoUrl;

        profile.UpdatedAt = DateTime.UtcNow;

        await context.SaveChangesAsync();

        return MapToDTO(profile);
    }

    public async Task<bool> DeleteProfilePhoto(long userId)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var profile = await context.UserProfiles.FirstOrDefaultAsync(p => p.UserId == userId);
        if (profile == null || string.IsNullOrEmpty(profile.PhotoUrl))
            return false;

        profile.PhotoUrl = null;
        profile.UpdatedAt = DateTime.UtcNow;

        await context.SaveChangesAsync();
        return true;
    }

    private static UserProfileDTO MapToDTO(UserProfile profile)
    {
        return new UserProfileDTO
        {
            Id = profile.Id,
            PhoneNumber = profile.PhoneNumber,
            Country = profile.Country,
            Language = profile.Language,
            RegistrationCompleted = profile.RegistrationCompleted,
            IsTermsAccepted = profile.IsTermsAccepted,
            CreatedAt = profile.CreatedAt,
            UpdatedAt = profile.UpdatedAt,
            UserId = profile.UserId,
            PhotoUrl = profile.PhotoUrl
        };
    }
}
