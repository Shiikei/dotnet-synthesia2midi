using System.Text.RegularExpressions;

namespace Synthesia2Midi.Components.Ui;

/// <summary>
/// Phrases affichées pour le moteur « Barres ». Les scripts Python écrivent des messages courts et
/// sans accents, faits pour un journal ; ici, ils deviennent lisibles. Un message inconnu est
/// affiché tel quel : mieux vaut une phrase brute qu'une alerte perdue.
/// </summary>
public static partial class BarsText
{
    private static readonly (Regex Pattern, string Text)[] Alerts =
    [
        (UnexplainedLines(), "$1 % des lignes lues à l'écran n'ont pas été comprises : quelques notes peuvent manquer."),
        (MissedKey(), "$1 : $2 barres vues sans donner de note. Des notes manquent sans doute sur cette touche."),
        (RemovedNotes(), "$1 notes retirées, car le clavier n'était pas à l'écran à ce moment-là."),
        (KeptNotes(), "$1 notes gardées alors que le clavier semblait absent de l'image : à vérifier."),
        (SuspectBlackKeys(), "$1 touches noires peut-être fausses, à cause de flammes ou de halos. Elles sont restées dans le MIDI."),
        (MissingFrames(), "Il manque 1 image toutes les $1 dans la vidéo : le rythme peut être un peu irrégulier."),
        (OctaveShift(), "D'après le son, les notes seraient décalées de $1 demi-tons (12 = une octave)."),
        (LightBackground(), "Fond clair retiré avant la lecture."),
        (Exact("decor changeant"), "Le décor derrière les barres change pendant la vidéo : quelques notes peuvent manquer."),
        (Exact("vitesse peu fiable"), "La vitesse des barres est mal mesurée : le rythme peut être faux."),
        (Exact("contact a verifier"), "Le calage des notes sur la vidéo est moins sûr : elles peuvent être un peu en avance ou en retard."),
        (Exact("clavier incomplet, octave confirmee par le son"), "Le clavier n'est pas entier à l'image. L'octave a été confirmée par le son."),
        (Exact("clavier incomplet, octave non verifiee"), "Le clavier n'est pas entier à l'image, et l'octave n'a pas pu être vérifiée."),
    ];

    public static string Alert(string raw)
    {
        var text = raw.Trim();
        foreach (var (pattern, replacement) in Alerts)
        {
            if (pattern.IsMatch(text))
            {
                return pattern.Replace(text, replacement);
            }
        }
        return text;
    }

    private static Regex Exact(string text) => new($"^{Regex.Escape(text)}$", RegexOptions.CultureInvariant);

    [GeneratedRegex(@"^(\d+) % de lignes inexpliquees$")]
    private static partial Regex UnexplainedLines();

    [GeneratedRegex(@"^(\S+) : (\d+) barres vues sans note$")]
    private static partial Regex MissedKey();

    [GeneratedRegex(@"^(\d+) notes retirees, clavier absent$")]
    private static partial Regex RemovedNotes();

    [GeneratedRegex(@"^clavier mal reconnu : (\d+) notes hors periode visible, gardees$")]
    private static partial Regex KeptNotes();

    [GeneratedRegex(@"^(\d+) fausses noires probables \(flammes ou halo\)$")]
    private static partial Regex SuspectBlackKeys();

    [GeneratedRegex(@"^il manque 1 image toutes les (\d+)$")]
    private static partial Regex MissingFrames();

    [GeneratedRegex(@"^OCTAVE : le son indique ([+-]\d+) demi-tons$")]
    private static partial Regex OctaveShift();

    [GeneratedRegex(@"^fond clair retire \(\d+\)$")]
    private static partial Regex LightBackground();
}
