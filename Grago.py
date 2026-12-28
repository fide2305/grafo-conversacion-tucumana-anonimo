# ============================================================================
# Qué hace este script, en pocas palabras:
#   1. Lee las publicaciones de X exportadas de Brandwatch.
#   2. Arma una red: cada cuenta es un nodo, y si A menciona a B hay una línea A -> B.
#   3. Calcula qué tan importante es cada cuenta (cuánto la mencionan, si es "puente", etc.).
#   4. Dibuja el gráfico (grafo.png) y exporta todo a front/datos.js para la web.
# Se corre por bloques (las celdas "# %%" son las secciones de Spyder / VS Code).
# ============================================================================
import numpy as np                # cuentas matemáticas (raíces, ángulos, percentiles)
import networkx as nx             # arma la red y calcula las métricas de importancia
import pandas as pd               # tablas (leer los CSV)
import duckdb as db               # permite hacer consultas SQL sobre las tablas de pandas
import matplotlib.pyplot as plt   # dibuja el gráfico

# %% carga
# la genera Tablas/limpieza.py a partir de los exports de Brandwatch: una fila por publicación
# (cuenta_autor, nombre_autor, sentimiento, cuentas_mencionadas, url_post, etc.)
datosLimpios = pd.read_csv("Tablas/DataLimpia.csv")
                                                     # (las autoimenciones ya vienen descartadas de acá)

# %% sectores y colores
# Diccionario "cuenta -> espacio político" de los actores con cargo (políticos, funcionarios).
# Las claves van en minúscula y sin @. Estar acá = contorno dorado en el gráfico.
sector = {
    # Oficialismo
    "oficialismo_actor_01": "Oficialismo",
    "oficialismo_actor_02": "Oficialismo",
    "oficialismo_actor_03": "Oficialismo",
    "oficialismo_actor_04": "Oficialismo",
    "oficialismo_actor_05": "Oficialismo",
    "oficialismo_actor_06": "Oficialismo",
    "oficialismo_actor_07": "Oficialismo",
    "oficialismo_actor_08": "Oficialismo",
    "oficialismo_actor_09": "Oficialismo",
    "oficialismo_actor_10": "Oficialismo",
    "oficialismo_actor_11": "Oficialismo",
    "oficialismo_actor_12": "Oficialismo",
    "oficialismo_actor_13": "Oficialismo",
    "oficialismo_actor_14": "Oficialismo",
    "oficialismo_actor_15": "Oficialismo",
    "oficialismo_actor_16": "Oficialismo",
    "oficialismo_actor_17": "Oficialismo",
    "oficialismo_actor_18": "Oficialismo",
    "oficialismo_actor_19": "Oficialismo",
    # Oposición A
    "oposicion_a_actor_01": "Oposición A",
    "oposicion_a_actor_02": "Oposición A",
    "oposicion_a_actor_03": "Oposición A",
    "oposicion_a_actor_04": "Oposición A",
    "oposicion_a_actor_05": "Oposición A",
    "oposicion_a_actor_06": "Oposición A",
    "oposicion_a_actor_07": "Oposición A",
    "oposicion_a_actor_08": "Oposición A",
    "oposicion_a_actor_09": "Oposición A",
    "oposicion_a_actor_10": "Oposición A",
    "oposicion_a_actor_11": "Oposición A",
    "oposicion_a_actor_12": "Oposición A",
    # Oposición B
    "oposicion_b_actor_01": "Oposición B",
    "oposicion_b_actor_02": "Oposición B",
    "oposicion_b_actor_03": "Oposición B",
    "oposicion_b_actor_04": "Oposición B",
    "oposicion_b_actor_05": "Oposición B",
    "oposicion_b_actor_06": "Oposición B",
    "oposicion_b_actor_07": "Oposición B",
    "oposicion_b_actor_08": "Oposición B",
    "oposicion_b_actor_09": "Oposición B",
    # Oposición C
    "oposicion_c_actor_01": "Oposición C",
    "oposicion_c_actor_02": "Oposición C",
    "oposicion_c_actor_03": "Oposición C",
    "oposicion_c_actor_04": "Oposición C",
}

