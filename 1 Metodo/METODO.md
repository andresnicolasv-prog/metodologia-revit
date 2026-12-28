# Método: modelar, cubicar y preparar el itemizado de una obra

Versión 2 pública. Nace de la experiencia en dos proyectos reales; se publica sin datos de ellos.

Aquí va solo lo que sirve para cualquier obra. Las cantidades, medidas y supuestos de una obra van en su ficha y **no se copian a otra**.

## 1. Reglas de trabajo

Pedidas por el usuario. Valen siempre, salvo que diga otra cosa.

1. Responder en español, corto y con palabras simples. **La construcción en Revit la hace Claude, no el usuario** (ver sección 8).
2. No modificar planos, bases ni archivos originales o del equipo. Trabajar sobre copias.
3. Cada obra parte de cero: no reutilizar medidas, materiales ni supuestos de otra.
4. Modelar el proyecto tal como está. Los errores de los planos van en un documento aparte.
5. **No decidir solo cómo se mide un material.** Si el itemizado no lo define, proponer y consultar.
6. Las partidas y unidades del itemizado que se presenta mandan sobre cualquier otra.
7. Menos preguntas y más avance: aplicar lo que tenga respaldo, marcar los supuestos y agrupar las consultas importantes en una sola lista.
8. No volver a preguntar lo ya decidido.
9. El usuario aprueba el plan de cada etapa una sola vez. Con eso, Claude ejecuta la etapa completa en una versión nueva del modelo y muestra el resultado. Nunca sobrescribe la última versión aprobada.
10. Pedir permiso antes de instalar o descargar algo, o de cambiar la configuración de Revit o pyRevit.
11. **Las cantidades no van netas:** llevan la pérdida o el esponjamiento de su material (ver sección 9).

## 2. Orden de trabajo

Si el itemizado o las EETT aparecen con el modelo ya avanzado, hay que corregir y volver a medir. Este orden busca evitarlo. Lo que falta por probar está en la sección 10.

### Etapa 0. Partida
- Chat y carpeta nuevos. Copiar la ficha en blanco a la carpeta de la obra.
- Reunir: itemizado, EETT generales y de especialidades, planos, bases, contrato, formato de preguntas y fecha límite de consultas.
- Revisar si el equipo ya tiene cantidades, para comparar.
- **Listo cuando:** la ficha tiene la lista de archivos y el alcance.

### Etapa 1. Lectura cruzada
- **Comparar primero la fecha y el número de pisos** de arquitectura, estructura, EETT e itemizado. Pueden ser de épocas distintas.
- Extraer del itemizado todas las partidas con código, nombre y unidad.
- Buscar señales de error en el itemizado: un volumen igual a una superficie (puede ser un área con la unidad equivocada) o cantidades idénticas en dos partidas (puede ser un cobro repetido).
- Comparar el nivel del terreno con el del piso, antes de medir excavación y relleno.
- Leer las EETT y los planos partida por partida. Anotar lo que falta o se contradice.
- Buscar en las EETT y bases qué dicen de pérdidas, traslapos y esponjamiento, y si exigen cantidades netas.
- Definir las capas de cada tipo de muro, piso, cielo y cubierta **antes de modelar**.
- Confirmar el perfil de cada tabique en el plano de estructura, no solo en arquitectura.
- **Listo cuando:** hay una lista de contradicciones y una tabla de tipos.

### Etapa 2. Decisiones y consultas
- Presentar al usuario las decisiones juntas: opciones, cantidad de cada una, recomendación y efecto en el precio.
- Numerar cada decisión y anotar motivo, respaldo, estado y qué cambiar si llega otra respuesta.
- Dar a cada decisión un valor 1 o 0 que pone o quita sus trabajos del modelo, sin borrar piezas a mano.
- Incluir ahí la tabla de pérdidas de la obra, para aprobarla una sola vez.
- Enviar al mandante las consultas dentro del plazo, en su formato oficial. Revisar primero si el equipo ya preguntó lo mismo.
- **Listo cuando:** cada duda tiene una decisión, un supuesto marcado o una consulta.

