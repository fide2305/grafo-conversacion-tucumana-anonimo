# ============================================================================
# Consultas sobre el grafo: preguntas puntuales para justificar conclusiones.
# Lee el grafo que guarda Grago.py (Tablas/grafo.pkl), así que primero hay que correr Grago.py.
# Se corre por bloques (celdas "# %%").
# ============================================================================
import pickle
from collections import Counter

import duckdb as db
import networkx as nx
import pandas as pd

# %% carga
with open("Tablas/grafo.pkl", "rb") as f:
    G = pickle.load(f)   # cada nodo trae: sector, cargo, recibidas, hechas, centralidades
datosLimpios = pd.read_csv("Tablas/DataLimpia.csv")

# tabla con todos los datos de cada cuenta (una fila por cuenta), útil para explorar en Spyder
ads = pd.DataFrame.from_dict(dict(G.nodes(data=True)), orient="index").rename_axis("cuenta")

# %% menciones dentro y fuera de cada bloque
# Cada bloque junta las cuentas de sus políticos y las de apoyo.
# Las menciones se cuentan con su peso: si A mencionó 5 veces a B, son 5.
bloque = {
    "Oficialismo": "Oficialismo", "Oficialismo (apoyo)": "Oficialismo",
    "Oposición C": "Oposición C",
    "Oposición A": "Oposición A", "Oposición A (apoyo)": "Oposición A",
    "Oposición B": "Oposición B",
    "Medios": "Medios",
    "Otros": "Otros",
}
m = pd.DataFrame(
    [(bloque[G.nodes[a]["sector"]], bloque[G.nodes[b]["sector"]], d["weight"]) for a, b, d in G.edges(data=True)],
    columns=["desde", "hacia", "menciones"],
)

# fila = bloque que menciona, columna = bloque mencionado, valor = % de las menciones de la fila
matriz = pd.crosstab(m.desde, m.hacia, values=m.menciones, aggfunc="sum", normalize="index").fillna(0).mul(100).round(1)
print(matriz)

# resumen: de todas las menciones que hace cada bloque, qué % queda adentro y qué % va afuera
total = m.groupby("desde").menciones.sum()
adentro = m[m.desde == m.hacia].groupby("desde").menciones.sum().reindex(total.index, fill_value=0)
resumen = pd.DataFrame({"menciones": total, "% adentro": (adentro / total * 100).round(1)})
resumen["% afuera"] = 100 - resumen["% adentro"]
print(resumen)

# %% comunidades (Louvain)
# Agrupa las cuentas en "comunidades": grupos que se mencionan mucho entre sí y poco con el resto.
# La modularidad (de 0 a 1) dice qué tan marcada es esa división: más de 0,3 ya es una red con grupos claros.
# seed=42 para que con la misma data salgan siempre las mismas comunidades.
U = G.to_undirected()   # Louvain trabaja sobre grafos no dirigidos
comunidades = nx.community.louvain_communities(U, weight="weight", seed=42)
com_de = {n: i for i, c in enumerate(comunidades) for n in c}   # cuenta -> comunidad

print("Comunidades:", len(comunidades))
print("Modularidad:", round(nx.community.modularity(U, comunidades, weight="weight"), 3))

# 1. ¿En cuántas comunidades caen las cuentas de apoyo de cada espacio?
for s in ["Oficialismo (apoyo)", "Oposición A (apoyo)"]:
    cuentas = [n for n in G if G.nodes[n]["sector"] == s]
    reparto = Counter(com_de[n] for n in cuentas)
    print(s, "→", len(cuentas), "cuentas en", len(reparto), "comunidades. Las 3 mayores:", reparto.most_common(3))

print("Comunidad de oficialismo_actor_01:", com_de["oficialismo_actor_01"])

# 2. El cúmulo de fútbol/memes: la comunidad del club de fútbol
c_at = com_de["cuenta_0006"]
adentro_at = sum(d["weight"] for a, b, d in U.edges(data=True) if com_de[a] == c_at and com_de[b] == c_at)
cruce_at   = sum(d["weight"] for a, b, d in U.edges(data=True) if (com_de[a] == c_at) != (com_de[b] == c_at))
print("Cúmulo fútbol:", len(comunidades[c_at]), "cuentas | menciones adentro:", adentro_at, "| hacia afuera:", cruce_at)
print("Composición:", Counter(G.nodes[n]["sector"] for n in comunidades[c_at]))

# %% CSV de cuentas más importantes
# Resumen por cuenta: con cuántas cuentas distintas se conecta y cuántas menciones suma en total
grado = pd.DataFrame({
    "cuenta": [n for n in G.nodes],
    "conexiones": [G.degree(n) for n in G.nodes],                     # cuentas distintas
    "menciones": [G.degree(n, weight="weight") for n in G.nodes],     # total de menciones
    "sector": [G.nodes[n].get("sector", "Otros") for n in G.nodes],
})

# Cuentas sin clasificar con muchas conexiones: candidatas a revisar a mano y sumar a `clasificadas`.
importantes = db.sql("""
    WITH nombres AS (
        SELECT lower(trim(cuenta_autor)) AS cuenta, any_value(nombre_autor) AS nombre
        FROM datosLimpios
        WHERE cuenta_autor IS NOT NULL
        GROUP BY 1
    )
    SELECT g.cuenta,
           'https://x.com/' || g.cuenta AS link,
           n.nombre, g.sector, g.conexiones, g.menciones,
           '' AS sector_asignado
    FROM grado g
    LEFT JOIN nombres n USING (cuenta)
    WHERE g.conexiones >= 10          -- mínimo de conexiones
      AND g.sector = 'Otros'          -- solo las que todavía no tienen espacio asignado
    ORDER BY g.conexiones DESC, g.menciones DESC, g.cuenta   -- desempate fijo: mismo orden en cada corrida
""").df()
importantes.to_csv("Tablas/cuentas_importantes.csv", index=False)   # para clasificar de forma manual
