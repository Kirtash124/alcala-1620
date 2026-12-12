"""Renderiza las figuras secundarias con la cámara y el acabado del escenario.

blender --background --python herramientas/renderizar_figuras_acuarela.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas/blender"))
sys.path.append(str(RAIZ / ".blender-deps"))

import bpy
import base as BL
import materiales as MAT
import acuarela
import figuras_acuarela as FIG


BL.reiniciar(hilos=8)
MAT.vaciar()
FIG.preparar_materiales()
alguacil = FIG.figura()
cadaver = FIG.figura("cadaver", muerto=True)
for mat in bpy.data.materials:
    acuarela.pintar_material(mat)
BL.luna((-0.5, 0.33, 0.8), 2.0, (0.74, 0.82, 0.91), angulo=9)
BL.cielo((0.2, 0.23, 0.25), 0.8)
BL.area_luz("Luz rebotada del farol", (0.4, 0.3, 0.7), 5, (1, 0.6, 0.26), (0.3, 0.3), mirando=(-1, 0, 1))
bpy.context.scene.view_settings.exposure = 1.8
acuarela.compositor(tamano=1.1)
acuarela.configurar_dispositivo()
bpy.context.scene.render.threads_mode = "AUTO"
destino = RAIZ / "arte/acuarela"
destino.mkdir(parents=True, exist_ok=True)
(RAIZ / "arte/blender").mkdir(parents=True, exist_ok=True)
cadaver.hide_render = True
BL.encuadrar(128, 206, (64, 201))
BL.renderizar(destino / "alguacil_se.png", 48)
alguacil.hide_render = True
cadaver.hide_render = False
# Sombra de contacto: el cuerpo pertenece al suelo y no parece suspendido.
bpy.ops.mesh.primitive_plane_add(size=10)
sombra = bpy.context.object
sombra.name = "Sombra de contacto"
sombra.is_shadow_catcher = True
BL.encuadrar(220, 130, (110, 73))
BL.renderizar(destino / "cadaver.png", 48)
# Los dos modelos quedan visibles y separados en el archivo de trabajo.
alguacil.hide_render = False
cadaver.location.x += 2.5
BL.encuadrar(1200, 750, (350, 600), 2.8)
acuarela.preparar_vista()
bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "arte/blender/figuras_acuarela.blend"), compress=True)
print("FIGURAS ACUARELA: terminadas", flush=True)
