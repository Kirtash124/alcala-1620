# Acuarela nocturna, diciembre de 2026

La referencia de dirección es la pintura áspera y atmosférica de Disco Elysium,
trasladada a la arquitectura de Alcalá en 1620: tierras desaturadas, sombras frías,
papel visible y luz de vela localizada. La escena se trabaja y se renderiza en
**Blender 5.2**, con las mallas reales del kit original. Godot sigue siendo el motor
del juego y consume los renders isométricos por piezas.

## Qué contiene

- Cuatro casas, carro, barriles y suelo con pintura proyectada sobre geometría 3D.
- Materiales mates, paleta nocturna, sombras de Cycles y acabado de pincelada en
  el compositor. Las texturas se fijan a las mallas, independientemente de la cámara.
- Alguacil y cadáver modelados en Blender para sustituir las figuras provisionales.
- Diálogo y diario sobre papel con tinta, y cartela de localización.
- El pesquisidor conserva sus dibujos y su movimiento actuales.

Los renders listos para jugar están en `arte/acuarela/`. El arte anterior sigue en
sus carpetas originales. Los contornos, anclas, zonas transitables, recortes de las
columnas y puntos de interés mantienen las coordenadas del juego.

## Abrir la escena editable

Los generadores guardan estos archivos locales, con las texturas empaquetadas:

- `arte/blender/calle_mayor_acuarela.blend`
- `arte/blender/figuras_acuarela.blend`

Los `.blend` son salidas regenerables y no se versionan por su tamaño. Se incluyen
en Git los scripts, las texturas de origen y los PNG de producción. Al abrir el
archivo del escenario en Blender se puede cambiar la iluminación, revisar las
mallas, editar materiales y recorrer la calle en 3D. La proyección de la pintura
está preparada para la cámara isométrica del juego, no para una cámara libre final.

## Regenerar

Blender 5.2 usa Python 3.13. El kit necesita Pillow, NumPy, SciPy y scikit-image.
Una instalación local de las dependencias, sin modificar Blender:

```powershell
python -m pip install --target .blender-deps pillow scipy scikit-image
```

Ejecutar desde la raíz del repositorio, con `blender` apuntando al ejecutable:

```powershell
blender --background --python herramientas/renderizar_acuarela.py -- --vista --piezas --muestras 32
blender --background --python herramientas/renderizar_figuras_acuarela.py
python herramientas/generar_calle_mayor.py
```

Para reutilizar la geometría ya guardada y actualizar la pintura o las luces:

```powershell
blender --background --python herramientas/renderizar_acuarela.py -- --abrir arte/blender/calle_mayor_acuarela.blend --repintar --vista --piezas
```

Se utiliza una GPU compatible con Cycles si está disponible; si no, CPU. El
compositor conserva el alfa de la geometría para no desplazar las oclusiones.
El color de las texturas se extiende bajo las zonas transparentes antes de la
proyección, para evitar franjas en los bordes. Los originales permanecen intactos.
El suelo nuevo ya recibe las sombras de las piezas en Blender: el generador de
Godot omite las sombras adicionales para no oscurecerlo dos veces.
La vista general de Blender se guarda en `pruebas/salida/acuarela_blender.png`.

`herramientas/datos/calle_mayor.json` selecciona el acabado mediante
`"acabado": "acuarela"`. Cambiarlo por `"original"` y volver a generar la escena
recupera las texturas y sombras anteriores del escenario.

## Procedencia de la pintura

Las siete texturas de `arte/acuarela/texturas/` se generaron con la herramienta
integrada **imagegen**, repintando los recursos originales. No se usó la API ni
una clave local. Los prompts y las referencias se conservan en
[`PROMPTS_ACUARELA.json`](PROMPTS_ACUARELA.json). Las primeras versiones eran más
claras; la desaturación, el valor, la iluminación nocturna y la integración final
se resuelven en Blender. Las figuras secundarias y sus materiales son procedurales.

El acabado utiliza el [nodo Kuwahara de Blender](https://docs.blender.org/manual/en/latest/compositing/types/creative/kuwahara.html)
para orientar el suavizado según la forma, y una difusión discreta de las luces.

## Capturas del juego

![Calle Mayor con el acabado integrado](arte/acuarela/juego.png)

![Diálogo sobre papel](arte/acuarela/dialogo.png)

![Diario de la pesquisa](arte/acuarela/diario.png)

## Validación

Compilar el proyecto .NET, ejecutar las pruebas de reglas y la prueba de humo
de Godot. Esta última recorre las conversaciones, comprueba los destinos,
registra pistas y verifica guardar/cargar. Revisar también sus capturas de la
calle, paso detrás de columnas y carro, diálogo, salida y diario.

Verificado el 12 de diciembre de 2026: compilación correcta (solo el aviso CS0108
ya existente en GodotInk), 23 pruebas de reglas, humo sin pantalla con ocho
semillas y recorrido visual a 1920 × 1080 con semilla 7. Las capturas anteriores
son de la exportación definitiva. Una pasada visual anterior agotó el tiempo de
espera al ir a la salida; el recorrido final, ejecutado con `--disable-vsync`,
terminó correctamente sin cambiar la navegación ni los límites de espera del recorrido.
La captura espera a que termine el fundido del texto mediante tiempo de juego,
para que la imagen no dependa de la frecuencia de fotogramas.
