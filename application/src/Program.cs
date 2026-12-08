using System.Net;

var builder = WebApplication.CreateBuilder(args);
var name = WebUtility.HtmlEncode(builder.Configuration["Hospital:Name"] ?? "Demo Hospital");
var id = builder.Configuration["Hospital:Id"] ?? "demo";
var database = new HospitalDatabase(builder.Configuration["Hospital:Database"] ?? "hospital.db");
database.Initialize(id);

var app = builder.Build();
app.MapGet("/", (HttpResponse response) =>
{
    response.Headers.CacheControl = "no-store";
    var profile = WebUtility.HtmlEncode(database.ReadProfile());
    var departments = database.ReadDepartments();
    var rows = string.Join("", departments.Select(department =>
        $"<tr><th scope='row'>{WebUtility.HtmlEncode(department.Name)}</th><td>{department.Patients}</td><td>{department.Appointments}</td></tr>"));
    return Page(name, $"""
        <p>{profile}</p>
        <dl><div><dt>Sample patients</dt><dd>{departments.Sum(d => d.Patients)}</dd></div>
        <div><dt>Sample appointments</dt><dd>{departments.Sum(d => d.Appointments)}</dd></div></dl>
        <h2>Departments</h2>
        <table><thead><tr><th>Department</th><th>Patients</th><th>Appointments</th></tr></thead><tbody>{rows}</tbody></table>
        <p><a href="/about/v1">About this hospital</a></p>
        """);
});
app.MapGet("/healthz", () =>
{
    _ = database.ReadDepartments();
    return Results.Text("ok");
});
app.MapGet("/about/v1", (HttpResponse response) =>
{
    response.Headers.CacheControl = "public, max-age=86400";
    return Page(name, "<p>This hospital is a synthetic environment for learning infrastructure operations.</p><p><a href='/'>Dashboard</a></p>");
});
app.Run("http://127.0.0.1:5000");

static IResult Page(string name, string content) => Results.Content($$"""
    <!doctype html>
    <html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>{{name}}</title>
    <style>
    *{box-sizing:border-box}body{margin:0;background:#f1f6f7;color:#14292f;font:1rem/1.55 system-ui}
    main{max-width:52rem;margin:auto;padding:3rem 1.25rem}h1{font-size:clamp(2rem,7vw,3.75rem);margin:0}
    dl{display:flex;flex-wrap:wrap;gap:1rem}dl div,table{background:#fff;border:1px solid #d5e2e4;border-radius:.65rem}
    dl div{flex:1;min-width:12rem;padding:1rem}dd{font-size:2rem;margin:0;color:#155d55}
    table{width:100%;border-spacing:0;text-align:left}th,td{padding:.75rem;border-bottom:1px solid #d5e2e4}
    tbody tr:last-child>*{border-bottom:0}a{color:#145c54}
    </style>
    <main><h1>{{name}}</h1>{{content}}</main></html>
    """, "text/html; charset=utf-8");
