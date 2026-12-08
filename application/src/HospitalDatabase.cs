using Microsoft.Data.Sqlite;

public sealed class HospitalDatabase(string path)
{
    private SqliteConnection Open()
    {
        var connection = new SqliteConnection(new SqliteConnectionStringBuilder { DataSource = path }.ToString());
        connection.Open();
        return connection;
    }

    public void Initialize(string id)
    {
        using var connection = Open();
        using var transaction = connection.BeginTransaction();
        using var command = connection.CreateCommand();
        command.Transaction = transaction;
        command.CommandText = """
            CREATE TABLE IF NOT EXISTS hospital (slot INTEGER PRIMARY KEY CHECK(slot = 1), id TEXT NOT NULL);
            INSERT OR IGNORE INTO hospital VALUES (1, $id);
            SELECT id FROM hospital WHERE slot = 1;
            """;
        command.Parameters.AddWithValue("$id", id);
        if (!Equals(command.ExecuteScalar(), id))
            throw new InvalidOperationException("The database belongs to another hospital.");

        command.CommandText = """
            CREATE TABLE IF NOT EXISTS departments (
                name TEXT PRIMARY KEY, patients INTEGER NOT NULL, appointments INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS profile (
                slot INTEGER PRIMARY KEY CHECK(slot = 1), summary TEXT NOT NULL);
            INSERT OR IGNORE INTO profile VALUES (1, 'A synthetic hospital with outpatient, inpatient and diagnostic services.');
            CREATE TABLE IF NOT EXISTS verification (marker TEXT PRIMARY KEY);
            INSERT OR IGNORE INTO departments VALUES
                ('General Medicine', 32, 18), ('Outpatient Care', 20, 27), ('Diagnostics', 12, 16);
            """;
        command.ExecuteNonQuery();
        transaction.Commit();
    }

    public string ReadProfile()
    {
        using var connection = Open();
        using var command = connection.CreateCommand();
        command.CommandText = "SELECT summary FROM profile WHERE slot = 1";
        return (string)command.ExecuteScalar()!;
    }

    public IReadOnlyList<Department> ReadDepartments()
    {
        using var connection = Open();
        using var command = connection.CreateCommand();
        command.CommandText = "SELECT name, patients, appointments FROM departments ORDER BY name";
        using var reader = command.ExecuteReader();
        var departments = new List<Department>();
        while (reader.Read())
            departments.Add(new Department(reader.GetString(0), reader.GetInt32(1), reader.GetInt32(2)));
        return departments;
    }
}

public record Department(string Name, int Patients, int Appointments);
