using Drive.RestAPI.Models.DTOs;
using Drive.RestAPI.Services;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Drive.RestAPI.Controllers;

[ApiController]
[Route("api/profile")]
public class ProfileController : ControllerBase
{
    private readonly UserProfileService _profileService;
    private readonly UserService _userService;

    public ProfileController(UserProfileService profileService, UserService userService)
    {
        _profileService = profileService;
        _userService = userService;
    }

    [Authorize]
    [HttpGet("me")]
    public async Task<ActionResult<UserProfileDTO>> GetMyProfile()
    {
        var userId = GetUserIdFromToken();

        var profile = await _profileService.GetProfileByUserId(userId);
        if (profile == null)
            return NotFound();

        return Ok(profile);
    }

    [Authorize]
    [HttpPut("update")]
    public async Task<ActionResult<UserProfileDTO>> UpdateProfile([FromBody] UpdateUserProfileDTO updateDto)
    {
        var userId = GetUserIdFromToken();

        var profile = await _profileService.UpdateProfile(userId, updateDto);
        if (profile == null)
            return NotFound();

        return Ok(profile);
    }

    [Authorize]
    [HttpPatch("update")]
    public async Task<ActionResult<UserProfileDTO>> PartialUpdateProfile([FromBody] UpdateUserProfileDTO updateDto)
    {
        var userId = GetUserIdFromToken();

        var profile = await _profileService.UpdateProfile(userId, updateDto);
        if (profile == null)
            return NotFound();

        return Ok(profile);
    }

    [Authorize]
    [HttpDelete("delete")]
    public async Task<ActionResult> DeleteProfile()
    {
        var userId = GetUserIdFromToken();

        var success = await _userService.DeleteUser(userId);
        if (!success)
            return NotFound();

        return NoContent();
    }

    [Authorize]
    [HttpDelete("delete-photo")]
    public async Task<ActionResult> DeleteProfilePhoto()
    {
        var userId = GetUserIdFromToken();

        var success = await _profileService.DeleteProfilePhoto(userId);
        if (!success)
            return NotFound();

        return NoContent();
    }

    private long GetUserIdFromToken()
    {
        var userIdClaim = User.FindFirst("userId")?.Value;
        if (string.IsNullOrEmpty(userIdClaim) || !long.TryParse(userIdClaim, out var userId))
        {
            throw new UnauthorizedAccessException("Invalid user token");
        }
        return userId;
    }
}
