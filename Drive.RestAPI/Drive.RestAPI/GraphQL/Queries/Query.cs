using System.Security.Claims;
using HotChocolate;
using HotChocolate.Authorization;
using Microsoft.AspNetCore.Authorization;

namespace Drive.RestAPI.GraphQL.Queries;

public class Query
{
    public async Task<IEnumerable<Models.DTOs.UserDTO>> GetUsers([Service] Services.UserService userService)
    {
        return await userService.GetAllUsers();
    }

    public async Task<Models.DTOs.UserDTO?> GetUser(long id, [Service] Services.UserService userService)
    {
        return await userService.GetUserById(id);
    }

    public async Task<IEnumerable<Models.DTOs.VehicleDTO>> GetVehicles([Service] Services.VehicleService vehicleService)
    {
        return await vehicleService.GetAllVehicles();
    }

    public async Task<Models.DTOs.VehicleDTO?> GetVehicle(long id, [Service] Services.VehicleService vehicleService)
    {
        return await vehicleService.GetVehicleById(id);
    }

    public async Task<IEnumerable<Models.DTOs.VehicleDTO>> GetMyVehicles(
        [Service] Services.VehicleService vehicleService,
        ClaimsPrincipal user)
    {
        var userId = long.Parse(user.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");
        return await vehicleService.GetUserVehicles(userId);
    }

    [HotChocolate.Authorization.Authorize]
    public async Task<Models.DTOs.UserProfileDTO?> GetMyProfile(
        [Service] Services.UserProfileService userProfileService,
        ClaimsPrincipal user)
    {
        var userId = long.Parse(user.FindFirst(ClaimTypes.NameIdentifier)?.Value ?? "0");
        return await userProfileService.GetProfileByUserId(userId);
    }
}
