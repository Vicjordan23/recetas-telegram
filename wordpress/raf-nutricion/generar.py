"""Crea nutricion.json (calorías, proteína, hidratos y grasa por ración) y menu.json (recetas del menú semanal).

Uso: python generar.py CARPETA_USDA [--ver]
  CARPETA_USDA: tablas de https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip, descomprimidas.
  --ver: enseña cada receta con los gramos que ha entendido y las que se quedan fuera, para repasarlas.
Lee las recetas publicadas por wp-json (sin claves) y las de recetas_nuevas/ que aún no estén.
Regla: si un ingrediente con calorías no se entiende o no tiene cantidad, la receta se queda sin tabla.
"""
import csv
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.request

from ajustes import EXCLUIDAS, RACIONES, REESCRITAS
from alimentos import ALIMENTOS

AQUI = pathlib.Path(__file__).parent
WEB = "https://recetasdeairfryer.com"
CATEGORIAS = {220: "Desayunos y meriendas", 221: "Postres", 222: "Carne", 223: "Pescado y marisco", 224: "Verduras y vegetariano",
              225: "Aperitivos y picoteo", 226: "Panes y masas"}
NUTRIENTES = {"1008": 0, "1003": 1, "1005": 2, "1004": 3}  # kcal, proteína, hidratos, grasa
NUMERO = r"(?:\d+ 1/[234]|\d+/\d+|\d+(?:[.,]\d+)?)"
PALABRAS = {"un": 1, "una": 1, "medio": .5, "media": .5, "dos": 2, "tres": 3, "cuatro": 4}
UNIDADES = {"kg": 1000, "g": 1, "gramos": 1, "ml": 1, "litro": 1000, "litros": 1000, "l": 1000}
# Gramos de una cucharada rasa, de una taza, de un vaso y de un sobre
CUCHARADA = {"aceite": 13.5, "miel": 21, "sirope": 20, "azucar": 12.5, "harina": 9, "maicena": 8, "mantequilla": 14, "mayonesa": 14, "soja": 16,
             "tomatefrito": 16, "mermelada": 20, "tahini": 15, "cacahuete": 18, "panrallado": 8, "pasas": 10, "queso": 8, "parmesano": 6,
             "yogur": 16, "ketchup": 17, "nata": 15, "chia": 12, "harinagarb": 9, "semola": 11, "leche": 15, "avena": 8, "vino": 15,
             "tomatetrit": 16, "cacao": 6, "manteca": 13, "nuez": 8}
TAZA = {"harinamaiz": 150, "cornflakes": 30, "panrallado": 108, "pollococ": 140, "pollo": 140, "queso": 110, "mozz": 110, "col": 70, "harina": 125}
VASO = {"aceite": 115, "azucar": 110, "harina": 75}
SOBRE = {"levadura": 0, "azucar": 8}
NO_CUENTA = re.compile(r"para (servir|acompanar|decorar|mojar|espolvorear|montar|engrasar|untar el|purgar|terminar)|ingredientes al gusto|^salsa al gusto")


def texto(trozo):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", trozo))).strip()


def llano(s):
    for a, b in (("½", " 1/2"), ("¼", " 1/4"), ("¾", " 3/4"), ("–", "-"), ("—", "-"), ("−", "-"), ("’", "'")):
        s = s.replace(a, b)
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s.,;:()/%-]", " ", s)).strip()


def num(x):
    x = x.replace(",", ".")
    if " " in x:
        a, b = x.split(" ", 1)
        return num(a) + num(b)
    if "/" in x:
        a, b = x.split("/")
        return float(a) / float(b)
    return float(x)


def tabla_usda(carpeta):
    """[(kcal, proteína, hidratos, grasa) por 100 g] en el orden de ALIMENTOS."""
    carpeta = next(pathlib.Path(carpeta).rglob("food_nutrient.csv")).parent
    with open(carpeta / "food.csv", encoding="latin-1") as f:
        por_nombre = {r["description"]: r["fdc_id"] for r in csv.DictReader(f)}
    valores = {}
    with open(carpeta / "food_nutrient.csv") as f:
        for r in csv.DictReader(f):
            if r["nutrient_id"] in NUTRIENTES:
                valores.setdefault(r["fdc_id"], [0, 0, 0, 0])[NUTRIENTES[r["nutrient_id"]]] = float(r["amount"] or 0)
    tabla = []
    for clave, _, busca, _, _ in ALIMENTOS:
        if busca == "=0":
            tabla.append((0, 0, 0, 0))
        elif busca[0] == "=":
            tabla.append(tuple(map(float, busca[1:].split(","))))
        else:
            opciones = busca.split("|")
            nombre = next((o for o in opciones if o in por_nombre), None) or next(
                (min(c, key=len) for o in opciones if (c := [d for d in por_nombre if d.lower().startswith(o.lower())])), None)
            if not nombre:
                sys.exit(f"{clave}: no está en la tabla USDA «{busca}»")
            tabla.append(tuple(valores[por_nombre[nombre]]))
    return tabla


