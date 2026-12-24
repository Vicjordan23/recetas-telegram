"""Crea modelos.json para RAF Comparador con las fichas de los análisis publicados.

Uso: python generar.py            (lee la web por wp-json; no necesita claves)
Regla: un dato que la ficha no da, o que da de dos maneras distintas, queda vacío y la web pone «Sin confirmar».
"""
import collections
import html
import json
import pathlib
import re
import urllib.request

AQUI = pathlib.Path(__file__).parent
API = "https://recetasdeairfryer.com/wp-json/wp/v2/posts?categories=40&per_page=100&page={}&_fields=slug,title,content"
COCINA = "https://recetasdeairfryer.com/wp-content/plugins/raf-cocina/modelos.json"  # slug, nombre, litros y tipo ya revisados
# Análisis que RAF Cocina no tiene: nombre, litros y tipo leídos de su ficha.
EXTRA = {
    "jocca-freidora-de-aire-de-cristal-6l-4l-review": ("JOCCA de cristal 6 L + 4 L", 6, "una"),
    "ninja-crispi-dualzone-review": ("Ninja CRISPi DualZone", 7.6, "doble"),
    "russell-hobbs-satisfry-5-5l-review": ("Russell Hobbs SatisFry 5,5 L", 5.5, "una"),
}
DUDA = re.compile(r"no const|no coincid|no es coherente|contradic|otra línea|otro apartado|la tabla (de la ficha )?(da|dice|indica|habla)|indica \d|mezcla", re.I)


def leer(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(pedido, timeout=60))


def texto(trozo):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", trozo))).strip()


def num(s):
    return float(s.replace(",", "."))


def filas(contenido):
    datos = {}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", contenido, re.S):
        c = [texto(x) for x in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)]
        if len(c) == 2:
            datos.setdefault(c[0].lower(), c[1])
    # Lo que la tabla no trae a veces está en los recuadros de la cabecera.
    for clave, valor in re.findall(r"<small>(.*?)</small>\s*<strong>(.*?)</strong>", contenido, re.S):
        datos.setdefault(texto(clave).lower(), texto(valor))
    return datos


def primero(d, claves, saca):
    """El primer dato claro entre varias filas de la ficha."""
    return next((v for k in claves if k in d and (v := saca(d[k])) is not None), None)


def vatios(t):
    v = {int(x.replace(".", "")) for x in re.findall(r"(\d[\d.]{2,5})\s*W\b", t)}
    return v.pop() if len(v) == 1 and not DUDA.search(t) else None


def grados(t):
    if DUDA.search(t):
        return None
    t = t.replace("º", "°")
    pares = set(re.findall(r"(?<!,)\b(\d{2,3})\s*(?:°C\s*)?(?:a|-|–|hasta|y)\s*(\d{2,3})\s*°C", t))
    if len(pares) == 1:
        return "De {} a {} °C".format(*pares.pop())
    uno = set(re.findall(r"hasta (?:los )?(\d{3})\s*°C", t, re.I))
    return f"Hasta {uno.pop()} °C" if len(uno) == 1 and not pares else None


def medidas(t):
    """[fondo, ancho, alto] en cm si la ficha dice cuál es cada uno; si no, las tres cifras tal cual, como texto."""
    if DUDA.search(t) or re.search(r"distint", t, re.I):
        return None
    f = 0.1 if re.search(r"\d\s*mm\b", t) else 1
    suelto = [re.search(r"([\d,]+)\s*(?:cm )?(?:de |\()(?:%s)" % p, t, re.I) for p in ("fondo|prof", "ancho|anchura", "alto|altura")]
    if all(suelto):
        return [round(num(x[1]) * f, 1) for x in suelto]
    tres = re.search(r"([\d,.]+)\s*[x×]\s*([\d,.]+)\s*[x×]\s*([\d,.]+)", t)
    if not tres:
        return None
    a, b, c = (round(num(x) * f, 1) for x in tres.groups())
    orden = re.search(r"\((fondo|prof\w*|ancho)\s*[x×]\s*(fondo|prof\w*|ancho)\s*[x×]\s*alt", t, re.I)
    if orden:
        return [b, a, c] if orden[1].lower() == "ancho" else [a, b, c]
    return " × ".join(f"{x:g}".replace(".", ",") for x in (a, b, c)) + " cm"