# %% cuentas clasificadas (no son actores políticos: van con el color de su espacio, sin contorno)
# Las que tenían '-' o quedaron vacías siguen como 'Otros' (neutras).
# Es el mismo tipo de diccionario que arriba, pero para militantes, medios y cuentas de apoyo.
# Para sumar una cuenta nueva: agregar una línea  "handle_en_minuscula": "Espacio",
# (el espacio tiene que existir en `colores`, más abajo). Cualquier cuenta que no esté en
# ninguno de los dos diccionarios queda como "Otros" (gris).
clasificadas = {
    # Oficialismo (apoyo)
    "oficialismo_apoyo_01": "Oficialismo (apoyo)",
    "oficialismo_apoyo_02": "Oficialismo (apoyo)",
    "oficialismo_apoyo_03": "Oficialismo (apoyo)",
    "oficialismo_apoyo_04": "Oficialismo (apoyo)",
    "oficialismo_apoyo_05": "Oficialismo (apoyo)",
    "oficialismo_apoyo_06": "Oficialismo (apoyo)",
    "oficialismo_apoyo_07": "Oficialismo (apoyo)",
    "oficialismo_apoyo_08": "Oficialismo (apoyo)",
    "oficialismo_apoyo_09": "Oficialismo (apoyo)",
    "oficialismo_apoyo_10": "Oficialismo (apoyo)",
    "oficialismo_apoyo_100": "Oficialismo (apoyo)",
    "oficialismo_apoyo_101": "Oficialismo (apoyo)",
    "oficialismo_apoyo_102": "Oficialismo (apoyo)",
    "oficialismo_apoyo_103": "Oficialismo (apoyo)",
    "oficialismo_apoyo_104": "Oficialismo (apoyo)",
    "oficialismo_apoyo_11": "Oficialismo (apoyo)",
    "oficialismo_apoyo_12": "Oficialismo (apoyo)",
    "oficialismo_apoyo_13": "Oficialismo (apoyo)",
    "oficialismo_apoyo_14": "Oficialismo (apoyo)",
    "oficialismo_apoyo_15": "Oficialismo (apoyo)",
    "oficialismo_apoyo_16": "Oficialismo (apoyo)",
    "oficialismo_apoyo_17": "Oficialismo (apoyo)",
    "oficialismo_apoyo_18": "Oficialismo (apoyo)",
    "oficialismo_apoyo_19": "Oficialismo (apoyo)",
    "oficialismo_apoyo_20": "Oficialismo (apoyo)",
    "oficialismo_apoyo_21": "Oficialismo (apoyo)",
    "oficialismo_apoyo_22": "Oficialismo (apoyo)",
    "oficialismo_apoyo_23": "Oficialismo (apoyo)",
    "oficialismo_apoyo_24": "Oficialismo (apoyo)",
    "oficialismo_apoyo_25": "Oficialismo (apoyo)",
    "oficialismo_apoyo_26": "Oficialismo (apoyo)",
    "oficialismo_apoyo_27": "Oficialismo (apoyo)",
    "oficialismo_apoyo_28": "Oficialismo (apoyo)",
    "oficialismo_apoyo_29": "Oficialismo (apoyo)",
    "oficialismo_apoyo_30": "Oficialismo (apoyo)",
    "oficialismo_apoyo_31": "Oficialismo (apoyo)",
    "oficialismo_apoyo_32": "Oficialismo (apoyo)",
    "oficialismo_apoyo_33": "Oficialismo (apoyo)",
    "oficialismo_apoyo_34": "Oficialismo (apoyo)",
    "oficialismo_apoyo_35": "Oficialismo (apoyo)",
    "oficialismo_apoyo_36": "Oficialismo (apoyo)",
    "oficialismo_apoyo_37": "Oficialismo (apoyo)",
    "oficialismo_apoyo_38": "Oficialismo (apoyo)",
    "oficialismo_apoyo_39": "Oficialismo (apoyo)",
    "oficialismo_apoyo_40": "Oficialismo (apoyo)",
    "oficialismo_apoyo_41": "Oficialismo (apoyo)",
    "oficialismo_apoyo_42": "Oficialismo (apoyo)",
    "oficialismo_apoyo_43": "Oficialismo (apoyo)",
    "oficialismo_apoyo_44": "Oficialismo (apoyo)",
    "oficialismo_apoyo_45": "Oficialismo (apoyo)",
    "oficialismo_apoyo_46": "Oficialismo (apoyo)",
    "oficialismo_apoyo_47": "Oficialismo (apoyo)",
    "oficialismo_apoyo_48": "Oficialismo (apoyo)",
    "oficialismo_apoyo_49": "Oficialismo (apoyo)",
    "oficialismo_apoyo_50": "Oficialismo (apoyo)",
    "oficialismo_apoyo_51": "Oficialismo (apoyo)",
    "oficialismo_apoyo_52": "Oficialismo (apoyo)",
    "oficialismo_apoyo_53": "Oficialismo (apoyo)",
    "oficialismo_apoyo_54": "Oficialismo (apoyo)",
    "oficialismo_apoyo_55": "Oficialismo (apoyo)",
    "oficialismo_apoyo_56": "Oficialismo (apoyo)",
    "oficialismo_apoyo_57": "Oficialismo (apoyo)",
    "oficialismo_apoyo_58": "Oficialismo (apoyo)",
    "oficialismo_apoyo_59": "Oficialismo (apoyo)",
    "oficialismo_apoyo_60": "Oficialismo (apoyo)",
    "oficialismo_apoyo_61": "Oficialismo (apoyo)",
    "oficialismo_apoyo_62": "Oficialismo (apoyo)",
    "oficialismo_apoyo_63": "Oficialismo (apoyo)",
    "oficialismo_apoyo_64": "Oficialismo (apoyo)",
    "oficialismo_apoyo_65": "Oficialismo (apoyo)",
    "oficialismo_apoyo_66": "Oficialismo (apoyo)",
    "oficialismo_apoyo_67": "Oficialismo (apoyo)",
    "oficialismo_apoyo_68": "Oficialismo (apoyo)",
    "oficialismo_apoyo_69": "Oficialismo (apoyo)",
    "oficialismo_apoyo_70": "Oficialismo (apoyo)",
    "oficialismo_apoyo_71": "Oficialismo (apoyo)",
    "oficialismo_apoyo_72": "Oficialismo (apoyo)",
    "oficialismo_apoyo_73": "Oficialismo (apoyo)",
    "oficialismo_apoyo_74": "Oficialismo (apoyo)",
    "oficialismo_apoyo_75": "Oficialismo (apoyo)",
    "oficialismo_apoyo_76": "Oficialismo (apoyo)",
    "oficialismo_apoyo_77": "Oficialismo (apoyo)",
    "oficialismo_apoyo_78": "Oficialismo (apoyo)",
    "oficialismo_apoyo_79": "Oficialismo (apoyo)",
    "oficialismo_apoyo_80": "Oficialismo (apoyo)",
    "oficialismo_apoyo_81": "Oficialismo (apoyo)",
    "oficialismo_apoyo_82": "Oficialismo (apoyo)",
    "oficialismo_apoyo_83": "Oficialismo (apoyo)",
    "oficialismo_apoyo_84": "Oficialismo (apoyo)",
    "oficialismo_apoyo_85": "Oficialismo (apoyo)",
    "oficialismo_apoyo_86": "Oficialismo (apoyo)",
    "oficialismo_apoyo_87": "Oficialismo (apoyo)",
    "oficialismo_apoyo_88": "Oficialismo (apoyo)",
    "oficialismo_apoyo_89": "Oficialismo (apoyo)",
    "oficialismo_apoyo_90": "Oficialismo (apoyo)",
    "oficialismo_apoyo_91": "Oficialismo (apoyo)",
    "oficialismo_apoyo_92": "Oficialismo (apoyo)",
    "oficialismo_apoyo_93": "Oficialismo (apoyo)",
    "oficialismo_apoyo_94": "Oficialismo (apoyo)",
    "oficialismo_apoyo_95": "Oficialismo (apoyo)",
    "oficialismo_apoyo_96": "Oficialismo (apoyo)",
    "oficialismo_apoyo_97": "Oficialismo (apoyo)",
    "oficialismo_apoyo_98": "Oficialismo (apoyo)",
    "oficialismo_apoyo_99": "Oficialismo (apoyo)",
    # Oposición A (apoyo)
    "oposicion_a_apoyo_01": "Oposición A (apoyo)",
    "oposicion_a_apoyo_02": "Oposición A (apoyo)",
    "oposicion_a_apoyo_03": "Oposición A (apoyo)",
    "oposicion_a_apoyo_04": "Oposición A (apoyo)",
    "oposicion_a_apoyo_05": "Oposición A (apoyo)",
    "oposicion_a_apoyo_06": "Oposición A (apoyo)",
    "oposicion_a_apoyo_07": "Oposición A (apoyo)",
    "oposicion_a_apoyo_08": "Oposición A (apoyo)",
    "oposicion_a_apoyo_09": "Oposición A (apoyo)",
    "oposicion_a_apoyo_10": "Oposición A (apoyo)",
    "oposicion_a_apoyo_11": "Oposición A (apoyo)",
    "oposicion_a_apoyo_12": "Oposición A (apoyo)",
    "oposicion_a_apoyo_13": "Oposición A (apoyo)",
    "oposicion_a_apoyo_14": "Oposición A (apoyo)",
    "oposicion_a_apoyo_15": "Oposición A (apoyo)",
    "oposicion_a_apoyo_16": "Oposición A (apoyo)",
    "oposicion_a_apoyo_17": "Oposición A (apoyo)",
    "oposicion_a_apoyo_18": "Oposición A (apoyo)",
    "oposicion_a_apoyo_19": "Oposición A (apoyo)",
    "oposicion_a_apoyo_20": "Oposición A (apoyo)",
    "oposicion_a_apoyo_21": "Oposición A (apoyo)",
    "oposicion_a_apoyo_22": "Oposición A (apoyo)",
    "oposicion_a_apoyo_23": "Oposición A (apoyo)",
    "oposicion_a_apoyo_24": "Oposición A (apoyo)",
    "oposicion_a_apoyo_25": "Oposición A (apoyo)",
    "oposicion_a_apoyo_26": "Oposición A (apoyo)",
    "oposicion_a_apoyo_27": "Oposición A (apoyo)",
    "oposicion_a_apoyo_28": "Oposición A (apoyo)",
    "oposicion_a_apoyo_29": "Oposición A (apoyo)",
    "oposicion_a_apoyo_30": "Oposición A (apoyo)",
    "oposicion_a_apoyo_31": "Oposición A (apoyo)",
    "oposicion_a_apoyo_32": "Oposición A (apoyo)",
    "oposicion_a_apoyo_33": "Oposición A (apoyo)",
    "oposicion_a_apoyo_34": "Oposición A (apoyo)",
    "oposicion_a_apoyo_35": "Oposición A (apoyo)",
    "oposicion_a_apoyo_36": "Oposición A (apoyo)",
    "oposicion_a_apoyo_37": "Oposición A (apoyo)",
    "oposicion_a_apoyo_38": "Oposición A (apoyo)",
    "oposicion_a_apoyo_39": "Oposición A (apoyo)",
    "oposicion_a_apoyo_40": "Oposición A (apoyo)",
    "oposicion_a_apoyo_41": "Oposición A (apoyo)",
    "oposicion_a_apoyo_42": "Oposición A (apoyo)",
    "oposicion_a_apoyo_43": "Oposición A (apoyo)",
    "oposicion_a_apoyo_44": "Oposición A (apoyo)",
    "oposicion_a_apoyo_45": "Oposición A (apoyo)",
    "oposicion_a_apoyo_46": "Oposición A (apoyo)",
    "oposicion_a_apoyo_47": "Oposición A (apoyo)",
    "oposicion_a_apoyo_48": "Oposición A (apoyo)",
    "oposicion_a_apoyo_49": "Oposición A (apoyo)",
    "oposicion_a_apoyo_50": "Oposición A (apoyo)",
    "oposicion_a_apoyo_51": "Oposición A (apoyo)",
    "oposicion_a_apoyo_52": "Oposición A (apoyo)",
    "oposicion_a_apoyo_53": "Oposición A (apoyo)",
    "oposicion_a_apoyo_54": "Oposición A (apoyo)",
    "oposicion_a_apoyo_55": "Oposición A (apoyo)",
    "oposicion_a_apoyo_56": "Oposición A (apoyo)",
    "oposicion_a_apoyo_57": "Oposición A (apoyo)",
    "oposicion_a_apoyo_58": "Oposición A (apoyo)",
    "oposicion_a_apoyo_59": "Oposición A (apoyo)",
    "oposicion_a_apoyo_60": "Oposición A (apoyo)",
    "oposicion_a_apoyo_61": "Oposición A (apoyo)",
    "oposicion_a_apoyo_62": "Oposición A (apoyo)",
    "oposicion_a_apoyo_63": "Oposición A (apoyo)",
    "oposicion_a_apoyo_64": "Oposición A (apoyo)",
    "oposicion_a_apoyo_65": "Oposición A (apoyo)",
    # Medios
    "medio_01": "Medios",
    "medio_02": "Medios",
    "medio_03": "Medios",
    "medio_04": "Medios",
    "medio_05": "Medios",
    "medio_06": "Medios",
    "medio_07": "Medios",
    "medio_08": "Medios",
    "medio_09": "Medios",
    "medio_10": "Medios",
    "medio_11": "Medios",
    "medio_12": "Medios",
}

