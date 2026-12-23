"""Destacados de la semana para el mensaje fijado: la mayor rebaja de hoy de cada tipo de producto."""
import json
import urllib.request

import publicar_ofertas as po


def elegir():
    with urllib.request.urlopen(po.DATOS, timeout=30) as r:
        productos = json.load(r)["productos"]
    elegidos = []
    for tipo in ("freidora", "doble", "accesorio", "horno", "accesorio"):
        libres = [p for p in productos if p["c"] == tipo and 10 <= p["d"] <= 70 and p not in elegidos]
        if libres:
            elegidos.append(max(libres, key=lambda p: p["d"]))
    return [(p["t"], f"https://www.amazon.es/dp/{p['a']}?tag={po.TAG}") for p in elegidos]
