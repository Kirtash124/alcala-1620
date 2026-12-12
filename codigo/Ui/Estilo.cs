using Alcala.Reglas;
using Godot;

namespace Alcala.Ui;

/// <summary>Colores y recursos de la interfaz, en un solo sitio.</summary>
public static class Estilo
{
    public static readonly Color Papel = new(0.85f, 0.83f, 0.75f);
    public static readonly Color Tinta = new(0.16f, 0.20f, 0.21f);
    public static readonly Color PapelApagado = new(0.34f, 0.36f, 0.34f);
    public static readonly Color Oro = new(0.45f, 0.28f, 0.16f);
    public static readonly Color Sangre = new(0.54f, 0.20f, 0.17f);
    public static readonly Color Exito = new(0.22f, 0.36f, 0.28f);
    public static readonly Color Fondo = new(0.83f, 0.81f, 0.72f, 1f);

    public static Color ColorFacultad(Facultad f) => f switch
    {
        Facultad.Entendimiento => new Color(0.19f, 0.34f, 0.41f),
        Facultad.Memoria => new Color(0.45f, 0.30f, 0.13f),
        _ => new Color(0.38f, 0.25f, 0.39f),
    };

    public static string Hex(Color c) => c.ToHtml(false);

    public static Font Fuente(string peso = "400-normal") =>
        GD.Load<Font>($"res://fuentes/eb-garamond-latin-{peso}.woff2");

    /// <summary>Papel fijo bajo el texto: el grano nunca afecta a la legibilidad.</summary>
    public static void PonerPapel(PanelContainer panel)
    {
        var fondo = new ColorRect
        {
            Name = "Papel",
            MouseFilter = Control.MouseFilterEnum.Ignore,
            ShowBehindParent = true,
            Material = new ShaderMaterial { Shader = GD.Load<Shader>("res://arte/acuarela/papel.gdshader") },
        };
        panel.AddChild(fondo);
        fondo.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
    }

    public static StyleBoxFlat Caja(Color fondo, Color? borde = null, int bordeIzq = 0)
    {
        var caja = new StyleBoxFlat { BgColor = fondo };
        if (borde is Color b)
        {
            caja.BorderColor = b;
            caja.BorderWidthLeft = bordeIzq;
        }
        caja.ContentMarginLeft = caja.ContentMarginRight = 0;
        return caja;
    }
}