# Color de cada espacio, en formato hexadecimal. Lo usan tanto el gráfico como la web.
colores = {
    "Oficialismo": "#00b85c",   # verde (el verde de Hegemón, un poco más oscuro para que se lea sobre fondo claro)
    "Oposición C": "#f28c28",   # naranja
    "Oposición A": "#f06aa8",   # rosa
    "Oposición B": "#1aa7c9",   # cian
    # Mismo color que su espacio, pero sin contorno dorado
    "Oficialismo (apoyo)": "#00b85c",   # verde (como Oficialismo)
    "Oposición A (apoyo)": "#f06aa8",   # rosa (como Oposición A)
    "Medios":              "#d00000",   # rojo fuerte
    "Otros":       "#c8c8c8",   # gris (el resto de la conversación)
}

# %% aristas
# Una "arista" es una línea del grafo: de qué cuenta (origen) a qué cuenta (destino) va la mención.
# La columna `cuentas_mencionadas` puede traer varias cuentas separadas por "|" (un post que menciona a
# varios), así que primero se separan: queda una fila por cada mención.
# Después se cuenta cuántas veces se repite cada par:
#   weight    = cantidad de menciones (más menciones = línea más gruesa, cuentas más cerca)
#   distancia = 1/weight, la inversa: más menciones = más "cerca". La usan las métricas de abajo.
aristas = db.sql("""
    WITH m AS (
        SELECT lower(trim(cuenta_autor)) AS origen,
               lower(trim(unnest(string_split(cuentas_mencionadas, '|')))) AS destino
        FROM datosLimpios
        WHERE cuentas_mencionadas IS NOT NULL AND cuentas_mencionadas <> ''
    )
    SELECT origen, destino,
           count(*)      AS weight,
           1.0 / count(*) AS distancia
    FROM m
    WHERE origen <> destino   -- red de seguridad: ignora una cuenta que se menciona a sí misma
    GROUP BY origen, destino
    ORDER BY weight DESC, origen, destino   -- desempate fijo: el layout sale igual en cada corrida
""").df()

