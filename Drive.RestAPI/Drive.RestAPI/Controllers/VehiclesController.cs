using Drive.RestAPI.Models.DTOs;
using Drive.RestAPI.Services;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using System.Security.Claims;

namespace Drive.RestAPI.Controllers;

[Authorize]
[ApiController]
[Route("api/[controller]")]
public class VehiclesController : ControllerBase
{
    private readonly VehicleService _vehicleService;

    public VehiclesController(VehicleService vehicleService)
    {
        _vehicleService = vehicleService;
    }

    [HttpGet]
    public async Task<ActionResult<IEnumerable<VehicleDTO>>> GetAllVehicles()
    {
        var vehicles = await _vehicleService.GetAllVehicles();
        return Ok(vehicles);
    }

    [HttpGet("my")]
    public async Task<ActionResult<IEnumerable<VehicleDTO>>> GetMyVehicles()
    {
        var userId = long.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
        var vehicles = await _vehicleService.GetUserVehicles(userId);
        return Ok(vehicles);
    }

    [HttpGet("{id}")]
    public async Task<ActionResult<VehicleDTO>> GetVehicle(long id)
    {
        var vehicle = await _vehicleService.GetVehicleById(id);
        if (vehicle == null)
            return NotFound();

        return Ok(vehicle);
    }

    [HttpPost]
    public async Task<ActionResult<VehicleDTO>> CreateVehicle(CreateVehicleDTO createVehicleDto)
    {
        try
        {
            var userId = long.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);
            var vehicle = await _vehicleService.CreateVehicle(createVehicleDto, userId);
            return CreatedAtAction(nameof(GetVehicle), new { id = vehicle.Id }, vehicle);
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { message = ex.Message });
        }
    }

    [HttpPut("{id}")]
    public async Task<ActionResult<VehicleDTO>> UpdateVehicle(long id, UpdateVehicleDTO updateVehicleDto)
    {
        try
        {
            var vehicle = await _vehicleService.UpdateVehicle(id, updateVehicleDto);
            if (vehicle == null)
                return NotFound();

            return Ok(vehicle);
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { message = ex.Message });
        }
    }

    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteVehicle(long id)
    {
        var result = await _vehicleService.DeleteVehicle(id);
        if (!result)
            return NotFound();

        return NoContent();
    }
}