### Etapa 3. Modelo
Orden usado: muros · puertas y ventanas · recintos y pisos · cielos · cubierta · estructura de techo · aguas lluvias · fundaciones · exteriores · terminaciones · instalaciones · tablas.
- Los datos van en tablas y el modelo se construye desde ellas, sin clics, como indica la sección 8.
- Claude mide, compara con el plano y muestra fotos y diferencias.
- El modelo mide cantidades netas. Las pérdidas se agregan en la etapa 4, nunca agrandando elementos.
- **Listo cuando:** superficies, alturas y conteos calzan con el plano.

### Etapa 4. Itemizado
- Llenar una copia con: cantidad neta, % de pérdida, cantidad con pérdida, estado, origen y nota. Nunca el original.
- Revisar todas las líneas del itemizado, no solo las modeladas, y marcar cada una con su estado (sección 6).
- Revisar la suma del itemizado contra lo dibujado, no solo contra la descripción de la partida.
- Comparar con la del equipo **neta con neta**. Preguntar si la suya ya trae pérdidas. Ante una diferencia, volver al plano: a veces el error es propio.
- **Listo cuando:** toda partida tiene cantidad o una razón escrita de por qué falta.

### Etapa 5. Entrega
- Copia limpia en el formato original, sin notas internas, estados ni colores.
- La cantidad que se presenta es la que incluye la pérdida. Revisar que el precio unitario **no la sume otra vez**.
- Precios: los pone el usuario. Revisar que gastos generales, carta Gantt y plazo usen los mismos meses.
- Revisar en las bases multas, plazo y causales de término.

### Etapa 6. Seguimiento de obra
- Etapas: 0 Previos, 1 Fundaciones, 2 Redes bajo piso, 3 Estructura, 4 Cubierta y fachada, 5 Obra gruesa interior, 6 Terminaciones, 7 Equipamiento, 8 Exteriores, 9 Entrega.
- Estados: No iniciado, En ejecución (con %), Terminado, Observado, Recibido.
- El avance se mide sobre la cantidad **neta**: es lo que queda construido. La pérdida real se controla aparte, comparando lo comprado con lo instalado.
- El avance se mide por partida, en su unidad. Los muros, por capa. El total se pondera por costo cuando haya precios.
- **Todavía no se ha probado en obra.**

### Etapa 7. Cierre
- Pasar a este método lo aprendido, con aprobación del usuario (ver sección 7).

## 3. Cómo medir

**Origen:** U = decidido por el usuario · C = propuesto por Claude y aplicado, se puede discutir.

| Tema | Criterio | Origen |
|---|---|---|
| Cantidades | Con pérdida o esponjamiento según el material. La neta se guarda al lado (sección 9) | U |
| Metalcon y perfiles | En tiras **y** en kg. Contar piezas, acomodarlas en tiras comerciales y usar pesos de catálogo con su fuente | U |
| Lana y aislación | En m² | U |
| Partida pedida en m² | La cantidad va en m². Los kg y tiras sirven para el precio y la compra | U |
| Conductores eléctricos | Contar cada conductor por separado, no solo el recorrido | U |
| Partida en "un" que cubre un tramo | Cantidad 1, con los metros reales en la nota | U |
| Partida en "gl" | Poner 1 y marcarla como global: no es una medición | C |
| Terminaciones de muro | Por el interior de cada recinto, hasta el cielo, descontando vanos | C |
| Tabla de materiales del modelo | Mide muros completos y da algo más que el interior. Sirve de control | C |
| Barras de cercha | Largo completo, montado sobre las cuerdas, no solo el tramo visible | C |
| Largos escritos en el plano | Prefieren sobre lo medido en el dibujo. Si no calzan, consultar | U |
| Elemento sin partida propia | Incluirlo en una existente o anotarlo en una lista aparte, "Sin partida", que no se suma al itemizado. Nunca en ambas | U |
| Partida que piden las EETT y no está en planos | Poner 0 y consultar | C |

