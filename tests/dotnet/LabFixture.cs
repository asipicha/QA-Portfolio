using System.Diagnostics;
using System.Text.Json;
using NUnit.Framework;
using RestSharp;

namespace QualityLab.Tests;

public abstract class LabFixture
{
    private Process? _server;
    private string? _temp;
    protected string BaseUrl = "";
    protected RestClient Client = null!;
    protected string Username = "";
    protected const string Password = "practice-password-123";
    protected string Token = "";

    private static string Root()
    {
        var configured = Environment.GetEnvironmentVariable("QA_ROOT");
        if (!string.IsNullOrEmpty(configured)) return configured;
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir != null; dir = dir.Parent)
        if (File.Exists(Path.Combine(dir.FullName, "app", "server.py"))) return dir.FullName;
        throw new DirectoryNotFoundException("Set QA_ROOT to the repository root.");
    }

    [SetUp]

    public async Task StartLab()
    {
        _temp = Path.Combine(Path.GetTempPath(), "qualitylab-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(_temp);
        var start = new ProcessStartInfo(Environment.GetEnvironmentVariable("QA_PYTHON") ?? "python3")
        {
            WorkingDirectory = Root(), UseShellExecute = false, RedirectStandardOutput = true, CreateNoWindow = true
        };
        foreach (var arg in new[] { "-m", "app.server", "--port", "0", "--db", Path.Combine(_temp, "lab.db") }) start.ArgumentList.Add(arg);
        try
        {
            _server = Process.Start(start) ?? throw new InvalidOperationException("Could not start test target");
            var line = await _server.StandardOutput.ReadLineAsync().WaitAsync(TimeSpan.FromSeconds(15));
            if (line is null || !line.StartsWith("QualityLab listening on 127.0.0.1:")) throw new InvalidOperationException("Unexpected server startup: " + line);
            BaseUrl = "http://" + line.Split(' ').Last();
            Client = new RestClient(new RestClientOptions(BaseUrl) { Timeout = TimeSpan.FromSeconds(10) });
            Username = "qa_" + Guid.NewGuid().ToString("N")[..12];
            var registered = await Send(Method.Post, "/api/auth/register", new { username = Username, password = Password }, false);
            Code(registered, 201);
            var login = await Send(Method.Post, "/api/auth/login", new { username = Username, password = Password }, false);
            Code(login, 200);
            Token = Json(login).GetProperty("token").GetString()!;
        }
        catch
        {
            StopLab();
            throw;
        }
    }

    protected async Task<RestResponse> Send(Method method, string path, object? body = null, bool authenticated = true, string? token = null)
    {
        var request = new RestRequest(path, method);
        if (authenticated) request.AddHeader("Authorization", "Bearer " + (token ?? Token));
        if (body is not null) request.AddJsonBody(body);
        return await Client.ExecuteAsync(request);
    }
    protected static void Code(RestResponse r, int expected) => Assert.That((int)r.StatusCode, Is.EqualTo(expected), r.Content ?? r.ErrorMessage);
    protected static JsonElement Json(RestResponse r) => JsonSerializer.Deserialize<JsonElement>(r.Content ?? "null");
    protected async Task<int> TaskId(string title)
    {
        var r = await Send(Method.Post, "/api/tasks", new { title });
        Code(r, 201);
        return Json(r).GetProperty("id").GetInt32();
    }
    protected async Task Cart(int quantity = 1)
    {
        Code(await Send(Method.Put, "/api/cart/2", new { quantity }), 200);
    }
    [TearDown]
    public void StopLab()
    {
        Client?.Dispose();
        Client = null!;
        if (_server is not null)
        {
            if (!_server.HasExited)
            {
                _server.Kill(entireProcessTree: true);
                _server.WaitForExit(5000);
            }
            _server.Dispose();
            _server = null;
        }
        if (_temp is not null && Directory.Exists(_temp)) Directory.Delete(_temp, true);
        _temp = null;
    }
}
