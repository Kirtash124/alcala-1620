"""Figuras secundarias modeladas en Blender para sustituir los muñecos provisionales."""
import math
import bpy
from mathutils import Matrix
import base as BL
import materiales as MAT


def material(nombre, color):
    a = MAT.Arbol(nombre)
    return a.superficie(BL.srgb(color), rugosidad=0.98, especular=0.08)


def preparar_materiales():
    colores = {
        "fig_piel": (0.53, 0.40, 0.31), "fig_sombra": (0.16, 0.17, 0.17),
        "fig_pelo": (0.23, 0.23, 0.21), "fig_cuello": (0.68, 0.67, 0.58),
        "fig_pano": (0.27, 0.23, 0.20), "fig_capa": (0.21, 0.23, 0.22),
        "fig_cuero": (0.14, 0.14, 0.13), "fig_metal": (0.35, 0.30, 0.20),
    }
    for nombre, color in colores.items():
        MAT._CACHE[nombre] = material(nombre, color)


def elipse(m, centro, radios, mat, segmentos=16, anillos=10):
    m.esfera(centro, radios, mat, segmentos, anillos)


def prenda(m, nombre, niveles, lados=24):
    """Volumen de paño con pliegues desiguales y dobladillo quebrado."""
    puntos = []
    for k, (z, rx, ry) in enumerate(niveles):
        for i in range(lados):
            a = math.tau * i / lados
            pliegue = 1 + 0.055 * math.sin(a * 9 + k * 0.4)
            puntos.append((rx * math.cos(a) * pliegue, ry * math.sin(a) * pliegue,
                           z + (0.018 * math.sin(a * 7) if k == 0 else 0)))
    caras = [list(range(lados - 1, -1, -1))]
    for k in range(len(niveles) - 1):
        for i in range(lados):
            j = (i + 1) % lados
            caras.append([k*lados+i, k*lados+j, (k+1)*lados+j, (k+1)*lados+i])
    caras.append(list(range((len(niveles)-1)*lados, len(niveles)*lados)))
    m.solido(puntos, caras, nombre, liso=True)


def figura(nombre="alguacil", muerto=False):
    m = BL.Malla(nombre, 41)
    # Zapatos, medias y gregüescos. Postura neutra, peso sobre la pierna izquierda.
    for x, y in [(-0.115, 0.02), (0.115, -0.035)]:
        elipse(m, (x, y + 0.06, 0.055), (0.077, 0.15, 0.055), "fig_cuero")
        m.torno([(0.048, 0.07), (0.054, 0.22), (0.067, 0.45), (0.058, 0.64)], (x, y, 0), "fig_cuero", lados=14)
        elipse(m, (x, y, 0.76), (0.115, 0.12, 0.22), "fig_pano")
    prenda(m, "fig_pano", [(0.80, 0.23, 0.14), (0.94, 0.17, 0.12), (1.14, 0.20, 0.15), (1.35, 0.22, 0.14), (1.42, 0.11, 0.09)])
    # Faldones y manga larga con puños claros.
    for lado in (-1, 1):
        elipse(m, (lado * 0.245, 0, 1.22), (0.09, 0.11, 0.21), "fig_pano")
        elipse(m, (lado * 0.285, 0.035, 1.00), (0.065, 0.08, 0.16), "fig_pano")
        elipse(m, (lado * 0.29, 0.055, 0.86), (0.062, 0.065, 0.032), "fig_cuello")
        elipse(m, (lado * 0.29, 0.07, 0.81), (0.047, 0.055, 0.07), "fig_piel")
    # Capotillo de lana; el pecho conserva la línea de botones.
    lados = 28
    pts = []
    for z, rx, ry in [(1.02, 0.34, 0.24), (1.30, 0.30, 0.20), (1.43, 0.115, 0.11)]:
        for i in range(lados):
            a = 0.28 + (math.tau - 0.56) * i / (lados - 1)
            r = 1 + 0.06 * math.sin(a * 11)
            pts.append((rx * math.sin(a) * r, ry * math.cos(a) * r, z + 0.022*math.cos(a*8)))
    caras = []
    for k in range(2):
        for i in range(lados - 1):
            caras.append([k*lados+i, k*lados+i+1, (k+1)*lados+i+1, (k+1)*lados+i])
    m.solido(pts, caras, "fig_capa", liso=False)
    for z in [0.98, 1.07, 1.16, 1.25, 1.34]:
        elipse(m, (0, 0.154, z), (0.014, 0.012, 0.014), "fig_metal", 8, 6)
    # Cuello y lechuguilla, sin golilla.
    m.torno([(0.063, 1.39), (0.068, 1.50)], (0, 0, 0), "fig_piel", lados=16)
    for i in range(28):
        a = i * math.tau / 28
        elipse(m, (0.105*math.cos(a), 0.095*math.sin(a), 1.435), (0.031, 0.032, 0.032), "fig_cuello", 8, 5)
    elipse(m, (0, 0, 1.59), (0.086, 0.089, 0.119), "fig_piel")
    elipse(m, (0, -0.025, 1.63), (0.091, 0.08, 0.095), "fig_pelo")
    for x in (-0.085, 0.085):
        elipse(m, (x, 0.005, 1.58), (0.017, 0.022, 0.034), "fig_piel")
    # Frente, nariz, cuencas y bigote se leen como pocos toques de pincel.
    elipse(m, (0, 0.077, 1.62), (0.068, 0.028, 0.063), "fig_piel")
    elipse(m, (0, 0.098, 1.59), (0.018, 0.031, 0.035), "fig_piel")
    for x in (-0.034, 0.034):
        elipse(m, (x, 0.099, 1.623), (0.019, 0.009, 0.008), "fig_sombra", 8, 5)
    elipse(m, (0, 0.087, 1.546), (0.051, 0.029, 0.041), "fig_pelo")
    elipse(m, (0, 0.105, 1.565), (0.043, 0.012, 0.011), "fig_pelo", 12, 6)
    if not muerto:
        m.torno([(0.21, 1.704), (0.22, 1.72), (0.11, 1.73), (0.101, 1.91), (0.09, 1.93)], (0, -0.01, 0), "fig_cuero", lados=32)
        m.torno([(0.112, 1.74), (0.11, 1.77)], (0, -0.01, 0), "fig_pano", lados=32)
        # Vara a la izquierda y farol a la derecha (coincide con la luz de Godot).
        m.tubo([(-0.31, 0.10, 0.03), (-0.29, 0.10, 1.44)], 0.012, "madera_media_z", lados=8)
        m.caja(0.23, 0.03, 0.51, 0.39, 0.17, 0.71, "resplandor_tenue")
        for x in (0.225, 0.395):
            for y in (0.025, 0.175):
                m.barra((x, y, 0.50), (x, y, 0.72), 0.014, mat="hierro")
        m.caja(0.21, 0.01, 0.48, 0.41, 0.19, 0.51, "hierro")
        m.caja(0.21, 0.01, 0.71, 0.41, 0.19, 0.74, "hierro")
        m.tubo([(0.25, 0.10, 0.74), (0.25, 0.10, 0.81), (0.37, 0.10, 0.81), (0.37, 0.10, 0.74)], 0.009, "hierro")
    ob = m.objeto(MAT.obtener, nombre)
    if muerto:
        # Tendido boca arriba, diagonal isométrica, conservando el centro de interacción.
        ob.matrix_world = (Matrix.Translation((-0.78, -0.36, 0.255)) @
                           Matrix.Rotation(math.radians(-65), 4, "Z") @
                           Matrix.Rotation(-math.pi/2, 4, "X"))
    return ob