# %% grafo
# Se crea el grafo a partir de la tabla de aristas. DiGraph = "dirigido": importa quién
# menciona a quién (A -> B no es lo mismo que B -> A).
G = nx.from_pandas_edgelist(
    aristas, source="origen", target="destino",
    edge_attr=["weight", "distancia"],
    create_using=nx.DiGraph,
)

# A cada cuenta (nodo) se le agregan datos propios: espacio, color y cuántas menciones recibe/hace.
for n in G.nodes:
    # busca primero entre los actores con cargo, después entre los clasificados, y si no está, "Otros"
    s = sector.get(n) or clasificadas.get(n, "Otros")
    G.nodes[n]["cargo"] = n in sector      # político / gobernador / con cargo -> contorno dorado
    G.nodes[n]["sector"] = s
    G.nodes[n]["color"] = colores[s]
    G.nodes[n]["recibidas"] = G.in_degree(n, weight="weight")   # menciones que recibe
    G.nodes[n]["hechas"] = G.out_degree(n, weight="weight")     # menciones que hace

# %% metricas
# Cuatro medidas de "importancia" de cada cuenta, que se guardan en el nodo:
#   grado_in       : qué parte del resto de las cuentas la menciona (popularidad)
#   grado_out      : a qué parte del resto menciona ella (actividad)
#   cercania       : qué tan fácil le resulta a las demás llegar a ella siguiendo menciones
#   intermediacion : cuántos caminos entre otras cuentas pasan por ella (rol de "puente")
nx.set_node_attributes(G, nx.in_degree_centrality(G), "grado_in")
nx.set_node_attributes(G, nx.out_degree_centrality(G), "grado_out")
nx.set_node_attributes(G, nx.closeness_centrality(G, distance="distancia"), "cercania")
nx.set_node_attributes(G, nx.betweenness_centrality(G, weight="distancia"), "intermediacion")

