# Herramientas

Copia a la carpeta de tu obra lo que vayas a usar y adáptalo ahí. Son para Windows.

| Herramienta | Qué hace | Necesita |
|---|---|---|
| `Planos DWG\leer_dwg.ps1` | Extrae líneas, textos y cotas de un DWG sin tocar el original | AutoCAD |
| `Planos DWG\Dib.cs` | Dibuja en imagen una zona de lo extraído, para revisarla | .NET Framework |
| `Itemizado\llenar_itemizado.ps1` | Llena una copia del itemizado, aplica la pérdida, respalda y muestra qué celdas cambiaron | Excel |
| `Revit\Constructor` | Construye un modelo completo desde tablas y calcula las cantidades. Trae un edificio inventado. Su ejemplo funcionó en una prueba | Revit 2027 y pyRevit |
| `Revit\ejecutar_revit.ps1` | Ejecuta un script en una copia del modelo, sin clics. La orden que usa, `pyrevit run`, ya funcionó; **este archivo, tal cual, falta probarlo** | Revit y pyRevit |
| `Revit\prueba_auto.py` | Script mínimo de ejemplo para la herramienta anterior | Revit y pyRevit |
| `Revit\comun.py` | Funciones para crear piezas y leer recintos y vanos. Definir antes el origen y el prefijo. **Adaptado para publicar; no se ha vuelto a probar en Revit** | Revit y pyRevit |
| `Copia para revision\copiar_revision.ps1` | Copia archivos elegidos a otra carpeta, solo cuando cambian | Nada más |

## Consejos para scripts de Revit
- El motor de pyRevit usado es IronPython 2.7: sin f-strings.
- `comun.py` usa el modelo abierto en pantalla y muestra ventanas. Para ejecutarlo sin clics hay que adaptarlo.
- Los datos de la obra van en tablas, no dentro del script. Ver la sección 8 del método.
- El constructor incluido es básico: sus límites están en su propio LEEME.

## Uso

Leer un plano:
```powershell
powershell -ExecutionPolicy Bypass -File "leer_dwg.ps1" -Dwg "plano.dwg" -Salida "plano.txt"
```

Llenar el itemizado (siempre una copia):
```powershell
powershell -ExecutionPolicy Bypass -File "llenar_itemizado.ps1" -Archivo "copia.xlsx" -Datos "datos.txt"
```
Cada línea de `datos.txt`: `fila|codigo|unidad|neta|clave|estado|origen|nota`. La clave es el material en `1 Metodo\PERDIDAS.csv`, o `ninguna`. Si una sola línea no calza, no se escribe nada.
Por defecto usa la hoja `Ppto`, código en la columna 3, cantidad en la 5, unidad en la 6 y estado, origen, nota, neta y pérdida en las columnas 12 a 16.
**Revisar que las columnas 12 a 16 estén libres** en el itemizado nuevo; si no, indicar otras con `-ColEstado`, `-ColOrigen`, `-ColNota`, `-ColNeta` y `-ColPerdida`.
Si la herramienta se copia a otra carpeta, indicar la tabla con `-Perdidas`.

Ejecutar un script en Revit sin clics (abre otro Revit y trabaja en una copia):
```powershell
powershell -ExecutionPolicy Bypass -File "ejecutar_revit.ps1" -Modelo "Obra_v03.rvt" -Script "etapa.py" -Carpeta "ejecucion"
```
El script usa `@@CARPETA@@` como ruta, abre `copia.rvt`, guarda `resultado.rvt` y termina `resultado.txt` con `FIN CORRECTO`. `Revit\prueba_auto.py` sirve de ejemplo.

## Copia para revisión
```powershell
powershell -ExecutionPolicy Bypass -File "copiar_revision.ps1" -Config "ejemplo.txt"
```
- Crear un `.txt` por obra a partir de `ejemplo.txt`. Se puede programar con el Programador de tareas de Windows.
- Va en un solo sentido: no cambia el proyecto. Si alguien edita la copia, guarda su versión aparte.
- Lo copiado y los errores quedan en la carpeta `registro`.
- Evitar rutas de más de 260 caracteres.

## Pesos de perfiles de referencia (kg/m)
Son teóricos. Confirmar con el proveedor o el catálogo vigente antes de usarlos.

| Perfil | kg/m | Fuente |
|---|---|---|
| Montante C 90x38x12x0,85 | 1,230 | Catálogo Cintac |
| Montante C 60x38x8x0,85 | 0,960 | Catálogo Cintac |
| Solera U 92x30x0,85 | 1,000 | Manual Metalcon |
| Solera U 62x25x0,85 | 0,720 | Manual Metalcon |
| Omega 35x38x15x8x0,85 | 0,980 | Manual Metalcon |
| Portante 40x18x10x0,5 | 0,380 | Tienda |
| Perimetral 20x25x0,5 (tira de 3 m) | 0,250 | Tienda |
| Canal 100x50x3 | 4,480 | Catálogo Cintac |
| Costanera 125x50x15x3 | 5,540 | Catálogo Cintac |
| Ángulo 30x30x3 | 1,300 | Tienda |
| Tubular 150x150x4 | 18,720 | Catálogo Cintac |
| Tubular 50x50x4 | 5,450 | Calculado, no encontrado en catálogo |
| Fierro 8 / 10 / 12 mm | 0,395 / 0,617 / 0,888 | Tabla de barras |
