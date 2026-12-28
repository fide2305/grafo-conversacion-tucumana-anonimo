# Grafo de la conversación política provincial

Mapa de quién habla con quién en la conversación política de Tucumán en X: cada cuenta es un punto y cada mención entre dos cuentas es una línea que las une. Mirado en conjunto, muestra cómo está armada la conversación: qué cuentas concentran la atención, cuáles forman grupos que se mencionan entre sí y cuáles conectan espacios que de otro modo no se cruzarían.

> **Datos anonimizados.** Las cuentas aparecen con alias por rol (`oficialismo_actor_01`, `oposicion_a_apoyo_12`, `medio_03`, `cuenta_0412`) y los espacios políticos con nombres genéricos. Se quitaron los textos de las publicaciones, los nombres visibles y los links. La estructura de la red, las fechas y el sentimiento son los reales.

## Contenido

- [Qué hay en el repo](#qué-hay-en-el-repo)
- [De dónde salen los datos](#de-dónde-salen-los-datos)
- [Cómo se lee](#cómo-se-lee)
- [Categorías](#categorías)
- [Indicadores de cada cuenta](#indicadores-de-cada-cuenta)
- [Conclusiones](#conclusiones)

## Qué hay en el repo

| Archivo | Qué hace |
|---|---|
| `Tablas/limpieza.py` | Une los exports de Brandwatch (`Data 1–4.csv`), descarta duplicados y arma `DataLimpia.csv`: una fila por publicación con autor, fecha, sentimiento, tipo de interacción y cuentas mencionadas. |
| `Grago.py` | Arma la red de menciones (NetworkX), clasifica las cuentas por espacio, calcula centralidades, dibuja `grafo.png` y exporta `front/datos.js` para la web. |
| `consultas.py` | Preguntas puntuales sobre el grafo: menciones dentro y fuera de cada espacio, comunidades (Louvain) y lista de cuentas sin clasificar con más conexiones. |
| `front/` | Visualización interactiva en HTML + [force-graph](https://github.com/vasturiano/force-graph): búsqueda, filtros por categoría, ranking y ficha de cada cuenta. |

**Stack:** Python, pandas, DuckDB (SQL sobre DataFrames), NetworkX, matplotlib; HTML/JS estático en el front.

### Cómo correrlo

```bash
pip install pandas duckdb networkx matplotlib numpy
python Tablas/limpieza.py   # genera Tablas/DataLimpia.csv
python Grago.py             # genera grafo.png, front/datos.js y Tablas/grafo.pkl
python consultas.py         # imprime las consultas
cd front && python -m http.server 8000   # abrir http://localhost:8000
```

Los scripts se pueden correr enteros o por celdas (`# %%`, en Spyder o VS Code).

## De dónde salen los datos

El grafo se arma con 36.133 publicaciones en X sobre política provincial, publicadas entre el 1 de noviembre y el 19 de diciembre de 2026 y exportadas de Brandwatch. Son todas las publicaciones de X del período que mencionan a otro actor de la conversación.

De esas publicaciones se toman las menciones entre cuentas: retuits, respuestas y menciones directas. El resultado son 4.647 cuentas y 13.080 vínculos entre ellas. Cada vínculo indica que una cuenta mencionó a otra al menos una vez en el período.

## Cómo se lee

- **Punto:** una cuenta de X.
- **Línea:** una cuenta mencionó a otra. Cuanto más gruesa, más veces lo hizo.
- **Tamaño del punto:** cuánto pesa la cuenta en la conversación. Por defecto, cuántas veces la mencionan.
- **Color:** el espacio político al que pertenece la cuenta. Las cuentas sin clasificar o que no militan para ningún espacio van en gris.
- **Borde dorado:** políticos y funcionarios con cargo.

Al hacer clic en una cuenta se ve quién la menciona, a quién menciona y el tono de lo que publica.

### La ubicación de las cuentas

La posición de cada cuenta no se elige a mano: la calcula un algoritmo a partir de las menciones (`spring_layout` de NetworkX, con semilla fija). Funciona como si todas las cuentas se empujaran entre sí y cada mención fuera un resorte que acerca a las dos cuentas que une.

- **Grupos:** las cuentas que se mencionan seguido quedan unidas por muchos resortes y terminan juntas.
- **Puentes:** una cuenta mencionada desde varios grupos queda en el medio, entre ellos.
- **Periferia:** las cuentas con pocas menciones quedan hacia los bordes.
- **Anillo exterior:** los grupos chicos que no tienen ninguna mención con el bloque principal se ubican alrededor.

Lo que se lee es quién está cerca de quién. Las direcciones no significan nada: que un grupo quede arriba, abajo, a la izquierda o a la derecha es casual y no tiene lectura política.

## Categorías

De las 4.647 cuentas, 225 están clasificadas en un espacio político o como medio. El resto, 4.422, queda en "Otros". La clasificación se hizo a mano, cuenta por cuenta.

| Categoría | Color | Qué agrupa | Cuentas |
|---|---|---|---|
| Oficialismo | Azul | Dirigentes y funcionarios del oficialismo provincial | 19 |
| Oficialismo (apoyo) | Azul | Militantes y cuentas que apoyan al oficialismo | 104 |
| Oposición A | Violeta | Dirigentes del principal espacio opositor | 12 |
| Oposición A (apoyo) | Violeta | Militantes y cuentas que apoyan a la Oposición A | 65 |
| Oposición B | Amarillo | Dirigentes de un segundo espacio opositor | 9 |
| Oposición C | Verde oliva | Dirigentes de un tercer espacio | 4 |
| Medios | Rojo | Medios de comunicación y periodistas | 12 |
| Otros | Gris | Cuentas sin clasificar o sin un espacio político atribuido | 4.422 |

Los dirigentes llevan el borde dorado; las cuentas de apoyo comparten el color de su espacio, pero sin borde.

## Indicadores de cada cuenta

La ficha de cada cuenta muestra seis indicadores y el puesto que ocupa en cada uno entre todas las cuentas.

| Indicador | Qué mide | Cómo leerlo |
|---|---|---|
| Recibidas | Cuántas veces la mencionaron | Atención que recibe |
| Hechas | Cuántas veces mencionó a otras | Cuánto participa |
| Mencionada por | Cuántas cuentas distintas la mencionaron | Alcance: no es lo mismo 100 menciones de una sola cuenta que de 100 cuentas |
| Menciona a | A cuántas cuentas distintas mencionó | Con cuántas cuentas interactúa |
| Intermediación | Cuántas veces queda en el camino entre otras dos cuentas | Rol de puente entre grupos |
| Cercanía | Qué tan fácil le resulta al resto llegar a ella siguiendo menciones | Qué tan en el centro de la conversación está |

La ficha también muestra el tono de lo que publica la cuenta (qué parte de sus publicaciones es negativa, neutral o positiva), y las menciones que recibe también están clasificadas por tono.

## Conclusiones

El análisis se centra en las cuentas de apoyo de los distintos espacios: dónde se ubican en el mapa y qué dice eso sobre qué tan orgánico es su comportamiento.

### Las cuentas de apoyo al oficialismo giran alrededor de su dirigente principal y casi no salen de ahí

Dos cuentas quedan más cerca en el mapa cuanto más se mencionan entre sí. Con esa regla en mente, lo primero que resalta al mirar el grafo es un cúmulo de cuentas de apoyo pegado a `oficialismo_actor_01`, el dirigente principal del oficialismo. El grupo gira a su alrededor y queda apartado del centro de la conversación.

Los números lo confirman. De las 104 cuentas de apoyo al oficialismo, 95 (nueve de cada diez) caen en la misma comunidad que `oficialismo_actor_01`. Además, están muy juntas: ocupan un espacio unas tres veces más chico que el de las cuentas de apoyo a la Oposición A.

La posición se explica por cómo interactúan esas cuentas. En la cuenta típica de este grupo, el 86 % de las menciones va a `oficialismo_actor_01`, a otros dirigentes del oficialismo o a otras cuentas de apoyo, y apenas el 7 % a medios o a usuarios de la conversación general. Un perfil real, aunque exprese su opinión política en redes, suele cruzarse con cuentas de otros espacios y comunidades: responde, discute, comparte noticias. En el grafo, eso lo ubica en el centro o en una zona intermedia. Una cuenta que solo orbita a un actor muestra, en cambio, el comportamiento de un perfil creado o dedicado a amplificarlo. Eso no quiere decir que toda cuenta pegada a `oficialismo_actor_01` sea artificial, pero las cuentas de amplificación de este estilo sí caen en esta zona del mapa.

Al estar tan alejadas de la conversación general, estas cuentas terminan hablándose entre ellas: no entran en la conversación cotidiana de Tucumán y pierden credibilidad. Alcanza con abrir alguna para notar algo anormal: la mayoría de sus publicaciones y retuits son genéricos y no tienen relación con la provincia, hasta que aparece un posteo de apoyo al oficialismo. El grafo muestra ese mismo comportamiento, pero en conjunto y a escala.

Esto convierte al mapa en un indicador de integración que se puede medir en el tiempo: si un grupo de cuentas se acerca al centro y empieza a vincularse con otras comunidades, su mensaje está llegando más allá del núcleo propio.

### Las cuentas de apoyo a la Oposición A están repartidas y mezcladas con la conversación general

Con las cuentas de apoyo a la Oposición A pasa lo contrario. Son menos (65 contra 104 del oficialismo) y no forman un bloque: están repartidas en diez comunidades distintas, y la más grande junta solo a 29 de ellas, menos de la mitad.

La diferencia está en con quién hablan. En la cuenta típica de apoyo a la Oposición A, el 41 % de las menciones va a su propio espacio y el 39 % a medios y usuarios de la conversación general, cinco veces más que en las cuentas de apoyo al oficialismo. Además, cada una menciona a unas 45 cuentas distintas, más del doble que las del oficialismo (20). Y casi no hablan de su dirigente principal (`oposicion_a_actor_01`): apenas el 4 % de sus menciones van a él, frente al 39 % que las cuentas oficialistas le dedican a `oficialismo_actor_01`.

Por eso, en el mapa se ven más cerca del centro de la conversación y mezcladas con cuentas de todo tipo. Es el comportamiento que se esperaría de perfiles orgánicos: gente que opina de política, pero que también discute, responde y comparte otros temas. Eso no descarta que este espacio tenga cuentas de amplificación, pero si las tiene, son menos y no se distinguen a simple vista por su ubicación, como sí pasa con el cúmulo del oficialismo.

### Quiénes están en el centro de la conversación y quiénes en las afueras

Para ubicar a cada dirigente se usa la **cercanía**, que mide qué tan fácil le llega la conversación desde el resto de las cuentas, y la cantidad de **cuentas distintas que lo mencionan**.

**En el centro** están los que concentran la conversación política:

- **`oficialismo_actor_01`** es el nodo más central del mapa: 3.871 menciones de 280 cuentas distintas. Pero casi no participa: mencionó a otras cuentas solo 5 veces. Lo nombran mucho, pero no conversa.
- **`oficialismo_actor_02`** (344 menciones de 160 cuentas) y **`oposicion_a_actor_01`** (679 menciones de 184 cuentas) le siguen, con el mismo patrón: mucha conversación recibida y casi nada de diálogo propio.
- De la Oposición A también están cerca del centro **`oposicion_a_actor_02`**, **`oposicion_a_actor_06`** y **`oposicion_a_actor_03`**. Este último es de los pocos dirigentes que menciona más de lo que lo mencionan (193 menciones hechas contra 105 recibidas).
- En la Oposición B, **`oposicion_b_actor_02`** y **`oposicion_b_actor_03`**; en la Oposición C, **`oposicion_c_actor_03`**, que recibe menciones de 83 cuentas distintas sin haber mencionado a ninguna.

**En las afueras** quedan los dirigentes con muy poca presencia en X durante el período: `oficialismo_actor_15` a `oficialismo_actor_19`, `oposicion_a_actor_12`, `oposicion_b_actor_09` y `oposicion_c_actor_04`, todos con una o dos menciones. Estar en la periferia no significa que no tengan peso político, sino que en X casi no se habla de ellos ni hablan ellos.

### Un cúmulo grande es la conversación provincial que no es política

En el mapa aparece un cúmulo grande, de 653 cuentas, armado alrededor de la cuenta de un club de fútbol (`cuenta_0006`) y de tuiteros muy activos como `cuenta_0005` y `cuenta_0007`. Son cuentas de fútbol, memes y temas generales. Aunque la búsqueda apunta a conversación política, este sector se cuela porque esas cuentas en algún momento nombran a alguien de la lista, y así muestra una parte de la conversación general de la provincia.

Este grupo habla mucho más entre sí que con el resto del mapa: tres de cada cuatro menciones de estas cuentas quedan adentro del cúmulo. Por eso sirve como referencia de qué tan orgánica es una cuenta: si aparece cerca de este sector o se vincula con él, está metida en la conversación cotidiana de Tucumán, más allá de la política. Acá se ve otra vez la diferencia entre los dos espacios: 4 cuentas de apoyo a la Oposición A forman parte de este cúmulo, y de las 104 de apoyo al oficialismo, ninguna.
