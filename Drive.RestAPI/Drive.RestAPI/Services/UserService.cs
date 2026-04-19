using Drive.RestAPI.Data;
using Drive.RestAPI.Models;
using Drive.RestAPI.Models.DTOs;
using Drive.RestAPI.Helpers;
using Microsoft.EntityFrameworkCore;

namespace Drive.RestAPI.Services;

public class UserService
{
    private readonly IDbContextFactory<ApplicationDbContext> _contextFactory;

    public UserService(IDbContextFactory<ApplicationDbContext> contextFactory)
    {
        _contextFactory = contextFactory;
    }

    public async Task<IEnumerable<UserDTO>> GetAllUsers()
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var users = await context.Users.ToListAsync();
        return users.Select(MapToDTO);
    }

    public async Task<UserDTO?> GetUserById(long id)
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var user = await context.Users.FindAsync(id);
        return user != null ? MapToDTO(user) : null;
    }

    public async Task<UserDTO?> GetUserByEmail(string email)
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var user = await context.Users.FirstOrDefaultAsync(u => u.Email == email);
        return user != null ? MapToDTO(user) : null;
    }

    public async Task<UserDTO> CreateUser(CreateUserDTO createUserDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        if (await context.Users.AnyAsync(u => u.Email == createUserDto.Email))
        {
            throw new InvalidOperationException("Email is already in use");
        }

        var now = DateTime.UtcNow;
        using var transaction = await context.Database.BeginTransactionAsync();

        try
        {
            var hashedPassword = PasswordHasher.HashPassword(createUserDto.Password);
            await context.Database.ExecuteSqlRawAsync(@"
                INSERT INTO users (email, hashed_password, username, name, first_name, last_name, created_at, is_staff, is_superuser, is_google, is_facebook, account_type)
                VALUES ({0}, {1}, {2}, {3}, {4}, {5}, {6}, {7}, {8}, {9}, {10}, {11})
            ", createUserDto.Email, hashedPassword, createUserDto.Email, createUserDto.Name,
               createUserDto.FirstName ?? "", createUserDto.LastName ?? "", now, false, false, false, false, "email");

            var user = await context.Users.FirstOrDefaultAsync(u => u.Email == createUserDto.Email);
            if (user == null)
                throw new InvalidOperationException("Failed to create user");

            var userProfile = new UserProfile
            {
                UserId = user.Id,
                RegistrationCompleted = true,
                IsTermsAccepted = true,
                CreatedAt = now,
                UpdatedAt = now
            };

            context.UserProfiles.Add(userProfile);
            await context.SaveChangesAsync();

            await transaction.CommitAsync();

            return MapToDTO(user);
        }
        catch
        {
            await transaction.RollbackAsync();
            throw;
        }
    }

    public async Task<UserDTO?> UpdateUser(long id, UpdateUserDTO updateUserDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var user = await context.Users.FindAsync(id);
        if (user == null)
            return null;

        if (!string.IsNullOrEmpty(updateUserDto.Name))
            user.Name = updateUserDto.Name;

        if (!string.IsNullOrEmpty(updateUserDto.Username))
            user.Username = updateUserDto.Username;

        if (!string.IsNullOrEmpty(updateUserDto.FirstName))
            user.FirstName = updateUserDto.FirstName;

        if (!string.IsNullOrEmpty(updateUserDto.LastName))
            user.LastName = updateUserDto.LastName;

        if (!string.IsNullOrEmpty(updateUserDto.Password))
        {
            user.HashedPassword = PasswordHasher.HashPassword(updateUserDto.Password);
        }

        await context.SaveChangesAsync();
        return MapToDTO(user);
    }

    public async Task<bool> DeleteUser(long id)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var user = await context.Users.FindAsync(id);
        if (user == null)
            return false;

        context.Users.Remove(user);
        await context.SaveChangesAsync();
        return true;
    }

    private static UserDTO MapToDTO(User user)
    {
        return new UserDTO
        {
            Id = user.Id,
            Email = user.Email,
            Username = user.Username,
            Name = user.Name,
            FirstName = user.FirstName,
            LastName = user.LastName,
            CreatedAt = user.CreatedAt
        };
    }
}
