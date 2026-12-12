using Godot;

namespace Alcala.Ui;

/// <summary>Rótulo bajo el cursor, ayuda de teclas y avisos breves.</summary>
public partial class Hud : Control
{
    private Label rotulo = null!;
    private Label aviso = null!;
    private Tween? tweenAviso;

    public override void _Ready()
    {
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        MouseFilter = MouseFilterEnum.Ignore;

        var cartela = new PanelContainer { Position = new Vector2(32, 28), MouseFilter = MouseFilterEnum.Ignore };
        cartela.AddThemeStyleboxOverride("panel", Estilo.Caja(new Color(0.10f, 0.15f, 0.17f, 0.84f)));
        AddChild(cartela);
        var margen = new MarginContainer { MouseFilter = MouseFilterEnum.Ignore };
        margen.AddThemeConstantOverride("margin_left", 24);
        margen.AddThemeConstantOverride("margin_right", 28);
        margen.AddThemeConstantOverride("margin_top", 15);
        margen.AddThemeConstantOverride("margin_bottom", 18);
        cartela.AddChild(margen);
        var cabecera = new VBoxContainer { MouseFilter = MouseFilterEnum.Ignore };
        cabecera.AddThemeConstantOverride("separation", 0);
        margen.AddChild(cabecera);
        var fecha = new Label { Text = "ALCALÁ DE HENARES  ·  1620", MouseFilter = MouseFilterEnum.Ignore };
        fecha.AddThemeFontSizeOverride("font_size", 16);
        fecha.AddThemeColorOverride("font_color", new Color(0.68f, 0.70f, 0.65f));
        cabecera.AddChild(fecha);
        var lugar = new Label { Text = "Calle Mayor", MouseFilter = MouseFilterEnum.Ignore };
        lugar.AddThemeFontOverride("font", Estilo.Fuente("600-normal"));
        lugar.AddThemeFontSizeOverride("font_size", 37);
        lugar.AddThemeColorOverride("font_color", Estilo.Papel);
        cabecera.AddChild(lugar);
        var noche = new Label { Text = "Bajo los soportales", MouseFilter = MouseFilterEnum.Ignore };
        noche.AddThemeFontOverride("font", Estilo.Fuente("400-italic"));
        noche.AddThemeFontSizeOverride("font_size", 20);
        noche.AddThemeColorOverride("font_color", new Color(0.68f, 0.70f, 0.65f));
        cabecera.AddChild(noche);

        rotulo = new Label { Visible = false, MouseFilter = MouseFilterEnum.Ignore };
        rotulo.AddThemeFontOverride("font", Estilo.Fuente("600-normal"));
        rotulo.AddThemeFontSizeOverride("font_size", 26);
        rotulo.AddThemeColorOverride("font_color", Estilo.Papel);
        rotulo.AddThemeColorOverride("font_outline_color", new Color(0, 0, 0, 0.9f));
        rotulo.AddThemeConstantOverride("outline_size", 8);
        AddChild(rotulo);

        var ayuda = new Label
        {
            Text = "Clic: andar o examinar   ·   D: diario   ·   F5: guardar   ·   F9: cargar",
            MouseFilter = MouseFilterEnum.Ignore,
        };
        ayuda.AddThemeFontSizeOverride("font_size", 20);
        ayuda.AddThemeColorOverride("font_color", new Color(1, 1, 1, 0.55f));
        ayuda.AddThemeColorOverride("font_outline_color", new Color(0, 0, 0, 0.8f));
        ayuda.AddThemeConstantOverride("outline_size", 6);
        AddChild(ayuda);
        ayuda.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomLeft);
        ayuda.OffsetLeft = 32;
        ayuda.OffsetTop = -50;
        ayuda.GrowVertical = GrowDirection.Begin;

        aviso = new Label { Modulate = new Color(1, 1, 1, 0), MouseFilter = MouseFilterEnum.Ignore };
        aviso.AddThemeFontOverride("font", Estilo.Fuente("600-normal"));
        aviso.AddThemeFontSizeOverride("font_size", 28);
        aviso.AddThemeColorOverride("font_color", new Color(0.89f, 0.73f, 0.47f));
        aviso.AddThemeColorOverride("font_outline_color", new Color(0, 0, 0, 0.9f));
        aviso.AddThemeConstantOverride("outline_size", 8);
        AddChild(aviso);
        aviso.SetAnchorsAndOffsetsPreset(LayoutPreset.CenterTop);
        aviso.OffsetTop = 40;
        aviso.GrowHorizontal = GrowDirection.Both;
        aviso.HorizontalAlignment = HorizontalAlignment.Center;
    }

    public void MostrarRotulo(string? texto, Vector2 posicionPantalla)
    {
        if (string.IsNullOrEmpty(texto))
        {
            rotulo.Visible = false;
            return;
        }
        rotulo.Text = texto;
        rotulo.Visible = true;
        rotulo.Position = posicionPantalla + new Vector2(22, 18);
    }

    public void Avisar(string texto)
    {
        aviso.Text = texto;
        tweenAviso?.Kill();
        tweenAviso = CreateTween();
        tweenAviso.TweenProperty(aviso, "modulate:a", 1f, 0.2f);
        tweenAviso.TweenInterval(1.8f);
        tweenAviso.TweenProperty(aviso, "modulate:a", 0f, 0.6f);
    }
}
