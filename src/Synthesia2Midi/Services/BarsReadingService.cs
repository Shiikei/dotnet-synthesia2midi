using System.Diagnostics;
using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;
using Melanchall.DryWetMidi.Common;
using Melanchall.DryWetMidi.Core;
using Melanchall.DryWetMidi.Interaction;
using Synthesia2Midi.Services.Abstractions;

namespace Synthesia2Midi.Services;

/// <summary>
/// Lance `python3 lecture/auto.py &lt;vidéo&gt; &lt;préfixe&gt;` et vérifie ce qu'il a produit.
///
/// Codes de sortie du script : 0 = MIDI écrit, 2 = lecture refusée (trop de barres inexpliquées),
/// autre = échec technique. Le code ne suffit jamais : un MIDI existe dans le dossier de travail
/// bien avant la fin du script. Rien n'est publié (output.mid) tant que le code, le rapport de
/// cette exécution et le MIDI ne sont pas tous les trois valides.
/// </summary>
public partial class BarsReadingService(ILogger<BarsReadingService> logger) : IBarsReadingService
{
    private const string Prefix = "lecture";
    private const string RefusedStatus = "LECTURE RATEE";

    /// 5 fois la plus longue lecture mesurée (4 minutes). BARS_TIMEOUT_MINUTES le change.
    private const double DefaultTimeoutMinutes = 20;

    public async Task<BarsReading> ReadAsync(string videoPath, string conversionDirectory, CancellationToken cancellationToken)
    {
        // Un dossier neuf par exécution : aucun fichier d'un essai précédent ne peut être pris pour un résultat.
        var workDirectory = Path.Combine(conversionDirectory, $"barres-{DateTime.UtcNow:yyyyMMddHHmmssfff}");
        Directory.CreateDirectory(workDirectory);
        var prefix = Path.Combine(workDirectory, Prefix);

        try
        {
            var (exitCode, output) = await RunAsync(videoPath, prefix, cancellationToken);
            logger.LogInformation("Lecture des barres : code {Code}. {Output}", exitCode, Tail(output));

            using var report = ReadReport($"{prefix}_rapport.json", videoPath);
            var status = report?.RootElement.TryGetProperty("statut", out var s) == true ? s.GetString() : null;

            if (exitCode == 2 && report is not null && status == RefusedStatus)
            {
                return new BarsReading(null, KeepReport(prefix, conversionDirectory), RefusalReason(report));
            }

            if (exitCode != 0)
            {
                throw new InvalidOperationException($"La lecture des barres a échoué (code {exitCode}). {FailureDetail(output)}".TrimEnd());
            }

            if (report is null || status is not null)
            {
                throw new InvalidOperationException("La lecture des barres s'est terminée sans rapport valide. Aucun MIDI n'est donné.");
            }

            var readMidi = $"{prefix}_auto.mid";
            if (CountNotes(readMidi) == 0)
            {
                throw new InvalidOperationException("La lecture des barres n'a trouvé aucune note dans cette vidéo.");
            }

            var reportPath = KeepReport(prefix, conversionDirectory);
            var midiPath = Path.Combine(conversionDirectory, "output.mid");
            File.Copy(readMidi, midiPath, overwrite: true); // copie telle quelle : le MIDI donné est celui du script, à l'octet près
            return new BarsReading(midiPath, reportPath, null);
        }
        finally
        {
            DeleteIntermediateFiles(workDirectory);
        }
    }

