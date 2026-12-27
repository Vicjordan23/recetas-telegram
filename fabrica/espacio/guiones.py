"""Lo que cambia cada día: qué guion, qué plaza, qué luz, qué sorpresa hay en la calle, qué gente y qué música.

Todo sale de la fecha y de la marca (sin azar), así que el mismo día se obtiene siempre el mismo vídeo y las cuatro marcas nunca coinciden.
Los ciclos tienen largos distintos (3, 5, 9, 8, 5, 4…) para que la combinación completa tarde años en repetirse."""
import datetime

MARCAS = ("chollesla", "recetas", "voltio", "brico")
LUGARES = ("mayor", "sol", "santaana")
AMBIENTES = ("dia", "noche", "tarde", "dia", "lluvia", "tarde", "noche")
AMBIENTES_INVIERNO = ("noche", "nieve", "dia", "tarde", "nieve", "noche", "lluvia")
GAGS = ("astronauta", "oso", "salchichas", "platillo", "abuela", "globos", "patinete", "palomas", "perro")

# Repetir los textos de un día que funcionó, con la plaza que toque: el 26/12 (Plaza Mayor, «¿Dónde caeremos?») tuvo 3.241 vistas en TikTok
REPITE = {("chollesla", "2026-12-30"): "2026-12-26"}


def del_dia(clave, marca, fecha):
    """-> guion (rótulo, viaje, tienda y cierre) y escena para esa marca y esa fecha."""
    n, k = fecha.toordinal() + 1, MARCAS.index(clave)
    navidad = (fecha.month, fecha.day) >= (12, 1) or (fecha.month, fecha.day) <= (1, 6)
    invierno = navidad or fecha.month in (1, 2)
    toca = lambda lista, salto: lista[(n + k * salto) % len(lista)]
    viaje = toca(marca["viajes"], 1)
    guion = {"rotulo": viaje["rotulo"], "viaje": viaje["texto"], "tienda": toca(marca["tiendas"], 1), "cierre": toca(marca["cierres"], 1)}
    if (clave, fecha.isoformat()) in REPITE:
        guion = del_dia(clave, marca, datetime.date.fromisoformat(REPITE[clave, fecha.isoformat()]))[0]
    escena = {"lugar": toca(LUGARES, 1), "ambiente": toca(AMBIENTES_INVIERNO if invierno else AMBIENTES, 2), "gag": toca(GAGS, 2),
              "navidad": navidad, "semilla": (n * 7 + k * 31) % 997, "musica": (n // 2 + k) % 3}
    return guion, escena


if __name__ == "__main__":  # python guiones.py [marca] -> lo que saldrá los próximos 14 días
    import json
    import sys
    from pathlib import Path
    datos = json.loads((Path(__file__).resolve().parent / "marcas.json").read_text(encoding="utf-8"))
    for d in range(14):
        f = datetime.date.today() + datetime.timedelta(days=d)
        for m in sys.argv[1:] or MARCAS:
            g, e = del_dia(m, datos[m], f)
            print(f, m, e["lugar"], e["ambiente"], e["gag"], "|", g["rotulo"][0], "|", g["viaje"][:60])
