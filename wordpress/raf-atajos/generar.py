"""Crea datos.json para RAF Atajos con lo publicado en la web.

Uso: python generar.py        (lee la web por wp-json; no necesita claves)

- «modelos»: freidoras con análisis propio (ASIN => nombre, litros, tipo, slug). Salen de RAF Comparador.
- «guias»: guías cuyo primer botón de Amazon queda lejos (slug => modelos de la propia guía, en su orden).
Revisar los nombres nuevos antes de subir el plugin.
"""
import html
import json
import pathlib
import re
import urllib.request

AQUI = pathlib.Path(__file__).parent
API = "https://recetasdeairfryer.com/wp-json/wp/v2/posts?categories=31&per_page=50&page={}&_fields=slug,content"
LEJOS = 1200      # letras de texto antes del primer botón
MAXIMO = 8        # la web enseña hasta 4, primero los que tienen oferta
# Títulos que no son un producto.
NO = re.compile(r"puede interesarte|punto diferencial|antes de|la pregunta|consejo|cómo está|dato r|un modelo con|ingredientes|no me convence|lo mejor|en resumen|recursos|lo que las fichas", re.I)
# Guías que explican algo o ya tienen su propia ayuda: no llevan recuadro.
FUERA = {"que-significa-reheat-preheat-shake-freidora-de-aire", "regalar-una-freidora-de-aire", "congelados-en-freidora-de-aire",
         "papel-de-aluminio-en-la-freidora-de-aire", "accesorios-compatibles-freidora-de-aire", "moulinex-vs-ninja-freidoras-de-aire-cual-elegir",
         "lista-de-amazon-freidoras-y-accesorios", "que-freidora-de-aire-necesito", "como-elegir-una-freidora-de-aire",
         "mejor-pulverizador-aceite-freidora-de-aire", "basculas-sartenes-y-utensilios-de-cocina",
         "repuestos-cestas-rejillas-moldes-freidora-de-aire", "regalos-para-quien-ya-tiene-freidora-de-aire"}


def texto(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def leer(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        return json.load(r), int(r.headers["X-WP-TotalPages"])


def nombre(titulo):
    """«2. Ninja FlexDrawer: cajón de 6 L» => «Ninja FlexDrawer»."""
    t = re.sub(r"^\d+[.)]\s*", "", titulo)
    return re.split(r":\s", t)[0].strip(" .")


def tarjetas(c, modelos):
    h3 = [(m.start(), texto(m[1])) for m in re.finditer(r"<h3[^>]*>(.*?)</h3>", c, re.S)]
    salida, vistos = [], set()
    for i, (p, t) in enumerate(h3):
        fin = h3[i + 1][0] if i + 1 < len(h3) else len(c)
        m = re.search(r'<a [^>]*class="raf-amazon-btn"[^>]*amazon\.es/dp/([A-Z0-9]{10})[^>]*>(.*?)</a>', c[p:fin], re.S)
        # «Ver alternativa disponible» lleva a otro producto distinto del título.
        if not m or m[1] in vistos or "alternativa" in texto(m[2]).lower():
            continue
        if NO.search(t):
            if m[1] not in modelos:
                continue
            t = modelos[m[1]][0]
        vistos.add(m[1])
        salida.append([m[1], nombre(t)])
    return salida[:MAXIMO]


def main():
    lista = json.loads((AQUI.parent / "raf-comparador" / "modelos.json").read_text(encoding="utf-8"))
    modelos = {}
    for x in lista:
        if x["a"] and x["l"]:
            modelos.setdefault(x["a"], [x["n"], x["l"], x["t"], x["s"]])
    guias, pagina, total = {}, 1, 1
    while pagina <= total:
        posts, total = leer(API.format(pagina))
        for x in posts:
            c = x["content"]["rendered"]
            primero = re.search(r"amazon\.es/(?:dp|gp)/", c)
            if x["slug"] in FUERA or not primero or len(texto(c[:primero.start()])) < LEJOS:
                continue
            t = tarjetas(c, modelos)
            if len(t) >= 2:
                guias[x["slug"]] = t
        pagina += 1
    # «nombres»: productos sin análisis propio (ASIN => nombre corto del botón). Los hizo Muse (buzón #30); aquí se conservan.
    viejos = json.loads((AQUI / "datos.json").read_text(encoding="utf-8")).get("nombres", {})
    datos = {"modelos": dict(sorted(modelos.items())), "guias": dict(sorted(guias.items())),
             "nombres": {a: n for a, n in viejos.items() if a not in modelos}}
    (AQUI / "datos.json").write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(modelos), "modelos;", len(guias), "guías")


if __name__ == "__main__":
    main()
