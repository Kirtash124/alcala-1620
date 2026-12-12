"""Acabado pictórico nativo de Blender: pigmento, pincel seco y luz de noche.

Combina texturas pintadas con pigmento procedural en nodos editables. La pintura
se proyecta sobre las mallas reales, con iluminación y sombras de Cycles.
"""
import bpy
from base import srgb


def extender_pigmento(imagen):
    """Sangrado de textura para UV: rellena RGB fuera de la pintura, sin tocar el original.

    La silueta final procede de la malla, no del alfa de esta textura de color.
    Evita que el filtro de imagen tome negro o un color plano en los bordes.
    """
    import numpy as np
    from scipy.ndimage import distance_transform_edt
    nombre = "Pigmento extendido · " + imagen.name
    anterior = bpy.data.images.get(nombre)
    if anterior:
        anterior.colorspace_settings.name = imagen.colorspace_settings.name
        return anterior
    ancho, alto = imagen.size
    pixels = np.empty(ancho * alto * 4, dtype=np.float32)
    imagen.pixels.foreach_get(pixels)
    pixels = pixels.reshape(alto, ancho, 4)
    opaco = pixels[:, :, 3] > 0.9
    if not opaco.any():
        raise ValueError(f"La textura {imagen.name} está vacía")
    indices = distance_transform_edt(~opaco, return_distances=False, return_indices=True)
    pixels[:, :, :3] = pixels[indices[0], indices[1], :3]
    pixels[:, :, 3] = 1.0
    copia = bpy.data.images.new(nombre, width=ancho, height=alto, alpha=False, float_buffer=True)
    copia.colorspace_settings.name = imagen.colorspace_settings.name
    copia.pixels.foreach_set(pixels.ravel())
    copia.update()
    copia.pack()
    return copia


def preparar_vista():
    """Abre el archivo en la cámara de trabajo, con luces y materiales de la escena."""
    for pantalla in bpy.data.screens:
        for area in pantalla.areas:
            if area.type == "VIEW_3D":
                espacio = area.spaces.active
                espacio.region_3d.view_perspective = "CAMERA"
                espacio.shading.type = "MATERIAL"
                espacio.shading.use_scene_world = True
                espacio.shading.use_scene_lights = True
    texto = bpy.data.texts.get("LEEME · Acuarela") or bpy.data.texts.new("LEEME · Acuarela")
    texto.use_fake_user = True
    texto.clear()
    texto.write("Alcalá 1620: acuarela nocturna\n\n"
                "Escena real de Blender, con pintura proyectada sobre las mallas.\n"
                "Las texturas están empaquetadas. F12 renderiza con el acabado pictórico.\n"
                "La cámara respeta la proyección 2:1 del juego.\n"
                "Generadores y procedencia: docs/ARTE_ACUARELA.md en el repositorio.\n")
    bpy.data.orphans_purge(do_recursive=True)


