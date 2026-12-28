# Metodología Revit: modelar, cubicar y preparar el itemizado de una obra

Un procedimiento paso a paso para estudiar una obra con Revit y un asistente de IA (Claude Code): desde la lectura de planos y especificaciones hasta las cantidades de la oferta y el seguimiento.

Pensado para obras en Chile: usa términos como EETT, itemizado, partida y mandante. No contiene datos de ninguna obra.

## Por dónde empezar

1. Lee el [método](<1 Metodo/METODO.md>). Las secciones 1 a 6 y la 9 sirven aunque no uses IA.
2. Copia la [ficha en blanco](<2 Fichas/FICHA EN BLANCO.md>) a la carpeta de tu obra y llénala.
3. Revisa la [tabla de pérdidas](<1 Metodo/PERDIDAS.csv>) y ajústala a tu obra.
4. Para modelar sin clics, prueba el [constructor de ejemplo](<3 Herramientas/Revit/Constructor/LEEME.md>). Arma en Revit un edificio pequeño e inventado.
5. Usa las [herramientas](<3 Herramientas/LEEME.md>) que necesites.

## Las etapas

| Etapa | Qué se hace |
|---|---|
| 0. Partida | Reunir los archivos y copiar la ficha |
| 1. Lectura cruzada | Comparar itemizado, EETT y planos; definir capas antes de modelar |
| 2. Decisiones y consultas | Numerar las decisiones, resolverlas juntas y consultar al mandante |
| 3. Modelo | Construir desde tablas y sin clics, siempre en una versión nueva |
| 4. Itemizado | Llenar una copia con cantidad neta, pérdida y final |
| 5. Entrega | Copia limpia, precios y revisión de bases |
| 6. Seguimiento | Medir el avance por partida |
| 7. Cierre | Pasar lo aprendido al método |

## Usarlo con Claude Code

Descarga este repositorio (**Code > Download ZIP**), abre Claude Code en la carpeta de tu obra y pega, cambiando lo que va entre corchetes:

```
Partimos una obra nueva: [NOMBRE DE LA OBRA]. Los archivos están en esta carpeta.
El método está en [RUTA DE ESTE KIT]. Lee "1 Metodo/METODO.md", copia aquí "2 Fichas/FICHA EN BLANCO.md" y llénala con lo que encuentres.
No modeles todavía. Lo que no sepas, déjalo como POR DEFINIR.
Al final muéstrame, en una sola lista, las contradicciones y las decisiones que debo tomar.
```

Para retomar:

```
Seguimos con [NOMBRE DE LA OBRA]. El método está en [RUTA DE ESTE KIT].
Lee la ficha y dime en 3 líneas en qué quedamos y qué sigue.
```

## Limitaciones

- El método se ha usado en dos proyectos. Construir en Revit sin clics funcionó en el segundo, en un solo equipo y con Revit 2027.
- Faltan por probar la entrega de la oferta y el seguimiento de obra. La lista completa está en la sección 10 del método.
- El constructor incluido es básico: fundaciones, radieres, muros, puertas, ventanas y cubiertas de un agua. No hace instalaciones ni estructura de techo. Su ejemplo se construyó bien en una prueba, en un solo equipo.
- Los porcentajes de pérdida y los pesos de perfiles son referencias. Confírmalos con las EETT, el proveedor y tu experiencia.
- En este método la pérdida va en la cantidad. Muchas bases piden cantidades netas: lee la sección 9 antes de presentar una oferta.
- Revisa siempre los resultados. La responsabilidad técnica es de quien firma.