## 4. Preguntas que hay que resolver en cada obra

La respuesta cambia de una obra a otra. Lo que se repite es la pregunta.

**Tierras y fundaciones**
- ¿El escarpe va en todo el terreno o solo bajo el edificio? ¿De qué profundidad?
- ¿La excavación se cuenta desde el terreno actual o después del escarpe? Riesgo de contar dos veces.
- ¿Se hormigona contra terreno? Define sobreancho y moldaje.
- ¿Cuántos estribos lleva cada dado y a qué separación?
- ¿El radier incluye patios, accesos y bases de equipos, o tienen otra partida?
- ¿La aislación bajo radier va también en zonas abiertas? ¿Qué espesor manda?

**Muros, techo y terminaciones**
- ¿Los tabiques llegan al cielo o a la cubierta?
- ¿Los antetechos van en tabiques o aparte? Suelen quedar sin cobrar.
- ¿La estructura de techumbre se mide por la cubierta o por todo lo que cubre?
- ¿Qué perfil llevan las barras interiores de las cerchas?
- Si un cielo lleva varias planchas, ¿en qué partida va cada una?
- ¿La pasta y la pintura van también en la cara interior de los muros exteriores?
- ¿Qué puertas entran en cada partida?

**Instalaciones**
- ¿Cuántos conductores lleva cada recorrido? ¿Se cuentan subidas y bajadas?
- ¿Qué tramos exteriores van enterrados? Afecta la zanja.
- ¿Qué ancho y profundidad de zanja usa la empresa?
- ¿Capacidad y cantidad de equipos calzan entre plano, EETT e itemizado?

**Pérdidas**
- ¿Las EETT fijan algún porcentaje? Manda sobre la tabla.
- ¿Las bases exigen cantidades netas o citan la NCh 353?
- ¿Se paga a suma alzada o por cantidad ejecutada?
- ¿Qué tipo de suelo hay? Define el esponjamiento.

**Oferta**
- ¿Plazo ofrecido y plazo real estimado? ¿Cuántas personas en obra?
- ¿Qué instalaciones provisorias se exigen?

## 5. Errores que ya cometimos

| Qué pasó | Cómo evitarlo |
|---|---|
| Se decidió medir el Metalcon en m² sin preguntar | Consultar la forma de medir |
| Un enchufe estaba contado en dos partidas | Sumar el total de símbolos y compararlo con la suma de partidas |
| Se midió solo el tramo visible de las barras de cercha | Comparar cada pieza con el detalle y con el equipo |
| Faltó el montante de un extremo y el del otro se contó dos veces | Listar las piezas de extremo a extremo |
| Las terminaciones subían hasta la corona del muro cortafuego | Separar la parte sobre el cielo |
| Tabiques modelados con perfil de 90 cuando eran de 60 | Cruzar arquitectura con estructura antes de modelar |
| El tipo de enchufe se tomó de una nota cercana | Leer la simbología y verificar cada símbolo. Volver a la leyenda de cada lámina antes de decir que algo no está explicado |
| El nivel del terreno se comparó tarde con el del piso | Hacerlo en la etapa 1, antes de medir excavación y relleno |
| Excel leía "4.1" como fecha | Exportar con coma decimal |
| Un mismo código aparecía dos veces en el itemizado | Ubicar la fila por código **y** nombre |
| Un llenado de Excel falló a medias | Respaldar, comparar antes y después, y repetir completo |

## 6. Controles obligatorios

1. Respaldar antes de cambiar un archivo.
2. Después de cada cambio, comparar celda por celda: solo debe cambiar lo previsto.
3. En cada versión del modelo:
   - Calcular el cuadro en un ensayo antes de construir.
   - Construir en una versión nueva. Si algo no calza, se descarta esa versión.
   - Comparar su cuadro con el de la versión anterior.
   - Comprobar que los archivos de las versiones anteriores siguen idénticos.
   - Repetir algunas medidas con un cálculo aparte.
