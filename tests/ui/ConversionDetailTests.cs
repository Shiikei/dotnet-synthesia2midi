using Bunit;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Synthesia2Midi.Components.Pages;
using Synthesia2Midi.Data;
using Synthesia2Midi.Data.Entities;
using Synthesia2Midi.Models;
using Synthesia2Midi.Services;
using Synthesia2Midi.Services.Abstractions;
using Xunit;

namespace Synthesia2Midi.UiTests;

/// Refus et rapport de lecture sur la page d'une conversion, y compris pendant qu'elle est ouverte.
public sealed class ConversionDetailTests : TestContext
{
    private readonly SqliteConnection _connection = new("Data Source=:memory:");
    private readonly string _data = Directory.CreateTempSubdirectory().FullName;

    public ConversionDetailTests()
    {
        _connection.Open();
        Environment.SetEnvironmentVariable("DATA_DIR", _data);
        JSInterop.Mode = JSRuntimeMode.Loose;
        Services.AddDbContext<AppDbContext>(o => o.UseSqlite(_connection), ServiceLifetime.Transient);
        Services.AddSingleton<ConversionProgressNotifier>();
        Db().Database.EnsureCreated();
    }

    private AppDbContext Db() => Services.GetRequiredService<AppDbContext>();

    private Conversion Add(ConversionStatus status, string? error = null, string? report = null)
    {
        var c = new Conversion { Title = "Essai", Status = status, ErrorMessage = error, SettingsJson = """{"Engine":1}""" };
        var db = Db();
        db.Conversions.Add(c);
        db.SaveChanges();
        if (report is not null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(BarsReport.PathFor(c.Id))!);
            File.WriteAllText(BarsReport.PathFor(c.Id), report);
        }
        return c;
    }

    private IRenderedComponent<ConversionDetail> Open(Conversion c) => RenderComponent<ConversionDetail>(p => p.Add(x => x.ConversionId, c.Id));

    [Theory]
    [InlineData("""{"video":"/v.mp4","alertes":["11 % de lignes inexpliquees","contact a verifier","8 notes retirees, clavier absent"]}""", 3, null)]
    [InlineData("""{"video":"/v.mp4","alertes":["alerte inconnue"]}""", 1, "alerte inconnue")]
    [InlineData("""{"video":"/v.mp4","alertes":["il manque 1 image toutes les 24"]}""", 1, "Les barres font un saut toutes les 24 images")]
    [InlineData("""{"video":"/v.mp4","alertes":[]}""", 0, "Aucune alerte")]
    [InlineData("""{"video":"/v.mp4","alertes":[42]}""", 0, "Rapport indisponible")]
    [InlineData("""{"video":"/v.mp4","alertes":""", 0, "Rapport indisponible")]
    [InlineData(null, 0, "Rapport indisponible")]
    public void Rapport(string? report, int alerts, string? text)
    {
        var page = Open(Add(ConversionStatus.Completed, report: report));
        Assert.Equal(alerts, page.FindAll(".s2m-report-list li").Count);
        if (text is not null)
        {
            Assert.Contains(text, page.Find(".s2m-report").TextContent);
        }
    }

    [Fact]
    public void Un_refus_recu_page_ouverte_s_affiche_comme_un_refus()
    {
        var c = Add(ConversionStatus.Analyzing);
        var page = Open(c);
        var db = Db();
        var row = db.Conversions.Single(x => x.Id == c.Id);
        row.Status = ConversionStatus.Failed;
        row.ErrorMessage = BarsReading.RefusedPrefix + "Le motif.";
        db.SaveChanges();
        _ = Services.GetRequiredService<ConversionProgressNotifier>().PublishAsync(new ConversionProgress(c.Id, ConversionStatus.Failed, 0, null));

        page.WaitForAssertion(() => Assert.Equal("Refusée", page.Find(".s2m-badge").TextContent.Trim()));
        Assert.Contains("Lecture refusée", page.Find(".s2m-alert").TextContent);
        Assert.Contains("Le motif.", page.Find(".s2m-alert").TextContent);
        Assert.DoesNotContain("BARRES_REFUSED", page.Markup);
        Assert.DoesNotContain("Échec", page.Markup);
        Assert.Empty(page.FindAll(".s2m-dl"));
    }

    [Fact]
    public void Un_echec_technique_reste_un_echec()
    {
        var page = Open(Add(ConversionStatus.Failed, "La vidéo n'a pas pu être lue jusqu'au bout."));
        Assert.Equal("Échec", page.Find(".s2m-badge").TextContent.Trim());
        Assert.Contains("choisissez la méthode « Touches »", page.Find(".s2m-alert").TextContent);
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        _connection.Dispose();
        Directory.Delete(_data, recursive: true);
    }
}
