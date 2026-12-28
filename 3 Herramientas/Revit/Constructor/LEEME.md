# Constructor de Revit desde tablas

Construye un modelo de Revit sin clics, a partir de tablas, y calcula las cantidades.

**El edificio incluido es inventado:** un rectángulo de 10 x 6 m. No corresponde a ninguna obra ni es un cálculo estructural.

> **Estado:** nació de un constructor que sí funcionó en Revit 2027. Esta versión se reescribió para no llevar datos de obras. El edificio de ejemplo se construyó bien en Revit, en una prueba y en un solo equipo. Con otros edificios, revisar siempre el resultado.

## Qué necesita
- Windows con PowerShell 5.1, Revit 2027 y pyRevit en `%APPDATA%\pyRevit-Master`.
- La plantilla `C:\ProgramData\Autodesk\RVT 2027\Templates\Default_M_ENU.rte`. Si está en otra ruta, cambiar `PLANTILLA` en `construir_modelo.py`.
- 4 GB de memoria libre.
- Python 3, solo para el ensayo previo.

## Cómo se usa
1. **Editar** las tablas de `datos`: metros, columnas separadas por punto y coma.
2. **Ensayar** sin Revit. Avisa los errores de las tablas y calcula el cuadro:

```powershell
python cuadro.py
```

3. **Construir.** No hacer clics mientras trabaja:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\construir.ps1 -Nombre "Obra_v01"
```

Queda en `versiones\Obra_v01`: modelo, fotos, cantidades, cuadro, trabajos sin partida, registro y los datos usados. Si termina bien, el registro dice `FIN CORRECTO`. Las líneas `REVISAR` muestran dónde Revit y el ensayo no coinciden.

## Las tablas
| Tabla | Qué tiene |
|---|---|
| `parametros` | Alturas con nombre y la tolerancia entre ensayo y Revit |
| `niveles`, `ejes` | Niveles (el primero en 0) y ejes |
| `decisiones` | Código, motivo, respaldo, estado y `activa`: 1 pone sus piezas, 0 las quita |
| `tipos` | Capas `material:mm:función`. `E` estructura (una sola), `S2` base, `T` y `T2` terminación |
| `losas` | Fundaciones, emplantillados y radieres, como rectángulos |
| `muros` | Van por el eje. El exterior queda a la izquierda al ir del punto 1 al 2 |
| `vanos` | Puertas (`P`) y ventanas (`V`) |
| `cubiertas` | Un agua. Sube desde `y1`; `z_bajo` es la cara inferior en ese borde |
| `itemizado` | Partidas. En `cantidad`: un número, `GL` (global) o `VACIO` |
| `perdidas` | Porcentaje por material |

`TECHO:CU-1` en el tope de un muro lo lleva hasta esa cubierta. `SIN PARTIDA` manda la pieza a su propia lista.

## Controles que hace solo
- No construye si las tablas tienen errores o si dos losas se cruzan.
- No sobrescribe versiones, y avisa si una anterior cambió.
- Compara lo medido en Revit con el ensayo.
- Marca cada partida como Lista, Confirmar, Falta o Global, y avisa si dos tienen la misma cantidad.
- Muestra en 3D los supuestos en amarillo y lo que falta confirmar en naranjo.

## Límites
- Solo rectángulos, muros rectos y cubiertas de un agua. No incluye estructura de techo, instalaciones ni terminaciones.
- No reemplaza un cálculo de ingeniería.