4. Marcar cada línea del itemizado: **Lista**, **Confirmar** (depende de un supuesto), **Incompleta**, **Global**, **Falta** (por definir) o **Repetida** (posible cobro doble, por revisar).
5. Buscar lo que quedó sin cobrar y lo que se cobra dos veces, incluida la pérdida.
6. Decir siempre qué no se pudo verificar.
7. No declarar al mandante algo que se sabe falso. Si el plazo real es mayor, ofrecer el real o armar un programa que cumpla.

## 7. Cómo mejorar este método

1. Al cerrar una etapa o una obra, Claude propone los cambios en una lista corta.
2. El usuario aprueba cuáles entran.
3. Se guarda una copia de la versión anterior en `1 Metodo\Versiones` (crearla la primera vez).
4. Se cambia el texto y se agrega una fila aquí.

Entra solo lo que sirva para otra obra. Una cantidad de una obra nunca entra.

| Versión | Qué cambió |
|---|---|
| 1 | Primera versión pública |
| 2 | Construcción sin clics probada, modelo desde tablas, decisiones numeradas, controles de versión, revisión de todo el itemizado y límites (sección 10) |

## 8. Construcción en Revit sin clics

El usuario decide y revisa. Claude prepara, ejecuta, controla y corrige. Nadie presiona botones en Revit.

**Cómo funciona**
1. Los datos de la obra (coordenadas, niveles, tipos, capas, partidas y decisiones) están en tablas, fuera de los scripts.
2. Una orden abre Revit con pyRevit y ejecuta el constructor: `pyrevit run "etapa.py" --revit=2027`.
3. El constructor crea las piezas, guarda el modelo, saca fotos y exporta las cantidades.
4. Revit se cierra y queda una versión nueva. Para corregir, se cambia el dato en la tabla y se construye otra vez.

**Ciclo de cada etapa**
1. Claude presenta el plan: qué se crea, con qué medidas y qué supuestos. El usuario lo aprueba una vez.
2. Claude calcula el cuadro de cantidades en un ensayo, antes de construir.
3. Construye una versión nueva, por ejemplo `Obra_v04_cubierta.rvt`, y lee el resultado. Si falla, corrige y repite.
4. Aplica los controles de versión de la sección 6.
5. Muestra un resumen con fotos: lo hecho, lo que no calza y lo que no se pudo comprobar. El usuario aprueba la versión o pide cambios.

**Qué guarda cada pieza:** su partida, su decisión y su estado.

**Colores en la vista 3D:** amarillo, supuesto; naranjo, falta confirmar.

**Partidas calculadas:** cables y accesorios no se dibujan uno a uno. Salen de una fórmula sobre lo ya modelado, que se anota como origen.

**Condiciones para los scripts**
- Abrir los archivos por su ruta y no mostrar ventanas ni preguntas.
- Escribir el resultado en un archivo de texto que termine con `FIN CORRECTO`.
- Revisar que haya al menos 4 GB de memoria libre antes de partir.
- No cerrar nunca un Revit que otra persona tenga abierto.
- Si la versión ya existe, detenerse. No sobrescribir.
- Guardar con cada versión los datos con que se construyó.

**Prueba realizada:** segundo proyecto, con Revit 2027 y pyRevit en Windows. 13 versiones, 3.482 piezas en la última, cerca de 1 minuto por versión y ningún clic para construir.

Siguen siendo del usuario: aprobar la versión final, definir criterios y enviar documentos.

## 9. Pérdidas, esponjamiento y compactación

Son tres cosas distintas y no se mezclan:

| Concepto | Qué es | Ejemplo | Cálculo |
|---|---|---|---|
| **Merma** | Material que se compra y se pierde en cortes, roturas o derrames | Madera, cerámica, hormigón, fierro | neta × (1 + %) |
| **Esponjamiento** | La tierra ocupa más al excavarla. No se pierde nada | Retiro a botadero | m³ en terreno × (1 + %) |
| **Compactación** | El relleno se achica al compactarlo: hay que comprar más | Estabilizado, grava | m³ compactado × (1 + %) |