    private async Task<(int ExitCode, string Output)> RunAsync(string videoPath, string prefix, CancellationToken cancellationToken)
    {
        var psi = new ProcessStartInfo
        {
            FileName = "python3",
            WorkingDirectory = Path.GetDirectoryName(prefix)!,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        psi.ArgumentList.Add(Path.Combine(AppContext.BaseDirectory, "lecture", "auto.py"));
        psi.ArgumentList.Add(Path.GetFullPath(videoPath));
        psi.ArgumentList.Add(prefix);

        var timeout = Timeout();
        using var limit = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        limit.CancelAfter(timeout);

        using var process = Process.Start(psi) ?? throw new InvalidOperationException("Impossible de démarrer python3.");
        var stdout = process.StandardOutput.ReadToEndAsync(CancellationToken.None);
        var stderr = process.StandardError.ReadToEndAsync(CancellationToken.None);

        try
        {
            await process.WaitForExitAsync(limit.Token);
        }
        catch (OperationCanceledException)
        {
            // Python lance d'autres scripts, qui lancent ffmpeg : c'est tout l'arbre qu'il faut arrêter,
            // sinon ffmpeg continuerait à occuper le processeur pendant la conversion suivante.
            process.Kill(entireProcessTree: true);
            await process.WaitForExitAsync(CancellationToken.None).WaitAsync(TimeSpan.FromSeconds(15), CancellationToken.None);
            cancellationToken.ThrowIfCancellationRequested(); // arrêt de l'application, pas un dépassement
            throw new TimeoutException(
                $"La lecture des barres a dépassé {timeout.TotalMinutes.ToString("0.##", CultureInfo.InvariantCulture)} minutes et a été arrêtée.");
        }

        return (process.ExitCode, (await stdout + "\n" + await stderr).Trim());
    }

    private static TimeSpan Timeout() =>
        double.TryParse(Environment.GetEnvironmentVariable("BARS_TIMEOUT_MINUTES"), NumberStyles.Float, CultureInfo.InvariantCulture, out var minutes)
        && minutes > 0
            ? TimeSpan.FromMinutes(minutes)
            : TimeSpan.FromMinutes(DefaultTimeoutMinutes);

    /// Le rapport de cette exécution, ou null s'il manque, est illisible ou parle d'une autre vidéo.
    private JsonDocument? ReadReport(string path, string videoPath)
    {
        if (!File.Exists(path))
        {
            return null;
        }

        try
        {
            var report = JsonDocument.Parse(File.ReadAllText(path));
            if (report.RootElement.ValueKind == JsonValueKind.Object
                && report.RootElement.TryGetProperty("video", out var video) && video.GetString() == Path.GetFullPath(videoPath)
                && report.RootElement.TryGetProperty("alertes", out var alerts) && alerts.ValueKind == JsonValueKind.Array)
            {
                return report;
            }

            report.Dispose();
        }
        catch (JsonException ex)
        {
            logger.LogWarning(ex, "Rapport de lecture illisible : {Path}", path);
        }

        return null;
    }

    private static string RefusalReason(JsonDocument report)
    {
        var share = report.RootElement.GetProperty("alertes").EnumerateArray()
            .Select(a => UnexplainedShare().Match(a.GetString() ?? string.Empty))
            .FirstOrDefault(m => m.Success)?.Groups[1].Value;
        return share is null
            ? "Les barres de cette vidéo ne sont pas lisibles de façon fiable. Aucun MIDI n'a été créé."
            : $"Les barres de cette vidéo ne sont pas lisibles de façon fiable : {share} % de ce qui tombe à l'écran ne correspond à aucune touche. Aucun MIDI n'a été créé.";
    }

    [GeneratedRegex(@"^(\d+) % de lignes inexpliquees")]
    private static partial Regex UnexplainedShare();

    private int CountNotes(string midiPath)
    {
        if (!File.Exists(midiPath))
        {
            throw new InvalidOperationException("La lecture des barres n'a pas écrit le MIDI attendu.");
        }

        try
        {
            return MidiFile.Read(midiPath).GetNotes().Count;
        }
        catch (Exception ex) when (ex is MidiException or IOException)
        {
            logger.LogWarning(ex, "MIDI illisible : {Path}", midiPath);
            throw new InvalidOperationException("La lecture des barres a écrit un MIDI illisible.");
        }
    }

    private static string KeepReport(string prefix, string conversionDirectory)
    {
        var destination = Path.Combine(conversionDirectory, BarsReading.ReportFileName);
        File.Copy($"{prefix}_rapport.json", destination, overwrite: true);
        return destination;
    }

    /// « ECHEC contact.py lecture de la video interrompue (…) » → la cause, sans le nom du script.
    private static string FailureDetail(string output)
    {
        var line = output.Split('\n').Select(l => l.Trim()).LastOrDefault(l => l.StartsWith("ECHEC ", StringComparison.Ordinal));
        return line is null ? string.Empty : Tail(line["ECHEC ".Length..]);
    }

    private static string Tail(string text) => text.Length <= 400 ? text : "…" + text[^400..];

    /// Mesures d'images (plusieurs Mo) : inutiles une fois la lecture finie. Les petits fichiers restent pour le diagnostic.
    private void DeleteIntermediateFiles(string workDirectory)
    {
        try
        {
            foreach (var file in Directory.EnumerateFiles(workDirectory, $"{Prefix}*.npz"))
            {
                File.Delete(file);
            }
        }
        catch (IOException ex)
        {
            logger.LogWarning(ex, "Fichiers intermédiaires non supprimés dans {Path}", workDirectory);
        }
    }
}