def alimento(s):
    """Posición en ALIMENTOS. Manda lo que va antes de la primera coma: en «leche, agua de azahar» los gramos son de leche."""
    for trozo in (s.split(",")[0], s):
        for i, fila in enumerate(ALIMENTOS):
            if re.search(fila[1], trozo):
                return i
    return None


def leer_linea(linea, tabla, dudas):
    """[(alimento, gramos que se comen)] de una línea de ingredientes. Lo que no se entiende va a dudas."""
    s, salida, peso = llano(linea), [], None
    s = re.sub(r"^para (la|el|las|los|rebozar|sellar|glasear|adobar)[^:]*:", "", s)
    for p in re.findall(r"\(([^)]*)\)", s):
        m = re.search(rf"({NUMERO})(?: ?- ?({NUMERO}))? ?(kg|g)\b(?!.*cada)", p)
        if m and not re.search(r"fuente|usa|receta|o \d", p):
            peso = (num(m[1]) + num(m[2] or m[1])) / 2 * UNIDADES[m[3]]
    sin_par = re.sub(r"\([^)]*\)", "", s).strip()
    if "opcional" in sin_par or re.search(r"\((opcional|solo en)", s):
        return []
    sin_par = re.sub(r"\bsin (azucar|gluten|leche|lactosa|sal|huevo)\b( ni \w+)?", "", sin_par)
    partes = re.split(rf"(?:,\s+| y | con | mas |;|: | mezclado con )\s*(?={NUMERO}\b|media |medio |un |una )", sin_par)
    for j, p in enumerate(partes):
        p = p.strip(" ,.")
        if not p or NO_CUENTA.search(p) and not re.match(rf"{NUMERO} ?(g|ml|kg|cucharadas? de aceite)\b", p):
            continue
        m = re.match(rf"({NUMERO}|un|una|media|medio)(?: ?(?:-|a|o) ?({NUMERO}))? ?(.*)$", p)
        if not m:
            i = alimento(p)
            if i is None:
                dudas.append(p)
            elif ALIMENTOS[i][0] in ("aceitesp", "aceite"):  # sin cantidad: un velo de espray o un chorrito
                salida.append((i, 5 if ALIMENTOS[i][0] == "aceitesp" else 10))
            elif tabla[i][0]:
                dudas.append(f"sin cantidad: {p}")
            continue
        q = PALABRAS.get(m[1]) or num(m[1])
        q = (q + (num(m[2]) if m[2] else q)) / 2
        resto, gramos = m[3], None
        rango = re.match(rf"(kg|g) ?- ?({NUMERO}) ?(kg|g)\b(.*)$", resto)  # «800 g-1 kg de alitas»
        medida = re.match(r"(kg|gramos|g|ml|litros?|l)\b(.*)$", resto)
        nombre = resto
        if rango:
            gramos, nombre = (q * UNIDADES[rango[1]] + num(rango[2]) * UNIDADES[rango[3]]) / 2, rango[4]
        elif medida:
            gramos, nombre = q * UNIDADES[medida[1]], medida[2]
        i = alimento(nombre)
        if i is None:
            dudas.append(p)
            continue
        clave, _, _, unidad, comestible = ALIMENTOS[i]
        if not tabla[i][0]:
            continue
        if gramos is None:
            cada = re.search(rf"\bde (?:unos )?({NUMERO})(?: ?- ?({NUMERO}))? ?(kg|g)\b", nombre)
            cuchara = re.match(r"(cucharad(?:it)?as?|tazas?|vasos?)\b", nombre)
            if cada:
                gramos = q * (num(cada[1]) + num(cada[2] or cada[1])) / 2 * UNIDADES[cada[3]]
            elif peso and j == 0 and not (cuchara and cuchara[1].startswith("cuchara")):
                gramos = peso
            elif cuchara and cuchara[1].startswith("cucharadita"):
                gramos = q * CUCHARADA.get(clave, 9) / 3
            elif cuchara and cuchara[1].startswith("cucharada"):
                gramos = q * CUCHARADA.get(clave, 12) / (2 if "de postre" in nombre else 1)
            elif cuchara and cuchara[1].startswith("taza"):
                gramos = q * TAZA.get(clave, 150)
            elif cuchara:
                gramos = q * VASO.get(clave, 150)
            elif re.match(r"(sobre|pizca|chorr|gotas|punado|manoj|nuez|ramas?|hojas)", nombre):
                gramos = q * SOBRE.get(clave, 5)
            elif unidad:
                gramos = q * unidad
            else:
                dudas.append(f"sin peso: {p}")
                continue
        salida.append((i, gramos * comestible))
    return salida


def raciones(r):
    """(cuántas, «ración» o «unidad») o None."""
    t = llano(RACIONES.get(r["slug"], r["rac"] or ""))
    m = re.search(rf"({NUMERO})(?: ?- ?({NUMERO}))?", t)
    if not m:
        return None
    personas = re.match(r"^\s*(personas?|raciones?|racion|porciones|porcion|trozos|guarniciones|de picoteo|\(.*|)\s*(de picoteo|\(.*)?$", t[m.end():])
    return (num(m[1]) + num(m[2] or m[1])) / 2, "ración" if personas else "unidad"