La madera tiene merma, no esponjamiento.

**Reglas**
1. Guardar siempre tres datos: **neta, porcentaje y final**. Sin la neta no se puede comparar ni controlar la obra.
2. Los porcentajes salen de `PERDIDAS.csv`. Orden de prioridad: EETT de la obra, dato del proveedor o de obras propias, tabla.
3. **La pérdida se cobra una sola vez.** Si está en la cantidad, el precio unitario va sin pérdida.
4. La mano de obra rinde sobre la cantidad neta. Si el precio unitario la incluye, calcular su costo con la neta y repartirlo en la cantidad final.
5. Los traslapos no son pérdida: se miden aparte, según plano o EETT.
6. Si las piezas ya se acomodaron en tiras o planchas enteras, el sobrante del corte ya está contado. Usar el mayor entre eso y el porcentaje, no los dos.
7. Primero aplicar el porcentaje, después redondear a la unidad de compra.
8. La excavación se mide en banco, sin esponjamiento. El esponjamiento va en la carga, el transporte y el botadero.
9. Un relleno pedido en m² mantiene su superficie si es faena. La compactación se aplica al material que se compra.
10. Sin pérdida: unidades, globales, meses, replanteos, trazados y despejes. Los repuestos se acuerdan aparte.
11. Una partida que mezcla materiales, como un tabique, usa un porcentaje de conjunto. Para comprar, cada material usa el suyo.

**Ejemplos**
- Cerámica: 50 m² netos × 1,08 = 54 m².
- Tierra: 100 m³ excavados × 1,25 = 125 m³ al botadero.
- Estabilizado: 100 m³ compactados × 1,18 = 118 m³ comprados.

**Antes de presentar la oferta:** una guía de cubicación chilena, que cita la NCh 353, dice que las cubicaciones no llevan pérdidas y que estas van en el precio unitario. Por decisión del usuario, aquí van en la cantidad. Si las bases exigen cantidades netas, presentar la neta y pasar el mismo porcentaje al precio: el total no cambia. Si se paga por cantidad ejecutada, consultarlo, porque la pérdida podría no pagarse.

**Respaldo de los porcentajes:** ninguno viene de una norma. Hay publicados, de las EETT, calculados y supuestos; la columna `respaldo` lo indica. Reemplazarlos con datos de obras propias mejora el método.

**Fuentes**
- Chilecubica, pérdidas de materiales: https://www.chilecubica.com/estudio-costos/porcentaje-de-p%C3%A9rdida/
- U. de Chile, pérdidas en obras de extensión: https://repositorio.uchile.cl/handle/2250/104976 (midió 19 % en cerámicas y 24,1 % en yeso cartón)
- Sodimac, planchas de yeso cartón: https://www.sodimac.cl/sodimac-cl/content/que-es-y-para-que-sirve-la-placa-yeso-carton
- Víctor Yepes, UPV, esponjamiento: https://victoryepes.blogs.upv.es/2019/03/01/coeficiente-de-esponjamiento-en-movimiento-de-tierras/
- Organización de Obras, compactación: https://organizaciondeobras.wordpress.com/2013/10/25/esponjamiento-compactacion-y-compensacion-de-tierras/
- Guía de cubicación que cita la NCh 353: https://www.curriculumnacional.cl/614/articles-228610_recurso_6.docx

## 10. Límites: lo que todavía no está probado

- El constructor usado en ese proyecto trae sus nombres, niveles y partidas. El de `3 Herramientas\Revit\Constructor` es una versión genérica y básica, probada solo con su edificio de ejemplo.
- La construcción sin clics se probó en un solo equipo y con una sola versión de Revit.
- El modelo no reemplaza un cálculo estructural, eléctrico ni sanitario.
- No se revisaron todos los choques entre instalaciones y estructura.
- Las cantidades no se han comparado con una obra ya construida.
- Faltan por probar la entrega de la oferta (etapa 5) y el seguimiento de obra (etapa 6).