def programas(t):
    n = re.match(r"(\d{1,2})\b(?!\s*(en|x|×|°|min|W))", t)
    return int(n[1]) if n and not DUDA.search(t) else None


def lavavajillas(d):
    t = " ; ".join(d[k] for k in ("lavavajillas", "apta para lavavajillas", "limpieza") if k in d)
    t = "; ".join(x for x in re.split(r"\s*;\s*", t) if not re.match(r"no consta", x, re.I))
    if not t or re.search(r"contradic|consulta", t, re.I):
        return None
    no = re.search(r"(^|; )no\b|no (es )?apt", t, re.I)
    si = re.search(r"(^|; )sí\b|(?<!no )\bapt[oa]s?\b", t, re.I)
    if no and si and not re.search(r"no (es )?apt", t, re.I):
        return None
    return "No" if no else ("Sí" if si else None)


def main():
    cocina = {m[0]: m for m in leer(COCINA)}
    entradas = [p for n in range(1, 5) for p in leer(API.format(n))]
    # Un análisis juntado con otro cuenta como el que se queda.
    juntar = dict(re.findall(r"^\t\t'([a-z0-9-]+)'\s*=> array\( '([a-z0-9-]+)'", (AQUI.parent / "raf-juntar/raf-juntar.php").read_text("utf8"), re.M))
    for viejo, nuevo in juntar.items():
        if viejo in cocina:
            cocina.setdefault(nuevo, cocina[viejo])
    cocina.update({slug: (slug, *m) for slug, m in EXTRA.items()})
    salida = []
    for p in entradas:
        if p["slug"] not in cocina or p["slug"] in juntar:
            continue
        c = p["content"]["rendered"]
        d = filas(c)
        titulo = texto(p["title"]["rendered"])
        _, nombre, litros, tipo = cocina[p["slug"]]
        asins = list(dict.fromkeys(re.findall(r'class="raf-amazon-btn"[^>]*?/dp/([A-Z0-9]{10})', c)))
        medida = primero(d, ("medidas", "dimensiones", "medidas y peso", "peso y medidas"), medidas)
        kilos = {x for k in ("peso", "medidas y peso", "peso y medidas") if k in d and not DUDA.search(d[k]) for x in re.findall(r"([\d,.]+)\s*kg", d[k]) if num(x) >= 2}
        todo = titulo + " " + " ".join(f"{k} {v}" for k, v in d.items())
        salida.append({
            "s": p["slug"], "n": nombre, "l": litros, "t": tipo,
            "a": asins[0] if len(asins) == 1 else None,
            "w": primero(d, ("potencia",), vatios), "g": primero(d, ("temperatura", "temperaturas", "temperatura y tiempo"), grados),
            "p": primero(d, ("programas", "menús", "modos", "funciones"), programas),
            "m": medida, "k": num(kilos.pop()) if len(kilos) == 1 else None,
            "v": lavavajillas(d),
            "c": "Sí" if "ventana" in d and not re.match(r"no\b", d["ventana"], re.I) or re.search(r"\bcon ventana", titulo, re.I) else None,
            "d": "Sí" if re.search(r"doble resistencia|dos resistencias|resistencia superior e inferior|doble calor", todo, re.I) and not re.search(r"sin doble resistencia", todo, re.I) else None,
        })
    # Una ficha de Amazon que sale en dos análisis no dice cuál de los dos es: sin botón de Amazon.
    fichas = collections.Counter(m["a"] for m in salida)
    for m in salida:
        if fichas[m["a"]] > 1:
            m["a"] = None
    # Dos modelos con el mismo nombre se distinguen por litros y, si aún coinciden, por ventana, formato o referencia.
    tipos = {"una": "una cesta", "doble": "dos cajones", "flex": "cesta con divisor", "horno": "horno"}
    for paso in (lambda m: f"{m['l']:g} L".replace(".", ","), lambda m: "con ventana" if m["c"] else tipos[m["t"]], lambda m: m["a"] or m["s"]):
        veces = collections.Counter(m["n"] for m in salida)
        for m in salida:
            if veces[m["n"]] > 1:
                m["n"] += " " + paso(m)
    salida.sort(key=lambda m: m["n"].lower())
    (AQUI / "modelos.json").write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")), "utf8")
    print(len(salida), "modelos;", {k: sum(m[k] is not None for m in salida) for k in "awgpmkvcd"})


if __name__ == "__main__":
    main()
