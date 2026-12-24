using Melanchall.DryWetMidi.Core;
using Melanchall.DryWetMidi.Interaction;
// Même alias que DryWetMidiWriterService : DryWetMidi a aussi un type NoteEvent.
using NoteEvent = Synthesia2Midi.Services.Abstractions.NoteEvent;

namespace Synthesia2Midi.Services;

/// Relit un .mid en événements de l'application (secondes, une seule piste), pour préparer la partition.
public static class MidiNoteReader
{
    public static IReadOnlyList<NoteEvent> Read(string midiPath)
    {
        var file = MidiFile.Read(midiPath);
        var tempo = file.GetTempoMap();
        double Seconds(long time) => TimeConverter.ConvertTo<MetricTimeSpan>(time, tempo).TotalMicroseconds / 1_000_000.0;

        // À temps égal, la fin d'une note passe avant le début de la suivante sur la même touche.
        return file.GetNotes()
            .SelectMany(n => new[]
            {
                new NoteEvent(n.NoteNumber, Seconds(n.Time), true, n.Velocity, 0),
                new NoteEvent(n.NoteNumber, Seconds(n.Time + n.Length), false, 0, 0),
            })
            .OrderBy(e => e.TimestampSeconds)
            .ThenBy(e => e.IsNoteOn)
            .ToList();
    }
}