def corto(titulo):
    return re.sub(r"\s+(en|a la|para)\s+(la\s+)?(freidora( de aire)?|air ?fryer)\b.*$", "", titulo, flags=re.I)


def ingredientes(contenido):
    for h in re.finditer(r"<h[23][^>]*>(.*?)</h[23]>", contenido, re.S):
        t = texto(h[1]).lower()
        if "ingrediente" in t and "clave" not in t:
            resto = contenido[h.end():]
            fin = re.search(r"<h2|</section>", resto)
            seccion = resto[:fin.start()] if fin else resto[:4000]
            if "<li" in seccion:
                return [texto(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", seccion, re.S)]
    return []


def publicadas():
    pagina, total = 1, 1
    while pagina <= total:
        url = f"{WEB}/wp-json/wp/v2/posts?categories={','.join(map(str, CATEGORIAS))}&per_page=50&page={pagina}&_fields=slug,title,content,categories"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as f:
            total = int(f.headers["X-WP-TotalPages"])
            for p in json.load(f):
                c = p["content"]["rendered"]
                info = {texto(a).lower(): texto(b) for a, b in re.findall(r"<small>(.*?)</small>\s*<strong>(.*?)</strong>", c, re.S)}
                yield {"slug": p["slug"], "t": texto(p["title"]["rendered"]), "cat": next(x for x in p["categories"] if x in CATEGORIAS),
                       "rac": info.get("raciones"), "ing": ingredientes(c)}
        pagina += 1


def nuevas():
    sys.path.insert(0, str(AQUI.parent.parent / "recetas_nuevas"))
    from recetas import RECETAS
    for r in RECETAS:
        yield {"slug": r["slug"], "t": r["titulo"], "cat": r["cat"], "rac": r["rac"], "min": r["coc"][0],
               "temp": int(re.search(r"(\d{3}) °C", r["coc"][1])[1]), "ing": [texto(x) for x in r["ing"]]}


def calcular(r, tabla):
    """([kcal, proteína, hidratos, grasa, por, raciones] o None, dudas, gramos)."""
    if r["slug"] in EXCLUIDAS:
        return None, ["excluida a mano"], []
    lineas, dudas = REESCRITAS.get(r["slug"], r["ing"]), []
    if not lineas:
        return None, ["sin ingredientes"], []
    gramos = [x for linea in lineas for x in leer_linea(linea, tabla, dudas)]
    n = raciones(r)
    if not n:
        dudas.append("sin raciones")
    if dudas:
        return None, dudas, gramos
    v = [sum(tabla[i][k] * g / 100 for i, g in gramos) / n[0] for k in range(4)]
    return [round(v[0] / 5) * 5, round(v[1]), round(v[2]), round(v[3]), n[1], n[0]], [], gramos


def tiempos():
    """{slug: (título corto, minutos máximos, grados)}: los que ya lee RAF Menú de cada receta publicada."""
    with urllib.request.urlopen(urllib.request.Request(f"{WEB}/wp-json/raf-menu/v1/recetas", headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as f:
        return {r[1].strip("/"): (r[0], r[5], r[7]) for r in json.load(f)["recetas"]}


def main():
    tabla, fichas, menu = tabla_usda(sys.argv[1]), {}, []
    sabidos, vistas = tiempos(), set()
    for r in [*publicadas(), *nuevas()]:
        if r["slug"] in vistas:
            continue
        vistas.add(r["slug"])
        valor, dudas, gramos = calcular(r, tabla)
        if "--ver" in sys.argv:
            print(r["slug"], "|", valor or " ## ".join(dudas)[:200], "|", " ".join(f"{ALIMENTOS[i][0]}{g:.0f}" for i, g in gramos))
        if valor:
            fichas[r["slug"]] = valor
        # Menú semanal: platos y postres con nutrición por persona y tiempo; menos de 150 kcal es guarnición o picoteo, no una comida
        tipo = {222: "c", 223: "p", 224: "v", 221: "d"}.get(r["cat"])
        titulo, minutos, grados = sabidos.get(r["slug"]) or (corto(r["t"]), r.get("min"), r.get("temp"))
        grados = grados if (grados or 0) >= 120 else 0  # por debajo es la temperatura interna de la carne, no la de la freidora
        if tipo and minutos and valor and valor[4] == "ración" and (tipo == "d" or valor[0] >= 150):
            menu.append({"s": r["slug"], "t": titulo, "c": tipo, "m": minutos, "g": grados, "i": r["ing"], "n": valor[:4]})
    (AQUI / "nutricion.json").write_text(json.dumps(fichas, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (AQUI / "menu.json").write_text(json.dumps(menu, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(fichas)} recetas con tabla de {len(vistas)}; {len(menu)} en el menú")


if __name__ == "__main__":
    main()
