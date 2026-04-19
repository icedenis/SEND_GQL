using Drive.GraphQL.Data;
using Drive.GraphQL.Models;
using HotChocolate;
using Microsoft.EntityFrameworkCore;

namespace Drive.GraphQL.GraphQL;

public class Query
{
    [GraphQLDescription("Get all users")]
    public async Task<IEnumerable<User>> GetUsers(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory)
    {
        using var context = await contextFactory.CreateDbContextAsync();
        return await context.Users.ToListAsync();
    }

    [GraphQLDescription("Get user by ID")]
    public async Task<User?> GetUserById(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        long id)
    {
        using var context = await contextFactory.CreateDbContextAsync();
        return await context.Users.FindAsync(id);
    }

    [GraphQLDescription("Get all vehicles")]
    public async Task<IEnumerable<Vehicle>> GetVehicles(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory)
    {
        using var context = await contextFactory.CreateDbContextAsync();
        return await context.Vehicles.ToListAsync();
    }

    [GraphQLDescription("Get vehicle by ID")]
    public async Task<Vehicle?> GetVehicleById(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        long id)
    {
        using var context = await contextFactory.CreateDbContextAsync();
        return await context.Vehicles.FindAsync(id);
    }

    [GraphQLDescription("Get vehicles by user ID")]
    public async Task<IEnumerable<Vehicle>> GetUserVehicles(
        [Service] IDbContextFactory<ApplicationDbContext> contextFactory,
        long userId)
    {
        using var context = await contextFactory.CreateDbContextAsync();
        return await context.Vehicles.Where(v => v.UserId == userId).ToListAsync();
    }
}