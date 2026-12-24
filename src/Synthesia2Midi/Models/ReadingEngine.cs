namespace Synthesia2Midi.Models;

/// Façon de lire la vidéo.
public enum ReadingEngine
{
    /// Moteur d'origine : luminosité des touches du clavier.
    Keys,

    /// Expérimental : barres qui tombent, lues par les scripts Python du dossier lecture/.
    /// Vidéo entière, une seule piste ; hauteur du clavier, seuil, extrait et mains sont ignorés.
    Bars,
}