# %% grafico
# Se grafica solo la componente más conectada: el "bloque principal" de cuentas que están
# unidas entre sí. Las cuentas aisladas o en grupitos chicos quedan afuera del PNG
# (más abajo se ubican igual en la web).
H = G.subgraph(max(nx.weakly_connected_components(G), key=len))

# Posición de cada cuenta en el plano. spring_layout simula resortes: todas las cuentas se
# repelen, y las que se mencionan quedan unidas (más menciones = más cerca).
#   k          : distancia ideal entre cuentas. Más alto = nodos más separados.
#   iterations : cuántas veces se acomoda; más iteraciones = resultado más estable.
#   seed       : punto de partida fijo, para que el dibujo salga igual en cada corrida.
pos = nx.spring_layout(H.to_undirected(), weight="weight", k=6 / len(H) ** 0.5 * 5, iterations=500, seed=42)

tam = [4 + H.nodes[n]["recibidas"] ** 0.5 * 6 for n in H]   # tamaño: crece con las menciones recibidas
col = [H.nodes[n]["color"] for n in H]                       # color según el espacio

fig, ax = plt.subplots(figsize=(22, 16))
# primero las líneas (transparentes, para que no tapen); el grosor crece con la cantidad de menciones
nx.draw_networkx_edges(H, pos, ax=ax, alpha=0.15, arrows=False,
                       width=[0.3 + H[u][v]["weight"] * 0.2 for u, v in H.edges])
