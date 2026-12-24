using System.Text.Json;

namespace Synthesia2Midi.Services;

/// <summary>
/// Rapport JSON écrit par lecture/auto.py. Seule façon de le lire, à la fin de la lecture comme à
/// l'affichage : un rapport accepté une fois ne peut donc pas être mal relu plus tard.
/// </summary>
public sealed record BarsReport(string Video, string? Status, IReadOnlyList<string> Alerts)
{
    /// Nom du rapport gardé avec la conversion, à côté du MIDI.
    public const string FileName = "barres_rapport.json";

    /// Statut d'une lecture refusée par le script (code de sortie 2).
    public const string RefusedStatus = "LECTURE RATEE";

    public static string PathFor(Guid conversionId) => Path.Combine(
        Environment.GetEnvironmentVariable("DATA_DIR") ?? "/data", "conversions", conversionId.ToString(), FileName);

    /// Le rapport, ou null s'il manque ou n'a pas la forme attendue.
    public static BarsReport? TryLoad(string path)
    {
        try
        {
            if (!File.Exists(path))
            {
                return null;
            }

            using var document = JsonDocument.Parse(File.ReadAllText(path));
            var root = document.RootElement;
            if (root.ValueKind != JsonValueKind.Object
                || !root.TryGetProperty("video", out var video) || video.ValueKind != JsonValueKind.String
                || !root.TryGetProperty("alertes", out var alerts) || alerts.ValueKind != JsonValueKind.Array
                || alerts.EnumerateArray().Any(a => a.ValueKind != JsonValueKind.String))
            {
                return null;
            }

            string? status = null;
            if (root.TryGetProperty("statut", out var s))
            {
                if (s.ValueKind != JsonValueKind.String)
                {
                    return null;
                }
                status = s.GetString();
            }

            return new BarsReport(video.GetString()!, status, alerts.EnumerateArray().Select(a => a.GetString()!).ToList());
        }
        catch (Exception ex) when (ex is JsonException or IOException or UnauthorizedAccessException)
        {
            return null;
        }
    }
}
