using Drive.RestAPI.Data;
using Drive.RestAPI.Models;
using Drive.RestAPI.Models.DTOs;
using Microsoft.EntityFrameworkCore;

namespace Drive.RestAPI.Services;

public class VehicleService
{
    private readonly IDbContextFactory<ApplicationDbContext> _contextFactory;

    public VehicleService(IDbContextFactory<ApplicationDbContext> contextFactory)
    {
        _contextFactory = contextFactory;
    }

    public async Task<IEnumerable<VehicleDTO>> GetAllVehicles()
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var vehicles = await context.Vehicles.ToListAsync();
        return vehicles.Select(MapToDTO);
    }

    public async Task<IEnumerable<VehicleDTO>> GetUserVehicles(long userId)
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var vehicles = await context.Vehicles
            .Where(v => v.UserId == userId)
            .ToListAsync();

        return vehicles.Select(MapToDTO);
    }

    public async Task<VehicleDTO?> GetVehicleById(long id)
    {
        using var context = await _contextFactory.CreateDbContextAsync();
        var vehicle = await context.Vehicles.FindAsync(id);
        return vehicle != null ? MapToDTO(vehicle) : null;
    }

    public async Task<VehicleDTO> CreateVehicle(CreateVehicleDTO createVehicleDto, long userId)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        if (await context.Vehicles.AnyAsync(v => v.RegistrationNumber == createVehicleDto.RegistrationNumber))
        {
            throw new InvalidOperationException("Vehicle with this registration number already exists");
        }

        var vehicle = new Vehicle
        {
            Make = createVehicleDto.Make,
            Model = createVehicleDto.Model,
            Year = createVehicleDto.Year,
            RegistrationNumber = createVehicleDto.RegistrationNumber,
            Vin = createVehicleDto.Vin,
            ImageUrl = createVehicleDto.ImageUrl,
            UserId = userId,
            CreatedAt = DateTime.UtcNow,
            UpdatedAt = DateTime.UtcNow
        };

        context.Vehicles.Add(vehicle);
        await context.SaveChangesAsync();

        return MapToDTO(vehicle);
    }

    public async Task<VehicleDTO?> UpdateVehicle(long id, UpdateVehicleDTO updateVehicleDto)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var vehicle = await context.Vehicles.FindAsync(id);
        if (vehicle == null)
            return null;

        if (updateVehicleDto.Make != null)
            vehicle.Make = updateVehicleDto.Make;

        if (updateVehicleDto.Model != null)
            vehicle.Model = updateVehicleDto.Model;

        if (updateVehicleDto.Year.HasValue)
            vehicle.Year = updateVehicleDto.Year.Value;

        if (updateVehicleDto.RegistrationNumber != null)
        {
            if (await context.Vehicles.AnyAsync(v => v.RegistrationNumber == updateVehicleDto.RegistrationNumber && v.Id != id))
            {
                throw new InvalidOperationException("Vehicle with this registration number already exists");
            }

            vehicle.RegistrationNumber = updateVehicleDto.RegistrationNumber;
        }

        if (updateVehicleDto.Vin != null)
            vehicle.Vin = updateVehicleDto.Vin;

        if (updateVehicleDto.ImageUrl != null)
            vehicle.ImageUrl = updateVehicleDto.ImageUrl;

        await context.SaveChangesAsync();
        return MapToDTO(vehicle);
    }

    public async Task<bool> DeleteVehicle(long id)
    {
        using var context = await _contextFactory.CreateDbContextAsync();

        var vehicle = await context.Vehicles.FindAsync(id);
        if (vehicle == null)
            return false;

        context.Vehicles.Remove(vehicle);
        await context.SaveChangesAsync();
        return true;
    }

    private static VehicleDTO MapToDTO(Vehicle vehicle)
    {
        return new VehicleDTO
        {
            Id = vehicle.Id,
            Make = vehicle.Make,
            Model = vehicle.Model,
            Year = vehicle.Year,
            RegistrationNumber = vehicle.RegistrationNumber,
            Vin = vehicle.Vin,
            ImageUrl = vehicle.ImageUrl
        };
    }
}