DORADO = "#d4a017"
idx = {n: i for i, n in enumerate(H)}   # posición de cada cuenta en la lista `tam`
nl = [n for n in H if not H.nodes[n]["cargo"]]   # cuentas sin cargo: se dibujan primero
cl = [n for n in H if H.nodes[n]["cargo"]]      # político / con cargo, se dibujan arriba
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=nl, node_size=[tam[idx[n]] for n in nl],
                       node_color=[H.nodes[n]["color"] for n in nl], linewidths=0.3, edgecolors="white")
# redondel dorado = un círculo dorado más grande detrás del nodo (así no tapa el color)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=cl, node_size=[tam[idx[n]] * 1.6 + 25 for n in cl],
                       node_color=DORADO, linewidths=0)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=cl, node_size=[tam[idx[n]] for n in cl],
                       node_color=[H.nodes[n]["color"] for n in cl], linewidths=0)
# leyenda: un punto por cada espacio + el borde dorado
ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, label=s) for s, c in colores.items()]
          + [plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=DORADO,
                        markeredgewidth=2, label="Político / con cargo")])
ax.set_title("Conversación política Tucumán: menciones entre cuentas")
xs, ys = zip(*pos.values())
ax.set_xlim(np.percentile(xs, 1), np.percentile(xs, 99))   # zoom al núcleo, recorta outliers
ax.set_ylim(np.percentile(ys, 1), np.percentile(ys, 99))
ax.axis("off")
plt.tight_layout()
plt.savefig("grafo.png", dpi=200)
plt.show()

# tabla con todos los datos de cada cuenta (una fila por cuenta), útil para explorar en Spyder
ads = pd.DataFrame.from_dict(dict(G.nodes(data=True)), orient="index").rename_axis("cuenta")

# %% guardar el grafo para consultas.py
# Se guarda G (con todos los datos de cada cuenta) para poder hacer preguntas en consultas.py
# sin volver a correr este script entero.
import pickle
with open("Tablas/grafo.pkl", "wb") as f:
    pickle.dump(G, f)

# %% exportar para el front  (genera front/datos.js, que lee front/index.html)
import json
import os

