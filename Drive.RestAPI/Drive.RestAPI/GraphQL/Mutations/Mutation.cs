using System.Security.Claims;
using HotChocolate;
using HotChocolate.Authorization;
using Microsoft.AspNetCore.Authorization;

namespace Drive.RestAPI.GraphQL.Mutations;

public class Mutation
{
    public async Task<Models.DTOs.AuthResponseDTO?> Login(
        Models.DTOs.LoginDTO input,
        [Service] Services.AuthService authService)
    {
        return await authService.Login(input);
    }

    public async Task<Models.DTOs.AuthResponseDTO> Register(
        Models.DTOs.RegisterDTO input,
        [Service] Services.AuthService authService)
    {
        return await authService.Register(input);
    }

    public async Task<Models.DTOs.AuthResponseDTO?> RefreshToken(
        Models.DTOs.RefreshTokenDTO input,
        [Service] Services.AuthService authService)
    {
        return await authService.RefreshToken(input);
    }

    public async Task<Models.DTOs.UserDTO> CreateUser(
        Models.DTOs.CreateUserDTO input,
        [Service] Services.UserService userService)
    {
        return await userService.CreateUser(input);
    }

    public async Task<Models.DTOs.UserDTO?> UpdateUser(
        long id,
        Models.DTOs.UpdateUserDTO input,
        [Service] Services.UserService userService)
    {
        return await userService.UpdateUser(id, input);
    }

    public async Task<bool> DeleteUser(long id, [Service] Services.UserService userService)
    {
        return await userService.DeleteUser(id);
    }

    [HotChocolate.Authorization.Authorize]
    public async Task<Models.DTOs.UserProfileDTO?> UpdateProfile(
        Models.DTOs.UpdateUserProfileDTO input,
        [Service] Services.UserProfileService userProfileService,
        ClaimsPrincipal user)
    {
        var userId = long.Parse(user.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");
        return await userProfileService.UpdateProfile(userId, input);
    }

    [HotChocolate.Authorization.Authorize]
    public async Task<bool> DeleteProfilePhoto(
        [Service] Services.UserProfileService userProfileService,
        ClaimsPrincipal user)
    {
        var userId = long.Parse(user.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");
        return await userProfileService.DeleteProfilePhoto(userId);
    }

    public async Task<Models.DTOs.VehicleDTO> CreateVehicle(
        Models.DTOs.CreateVehicleDTO input,
        [Service] Services.VehicleService vehicleService,
        ClaimsPrincipal user)
    {
        var userId = long.Parse(user.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");
        return await vehicleService.CreateVehicle(input, userId);
    }

    public async Task<Models.DTOs.VehicleDTO?> UpdateVehicle(
        long id,
        Models.DTOs.UpdateVehicleDTO input,
        [Service] Services.VehicleService vehicleService)
    {
        return await vehicleService.UpdateVehicle(id, input);
    }

    public async Task<bool> DeleteVehicle(long id, [Service] Services.VehicleService vehicleService)
    {
        return await vehicleService.DeleteVehicle(id);
    }
}