def configurar_dispositivo():
    """Usa una GPU compatible y permite regenerar también en equipos sin ella."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = tipo
            prefs.get_devices()
        except (TypeError, RuntimeError):
            continue
        for device in prefs.devices:
            device.use = device.type == tipo
        if any(d.use for d in prefs.devices):
            bpy.context.scene.cycles.device = "GPU"
            return
    bpy.context.scene.cycles.device = "CPU"


def proyectar_pintura(objeto, imagen, ancho, alto, ancla, origen=(0, 0, 0)):
    """UV de cámara ortográfica, independientes del encuadre usado al renderizar."""
    from isometria import AX, AY, ZH
    imagen = extender_pigmento(imagen)
    uv = objeto.data.uv_layers.get("Pintura") or objeto.data.uv_layers.new(name="Pintura")
    for bucle in objeto.data.loops:
        p = objeto.matrix_world @ objeto.data.vertices[bucle.vertex_index].co
        x, y, z = p.x - origen[0], -p.y - origen[1], p.z - origen[2]
        uv.data[bucle.index].uv = (((x-y)*AX + ancla[0])/ancho,
                                   1-((x+y)*AY-z*ZH+ancla[1])/alto)
    for i, original in enumerate(list(objeto.data.materials)):
        if original.name.startswith(("llama", "resplandor", "imagen:")):
            continue
        # Cada pieza conserva su propia proyección aunque comparta material de origen.
        mat = bpy.data.materials.new(f"Pintura_{objeto.name}_{i}")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = 1.0
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
        coordenadas = nt.nodes.new("ShaderNodeUVMap")
        coordenadas.uv_map = "Pintura"
        coordenadas.location = (-700, 0)
        textura = nt.nodes.new("ShaderNodeTexImage")
        textura.label = "Pigmento pintado sobre la geometría"
        textura.image = imagen
        textura.extension = "EXTEND"
        textura.location = (-500, 0)
        nt.links.new(coordenadas.outputs[0], textura.inputs["Vector"])
        tono = nt.nodes.new("ShaderNodeHueSaturation")
        tono.label = "Tierras y grises nocturnos"
        tono.inputs["Saturation"].default_value = 0.57
        tono.inputs["Value"].default_value = 0.68
        tono.location = (-200, 0)
        nt.links.new(textura.outputs["Color"], tono.inputs["Color"])
        fondo = nt.nodes.new("ShaderNodeMixRGB")
        fondo.label = "Continuidad de pintura en el borde de la proyección"
        fondo.inputs[1].default_value = (*srgb((0.31, 0.34, 0.34)), 1)
        nt.links.new(textura.outputs["Alpha"], fondo.inputs[0])
        nt.links.new(tono.outputs["Color"], fondo.inputs[2])
        nt.links.new(fondo.outputs[0], bsdf.inputs["Base Color"])
        nt.links.new(fondo.outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.025
        bsdf.location = (40, 0)
        objeto.data.materials[i] = mat


PALETA = {
    "cal_ocre": (0.57, 0.49, 0.34),
    "cal_blanco": (0.62, 0.65, 0.59),
    "cal_almagra": (0.48, 0.29, 0.25),
    "teja": (0.38, 0.31, 0.30),
    "canto": (0.38, 0.43, 0.44),
    "losa": (0.48, 0.49, 0.45),
    "tierra": (0.31, 0.34, 0.32),
    "barro": (0.28, 0.31, 0.30),
    "madera": (0.31, 0.27, 0.22),
    "piedra": (0.52, 0.53, 0.47),
    "postigo": (0.26, 0.35, 0.32),
    "mortero": (0.34, 0.36, 0.33),
    "tela": (0.38, 0.35, 0.28),
}


def pintar_material(mat):
    """Añade capas de pigmento a los materiales existentes, sin cambiar las UV."""
    if not mat.use_nodes or mat.name.startswith(("llama", "resplandor", "imagen:", "arcilla")):
        return
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return
    color = bsdf.inputs["Base Color"]
    original = color.links[0].from_socket if color.is_linked else None
    tono = next((v for k, v in PALETA.items() if mat.name.startswith(k)), None)

    def nodo(tipo, nombre, x, y):
        n = nt.nodes.new(tipo)
        n.label = n.name = nombre
        n.location = (x, y)
        return n

    coord = nodo("ShaderNodeTexCoord", "Coordenadas del pigmento", -1100, 900)
    mapping = nodo("ShaderNodeMapping", "Dirección de la pincelada", -900, 900)
    mapping.inputs["Scale"].default_value = (2.7, 2.7, 8.5) if "madera" not in mat.name else (8, 8, 0.8)
    mapping.inputs["Rotation"].default_value = (0.12, -0.22, 0.34)
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    manchas = nodo("ShaderNodeTexNoise", "Lavados superpuestos", -680, 900)
    manchas.inputs["Scale"].default_value = 1.8
    manchas.inputs["Detail"].default_value = 2.2
    manchas.inputs["Roughness"].default_value = 0.72
    manchas.inputs["Distortion"].default_value = 2.7
    nt.links.new(mapping.outputs["Vector"], manchas.inputs["Vector"])
    rampa = nodo("ShaderNodeValToRGB", "Pigmento acumulado / agua / papel", -440, 900)
    rampa.color_ramp.interpolation = "EASE"
    rampa.color_ramp.elements[0].position = 0.26
    rampa.color_ramp.elements[0].color = (0.19, 0.24, 0.30, 1)
    rampa.color_ramp.elements[1].position = 0.74
    rampa.color_ramp.elements[1].color = (0.95, 0.92, 0.81, 1)
    rampa.color_ramp.elements.new(0.47).color = (0.52, 0.58, 0.59, 1)
    rampa.color_ramp.elements.new(0.57).color = (0.75, 0.74, 0.66, 1)
    nt.links.new(manchas.outputs["Fac"], rampa.inputs["Fac"])

    base = nodo("ShaderNodeMixRGB", "Paleta desaturada", -420, 650)
    base.inputs[0].default_value = 0.48 if tono else 0
    if original:
        nt.links.new(original, base.inputs[1])
    else:
        base.inputs[1].default_value = color.default_value
    base.inputs[2].default_value = (*srgb(tono or (0.4, 0.4, 0.4)), 1)
    veladura = nodo("ShaderNodeMixRGB", "Veladura irregular", -150, 800)
    veladura.blend_type = "MULTIPLY"
    veladura.inputs[0].default_value = 0.66
    nt.links.new(base.outputs[0], veladura.inputs[1])
    nt.links.new(rampa.outputs["Color"], veladura.inputs[2])

    fino = nodo("ShaderNodeTexNoise", "Diente del papel", -650, 1150)
    fino.inputs["Scale"].default_value = 170
    fino.inputs["Detail"].default_value = 2
    nt.links.new(coord.outputs["Object"], fino.inputs["Vector"])
    grano = nodo("ShaderNodeMapRange", "Reservas de pincel seco", -420, 1150)
    grano.inputs["From Min"].default_value = 0.55
    grano.inputs["From Max"].default_value = 0.77
    grano.inputs["To Max"].default_value = 0.14
    nt.links.new(fino.outputs["Fac"], grano.inputs["Value"])
    papel = nodo("ShaderNodeMixRGB", "Fibra bajo el pigmento", 60, 850)
    nt.links.new(grano.outputs[0], papel.inputs[0])
    nt.links.new(veladura.outputs[0], papel.inputs[1])
    papel.inputs[2].default_value = (*srgb((0.69, 0.68, 0.59)), 1)
    nt.links.new(papel.outputs[0], color)
    # La luz se absorbe como pigmento mate, sin brillo de plástico.
    for entrada, valor in [("Roughness", 0.96), ("Specular IOR Level", 0.12), ("Metallic", 0.0)]:
        if mat.name == "agua" and entrada == "Roughness":
            valor = 0.38
        socket = bsdf.inputs[entrada]
        for link in list(socket.links):
            nt.links.remove(link)
        socket.default_value = valor
    for n in nt.nodes:
        if n.type == "BUMP":
            n.inputs["Strength"].default_value *= 0.32


def compositor(tamano=4.5):
    """Pincelada anisótropa, luz difundida y alfa exacto de la geometría."""
    scene = bpy.context.scene
    nt = bpy.data.node_groups.new("Acuarela nocturna · acabado", "CompositorNodeTree")
    scene.compositing_node_group = nt
    nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    entrada = nt.nodes.new("CompositorNodeRLayers")
    entrada.location = (-600, 0)
    pintura = nt.nodes.new("CompositorNodeKuwahara")
    pintura.label = "Pincelada siguiendo la forma"
    pintura.location = (-350, 0)
    pintura.inputs["Type"].default_value = "Anisotropic"
    pintura.inputs["Size"].default_value = tamano
    pintura.inputs["Uniformity"].default_value = 4
    pintura.inputs["Sharpness"].default_value = 0.7
    pintura.inputs["Eccentricity"].default_value = 1.3
    nt.links.new(entrada.outputs["Image"], pintura.inputs["Image"])
    luz = nt.nodes.new("CompositorNodeGlare")
    luz.label = "La vela se difunde en el agua"
    luz.location = (-100, 0)
    luz.inputs["Type"].default_value = "Fog Glow"
    luz.inputs["Threshold"].default_value = 1.4
    luz.inputs["Strength"].default_value = 0.18
    luz.inputs["Size"].default_value = 0.3
    nt.links.new(pintura.outputs["Image"], luz.inputs["Image"])
    alfa = nt.nodes.new("CompositorNodeSetAlpha")
    alfa.label = "Silueta exacta para oclusión en Godot"
    alfa.location = (150, 0)
    alfa.inputs["Type"].default_value = "Replace Alpha"
    nt.links.new(luz.outputs["Image"], alfa.inputs["Image"])
    nt.links.new(entrada.outputs["Alpha"], alfa.inputs["Alpha"])
    salida = nt.nodes.new("NodeGroupOutput")
    salida.location = (400, 0)
    nt.links.new(alfa.outputs["Image"], salida.inputs["Image"])
    return pintura