# Nombre visible de cada cuenta (el texto entre paréntesis al inicio del post: "handle (Nombre)@...")
nombres = dict(db.sql("""
    SELECT lower(trim(cuenta_autor)), any_value(nombre_autor)
    FROM datosLimpios WHERE cuenta_autor IS NOT NULL GROUP BY 1
""").fetchall())

# un registro por mención (autor -> cuenta mencionada), con el post, tipo y sentimiento
menciones = db.sql("""
    SELECT lower(trim(cuenta_autor)) AS o, lower(trim(unnest(string_split(cuentas_mencionadas, '|')))) AS d,
           url_post, tipo_interaccion AS t, sentimiento AS s
    FROM datosLimpios
    WHERE cuentas_mencionadas IS NOT NULL AND cuentas_mencionadas <> ''
""").df()

# Se abrevian los textos para que el archivo que lee la web pese menos:
TIPO = {"retweet": "r", "respuesta": "p", "original": "o", "mencion": "m"}
SENT = {"Negative": 0, "Neutral": 1, "Positive": 2}   # el número es la posición en [neg, neu, pos]
# posts[(A, B)] = lista de posts en los que A mencionó a B -> [link, tipo, sentimiento].
# Es lo que la web muestra al abrir "posts" dentro de una mención.
posts = {}
for o, d, url, t, s in menciones.itertuples(index=False):
    if o != d:
        posts.setdefault((o, d), []).append([url, TIPO.get(t, "m"), SENT.get(s, 1)])

# Cuántos posts negativos / neutrales / positivos publicó cada cuenta (es el tono de lo que
# ELLA dice, no de lo que dicen de ella). Se cuenta por cuenta y por sentimiento.
sent_autor = {}   # sentimiento de lo que publica cada cuenta: [neg, neu, pos]
for a, s, n in db.sql("SELECT lower(trim(cuenta_autor)), sentimiento, count(*) FROM datosLimpios GROUP BY 1, 2").fetchall():
    sent_autor.setdefault(a, [0, 0, 0])[SENT.get(s, 1)] += n

# posiciones fijas: el núcleo usa el mismo layout del gráfico; las componentes chicas van en un anillo alrededor
def abrir(x, y, e=0.6):   # abre el centro (los hubs quedan muy juntos): r -> r**e, sin cambiar el ángulo
    r = float(np.hypot(x, y))
    f = r ** (e - 1) if r else 1
    return float(x) * f, float(y) * f
fijas = {n: abrir(x, y) for n, (x, y) in pos.items()}
chicas = [c for c in nx.weakly_connected_components(G) if not c <= set(H)]
for i, c in enumerate(chicas):
    ang = 2 * np.pi * i / len(chicas)
    # `c` es un set y su orden cambia entre corridas: se arma el subgrafo con los nodos en el orden
    # fijo de G, así la semilla parte siempre del mismo lugar y el grupo no se mueve.
    sub = nx.Graph()
    sub.add_nodes_from(n for n in G if n in c)
    sub.add_edges_from(G.subgraph(c).to_undirected().edges(data=True))
    for n, (x, y) in nx.spring_layout(sub, seed=42, scale=0.04).items():
        fijas[n] = (1.3 * np.cos(ang) + float(x), 1.3 * np.sin(ang) + float(y))

front = {
    "colores": colores,
    "nodos": [{
        "id": n, "nombre": nombres.get(n) or "", "sector": d["sector"], "cargo": d["cargo"],
        "rec": int(d["recibidas"]), "hec": int(d["hechas"]),                  # menciones (con peso)
        "gin": G.in_degree(n), "gout": G.out_degree(n),                       # cuentas distintas
        "cer": round(d["cercania"], 5), "int": round(d["intermediacion"], 5),
        "sent": sent_autor.get(n, [0, 0, 0]),
        "x": round(fijas[n][0], 4), "y": round(fijas[n][1], 4),
    } for n, d in G.nodes(data=True)],
    "aristas": [{"s": o, "t": t, "w": int(w), "p": posts.get((o, t), [])}
                for o, t, w in aristas[["origen", "destino", "weight"]].itertuples(index=False)],
}
os.makedirs("front", exist_ok=True)
with open("front/datos.js", "w", encoding="utf-8") as f:
    f.write("window.GRAFO = " + json.dumps(front, ensure_ascii=False, separators=(",", ":")) + ";")
