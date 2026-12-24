using System.Text.Json;
using Bunit;
using Bunit.TestDoubles;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Synthesia2Midi.Components.Pages;
using Synthesia2Midi.Data;
using Synthesia2Midi.Data.Entities;
using Synthesia2Midi.Models;
using Synthesia2Midi.Services;
using Xunit;

namespace Synthesia2Midi.UiTests;

/// Choix de la méthode de lecture sur la page « Nouvelle conversion ».
public sealed class NewConversionTests : TestContext
{
    private const string VideoUrl = "https://www.youtube.com/watch?v=3f-UK94OMs4";
    private readonly SqliteConnection _connection = new("Data Source=:memory:");

    public NewConversionTests()
    {
        _connection.Open();
        JSInterop.Mode = JSRuntimeMode.Loose;
        Services.AddDbContext<AppDbContext>(o => o.UseSqlite(_connection), ServiceLifetime.Transient);
        Services.AddSingleton<ConversionQueue>();
        Services.AddSingleton<ThresholdPreviewService>();
        Services.AddSupplyValueFromQueryProvider();
        Db().Database.EnsureCreated();
    }

    private AppDbContext Db() => Services.GetRequiredService<AppDbContext>();

    private static ConversionSettings SettingsOf(Conversion c) => JsonSerializer.Deserialize<ConversionSettings>(c.SettingsJson)!;

    private IRenderedComponent<NewConversion> OpenWithUrl()
    {
        var page = RenderComponent<NewConversion>();
        page.Find("#video-url").Input(VideoUrl);
        return page;
    }

    private static void Choose(IRenderedComponent<NewConversion> page, string label) =>
        page.FindAll("[aria-labelledby=engine-label] button").Single(b => b.TextContent.Contains(label)).Click();

    private static string Chosen(IRenderedComponent<NewConversion> page) =>
        page.FindAll("[aria-labelledby=engine-label] button").Single(b => b.GetAttribute("aria-checked") == "true").TextContent.Trim();

    private static void Submit(IRenderedComponent<NewConversion> page) => page.Find(".s2m-actionbar button").Click();

    [Fact]
    public void Touches_est_choisi_par_defaut_et_ses_reglages_sont_enregistres()
    {
        var page = OpenWithUrl();
        Assert.Equal("Touches", Chosen(page));
        page.Find("input[aria-label='Début (mm:ss)']").Input("00:10");
        Submit(page);

        var s = SettingsOf(Assert.Single(Db().Conversions.ToList()));
        Assert.Equal(ReadingEngine.Keys, s.Engine);
        Assert.Equal(TimeSpan.FromSeconds(10), s.Start);
    }

    [Fact]
    public void Un_extrait_invalide_bloque_Touches_mais_pas_Barres()
    {
        var page = OpenWithUrl();
        page.Find("input[aria-label='Début (mm:ss)']").Input("01:00");
        page.Find("input[aria-label='Fin (mm:ss)']").Input("00:30");
        page.FindAll("[aria-labelledby=hands-label] button")[1].Click();
        Submit(page);
        Assert.Empty(Db().Conversions.ToList());
        Assert.Contains("La fin doit venir après le début", page.Markup);

        Choose(page, "Barres");
        Assert.Empty(page.FindAll("input[aria-label='Début (mm:ss)']"));
        Assert.Empty(page.FindAll("#kb-height"));
        Assert.Empty(page.FindAll("#threshold"));
        Assert.Empty(page.FindAll("[aria-labelledby=hands-label]"));
        Assert.Empty(page.FindAll(".s2m-video-line"));
        Assert.Contains("sert seulement à la partition", page.Markup);
        Submit(page);

        var conversion = Assert.Single(Db().Conversions.ToList());
        var s = SettingsOf(conversion);
        Assert.Equal(ReadingEngine.Bars, s.Engine);
        Assert.Null(s.Start);
        Assert.Null(s.End);
        Assert.False(s.SeparateHandsByColor);
        Assert.EndsWith($"/conversions/{conversion.Id}", Services.GetRequiredService<FakeNavigationManager>().Uri);
    }

    [Fact]
    public void Revenir_a_Touches_retrouve_les_reglages_saisis()
    {
        var page = OpenWithUrl();
        page.Find("input[aria-label='Début (mm:ss)']").Input("00:42");
        Choose(page, "Barres");
        Choose(page, "Touches");
        Assert.Equal("00:42", page.Find("input[aria-label='Début (mm:ss)']").GetAttribute("value"));
    }

    [Theory]
    [InlineData("""{"Engine":1,"DetectTempo":false}""", "Barres (à l'essai)")]
    [InlineData("""{"KeyboardHeight":0.58,"Threshold":135,"Start":"00:00:02","SeparateHandsByColor":true}""", "Touches")]
    [InlineData("""{"Engine":7}""", "Touches")]
    public void Refaire_reprend_la_methode(string settings, string expected)
    {
        var previous = new Conversion { Title = "Ancienne", SourceUrl = VideoUrl, SettingsJson = settings };
        var db = Db();
        db.Conversions.Add(previous);
        db.SaveChanges();

        Services.GetRequiredService<FakeNavigationManager>().NavigateTo($"/nouvelle?depuis={previous.Id}");
        var page = RenderComponent<NewConversion>();
        page.WaitForAssertion(() => Assert.Equal(expected, Chosen(page)));
        Assert.Contains("Réglages repris de « Ancienne »", page.Markup);
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        _connection.Dispose();
    }
}
