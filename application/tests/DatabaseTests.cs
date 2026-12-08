using Microsoft.Data.Sqlite;
using Xunit;

public sealed class DatabaseTests
{
    [Fact]
    public void ReinitializationPreservesSyntheticChangesAndRejectsAnotherHospital()
    {
        var path = Path.Combine(Path.GetTempPath(), $"hospital-test-{Guid.NewGuid():N}.db");
        try
        {
            var database = new HospitalDatabase(path);
            database.Initialize("1");
            Assert.Equal(3, database.ReadDepartments().Count);

            using (var connection = new SqliteConnection($"Data Source={path}"))
            {
                connection.Open();
                using var command = connection.CreateCommand();
                command.CommandText = "UPDATE departments SET patients = 99 WHERE name = 'Diagnostics'";
                command.ExecuteNonQuery();
            }

            var replacement = new HospitalDatabase(path);
            replacement.Initialize("1");
            Assert.Equal(99, replacement.ReadDepartments().Single(row => row.Name == "Diagnostics").Patients);
            Assert.Throws<InvalidOperationException>(() => replacement.Initialize("2"));
        }
        finally
        {
            SqliteConnection.ClearAllPools();
            File.Delete(path);
        }
    }
}
