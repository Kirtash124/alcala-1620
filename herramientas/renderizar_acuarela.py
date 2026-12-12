"""Renderiza la dirección pictórica en Blender 5.2.

blender --background --python herramientas/renderizar_acuarela.py -- --vista
blender --background --python herramientas/renderizar_acuarela.py -- --piezas

La geometría, los encuadres y los recortes proceden del kit original. Se guarda
una escena .blend editable y recursos separados, sin sustituir el arte original.
"""
import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(RAIZ / "herramientas/blender"))
sys.path.append(str(RAIZ / ".blender-deps"))

import bpy
import kit_calle_mayor as KIT
import acuarela


def iluminar():
    """Mismo esquema al construir de cero o al reabrir el archivo editable."""
    for ob in list(bpy.context.scene.objects):
        if ob.type == "LIGHT":
            bpy.data.objects.remove(ob, do_unlink=True)
    KIT.LUNA_FUERZA = 1.0
    KIT.LUNA_COLOR = (0.55, 0.68, 0.86)
    KIT.CIELO_COLOR = (0.09, 0.13, 0.17)
    KIT.CIELO_FUERZA = 0.45
    KIT.EXPOSICION = 0.45
    luces = []
    for casa in KIT.CASAS:
        for sx, tipo in casa.altos.items():
            if tipo.endswith("luz"):
                luces.append(("area", f"Luz_{casa.id}_{sx}", (casa.x0 + sx + 0.5, -1.6, 5.85),
                              42.0, KIT.CALIDA, (0.7, 0.7)))
    luces += [("punto", "VelaHornacina", (13.0, -2.05, 1.305), 8.0, KIT.CALIDA, 0.09),
              ("punto", "CandilCereria", (21.7, -3.1, 1.45), 20.0, KIT.CALIDA, 0.15)]
    KIT.Iluminacion(luces)
    bpy.data.objects["Luna"].data.angle = 0.18


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vista", action="store_true")
    parser.add_argument("--piezas", action="store_true")
    parser.add_argument("--muestras", type=int, default=32)
    parser.add_argument("--abrir", type=Path, help="reutilizar una escena ya construida")
    parser.add_argument("--repintar", action="store_true", help="actualizar proyecciones y luz al abrir una escena")
    parser.add_argument("--solo", nargs="+", help="exportar solo estas piezas; «suelo» para el fondo")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    destino = RAIZ / "arte/acuarela"
    destino.mkdir(parents=True, exist_ok=True)
    blend = RAIZ / "arte/blender/calle_mayor_acuarela.blend"
    blend.parent.mkdir(parents=True, exist_ok=True)
    if args.abrir:
        bpy.ops.wm.open_mainfile(filepath=str(args.abrir.resolve()))
    else:
        KIT.BL.reiniciar(hilos=8)
        KIT.MAT.vaciar()
        # La miniatura devocional existente no necesita regenerarse.
        KIT.pintura_hornacina = lambda: KIT.DIR_TEXTURAS / "pintura_hornacina.png"
        KIT.construir_calle(suelo_detallado=True)
        acuarela.compositor()

    scene = bpy.context.scene
    fichas = json.loads((RAIZ / "herramientas/datos/calle_mayor.json").read_text(encoding="utf-8"))["fichas"]
    if not args.abrir or args.repintar:
        for pieza in [*KIT.CASAS, *KIT.OBJETOS]:
            ob = bpy.data.objects[pieza.id]
            ficha = fichas[pieza.id]
            imagen = bpy.data.images.load(str(destino / "texturas" / f"{pieza.id}.png"), check_existing=True)
            acuarela.proyectar_pintura(ob, imagen, *ficha["tamano"], ficha["ancla"], pieza.origen())
        imagen_suelo = bpy.data.images.load(str(destino / "texturas/suelo.png"), check_existing=True)
        for ob in scene.objects:
            if ob.type == "MESH" and ob.name.startswith("suelo"):
                acuarela.proyectar_pintura(ob, imagen_suelo, 3200, 1800, (KIT.SUELO_OX, KIT.SUELO_OY))
        iluminar()
        # La piedra menuda se sugiere con pintura; su relieve literal distraía del trazo.
        for nombre in ("suelo_cantos", "suelo_barro", "suelo_agua"):
            bpy.data.objects[nombre].hide_render = True
        for n in scene.compositing_node_group.nodes:
            if n.bl_idname == "CompositorNodeKuwahara":
                n.inputs["Size"].default_value = 3.8
        scene["direccion_artistica"] = "Acuarela nocturna: pigmento proyectado sobre geometría, luces y sombras en Cycles."
    acuarela.configurar_dispositivo()
    scene.render.threads_mode = "AUTO"
    scene.cycles.samples = args.muestras
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True

    meshes = [o for o in scene.objects if o.type == "MESH"]
    for o in meshes:
        o.visible_camera = True
        o.is_holdout = False
    # Encuadre general, editable al abrir el archivo.
    KIT.BL.encuadrar(1920, 1080, (210, 510), 0.70)
    acuarela.preparar_vista()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)

    if args.vista or not args.piezas:
        vista = RAIZ / "pruebas/salida/acuarela_blender.png"
        vista.parent.mkdir(parents=True, exist_ok=True)
        KIT.BL.renderizar(vista, args.muestras)

    if args.piezas:
        piezas = [*KIT.CASAS, *KIT.OBJETOS]
        for pieza in piezas:
            if args.solo and pieza.id not in args.solo:
                continue
            propios = [o for o in meshes if o.get("pieza") == pieza.id or o.name == pieza.id]
            recortan = [o for o in meshes if o not in propios and (o.name.startswith("casa_") or o.name.startswith("suelo"))]
            KIT.BL.solo_visibles(propios, recortan)
            ficha = fichas[pieza.id]
            KIT.BL.encuadrar(*ficha["tamano"], ficha["ancla"], 1, pieza.origen())
            KIT.BL.renderizar(destino / f"{pieza.id}.png", args.muestras)
        # El suelo recibe las sombras al renderizar; Godot no debe sumarlas de nuevo.
        if not args.solo or "suelo" in args.solo:
            suelo = [o for o in meshes if o.name.startswith("suelo")]
            KIT.BL.solo_visibles(suelo)
            KIT.BL.encuadrar(3200, 1800, (KIT.SUELO_OX, KIT.SUELO_OY))
            KIT.BL.renderizar(destino / "calle_mayor_suelo.png", args.muestras)
    print("ACUARELA: render terminado", flush=True)


if __name__ == "__main__":
    main()
