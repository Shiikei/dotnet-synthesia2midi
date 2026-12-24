namespace Synthesia2Midi.Services.Abstractions;

/// Moteur « Barres » : lit les barres qui tombent avec les scripts Python du dossier lecture/
/// (auto.py enchaîne tout). Le clavier, la vitesse et le contact sont trouvés seuls : aucun réglage.
public interface IBarsReadingService
{
    /// Lit toute la vidéo et renvoie un résultat déjà vérifié. Lève une exception si la lecture
    /// échoue pour une raison technique (délai dépassé, vidéo interrompue, fichier manquant…).
    Task<BarsReading> ReadAsync(string videoPath, string conversionDirectory, CancellationToken cancellationToken);
}

/// <summary>
/// Issue d'une lecture. Soit un MIDI (<see cref="MidiPath"/>), soit un refus
/// (<see cref="RefusalReason"/>) : le script a tout lu, mais juge le résultat trop peu fiable.
/// </summary>
public sealed record BarsReading(string? MidiPath, string ReportPath, string? RefusalReason)
{
    /// Début d'ErrorMessage pour un refus. Le statut enregistré reste Failed : une ancienne version
    /// de l'application ne saurait pas relire un statut inconnu, et n'ouvrirait plus l'historique.
    public const string RefusedPrefix = "[BARRES_REFUSED] ";

    public static bool IsRefusal(string? errorMessage) => errorMessage?.StartsWith(RefusedPrefix, StringComparison.Ordinal) == true;

    /// Le motif à afficher, sans le préfixe.
    public static string? Reason(string? errorMessage) => IsRefusal(errorMessage) ? errorMessage![RefusedPrefix.Length..] : errorMessage;
}
