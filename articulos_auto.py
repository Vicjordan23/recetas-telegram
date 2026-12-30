#!/usr/bin/env python3
"""Convierte las propuestas de «Qué crear ahora» del panel de recetasdeairfryer.com en entradas (hasta 5 al día).

16/12/2026 (Vic): todo automático por GitHub, sin tareas en el PC. Lo lanza el workflow «Artículos automáticos»
una vez al día y escribe como mucho UNA entrada:

- Propuestas: https://recetasdeairfryer.com/wp-json/raf2/v1/cola (las calcula el plugin RAF Chollo con los clics
  a Amazon de 7 días; lo ya escrito no sale).
- Datos: fichas oficiales de Amazon (fichas_video.json de tesla-telegram, que ya incluye los productos pulsados
  en la web) y ofertas_recetas.json. Nada más: sin precios, sin números que no salgan de la ficha, sin «lo hemos probado».
- Solo compara productos del mismo tipo (freidoras con freidoras, moldes con moldes...). Lo que no tiene sentido,
  o ya tiene artículo, se apunta en articulos_auto.json y no se vuelve a intentar.
- 17/12 (Vic: «los que sean necesarios, máximo 5»): hasta MAXIMO (5) al día. Cuando la cola de clics se acaba,
  propuestas propias con los productos de ofertas_recetas.json: comparativas de dos modelos de la misma marca, tipo y
  capacidad parecida que ninguna entrada compara, y análisis de freidoras y hornos sin análisis. Solo si hay ficha
  completa; las que faltan se piden en fichas_quiero.txt (las baja fichas_video.py de tesla-telegram al día siguiente).
- 22/12/2026: el máximo de 5 es por día, no por ejecución (hay dos al día). Los días buenos se guardan artículos ya
  comprobados en articulos_reserva.json (RESERVA) y sale uno el día que no se ha podido publicar ninguno.
- Redacta Gemini (GEMINI_API_KEY, gratis, las claves de los vídeos; reparto y reintentos en gemini_texto.py); Claude solo si existe ANTHROPIC_API_KEY. Publica por la API de WordPress con
  una contraseña de aplicación (WP_USUARIO y WP_CLAVE_APP). ESTADO=draft deja la entrada en borrador.

Uso: python3 articulos_auto.py [--prueba | --comprobar]   (--prueba: no publica, guarda el HTML en /tmp/articulo.html;
--comprobar: solo prueba las claves de WordPress y Gemini)
"""
import base64
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import gemini_texto

AQUI = Path(__file__).resolve().parent
WEB = "https://recetasdeairfryer.com"
RAW = "https://raw.githubusercontent.com/Vicjordan23/tesla-telegram/main/"
ESTADO_ARCHIVO = AQUI / "articulos_auto.json"
TAG = "freidoras002-21"  # etiqueta de la web (la de Telegram es otra)
CAT_GUIAS, CAT_REVIEWS = 31, 40
PRUEBA = "--prueba" in sys.argv
MAXIMO = 1 if PRUEBA else int(os.environ.get("MAXIMO") or 5)
RESERVADAS = AQUI / "articulos_reserva.json"
RESERVA, ANTES = 3, 2  # artículos guardados para un mal día; se empiezan a guardar cuando ese día ya han salido 2
PLAZO = time.monotonic() + 25 * 60  # hasta cuándo se insiste con Gemini en esta ejecución
QUIERO = AQUI / "fichas_quiero.txt"
CATS_PROPIAS = ("freidora", "doble", "horno")  # categorías de ofertas_recetas.json con temas propios
HOY = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

# Tipo de producto por su título: solo se comparan los del mismo tipo (freidoras con freidoras, moldes con moldes...).
TIPOS = [
    ("moldes", r"molde|papel|bandeja desechable|forro|liner"),
    ("utensilios", r"pinzas?|esp[aá]tula|utensilio|cubiertos|cepillo|guantes?"),
    ("kits", r"brochet|grill|rejilla|\bkit\b|accesorios?\b|accessor"),
    ("aceite", r"pulverizador|dispensador|spray|aceitera"),
    ("termometros", r"term[oó]metro"),
    ("libros", r"libro|recetario"),
    ("hornos", r"\bhorno|microondas"),
    ("ollas", r"\bolla"),
]


def tipo_de(titulo):
    t = titulo.lower()
    cabeza = " ".join(re.split(r"[\s,|–-]+", t)[:4])  # las primeras palabras dicen qué es («Molde Silicona Freidora...»)
    for nombre, patron in TIPOS:
        if re.search(patron, cabeza):
            return nombre
    f = re.search(r"freidora|air ?fryer|airfryer", t[:90])
    if f:  # lo que va antes de «freidora» manda: «Molde ... Freidora» es un molde; «COSORI Freidora ... + Accesorio» es una freidora
        for nombre, patron in TIPOS:
            if re.search(patron, t[:f.start()]):
                return nombre
        return "freidoras"
    for nombre, patron in TIPOS:
        if re.search(patron, t[:60]):
            return nombre
    return "otro"


def bajar(url, cabeceras=None, datos=None, metodo=None):
    req = urllib.request.Request(url, data=datos, method=metodo,
                                 headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0",
                                          **(cabeceras or {})})
    for intento in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise
        except OSError as err:  # 22/12: un corte de red de unos segundos dejaba el día sin artículos
            # solo se repite lo que no escribe nada: repetir un POST podría publicar dos veces
            if intento == 3 or datos is not None:
                raise
            print(f"Sin red ({err}); se reintenta")
            time.sleep(10 * (intento + 1))


def json_de(url, **kw):
    return json.loads(bajar(url, **kw))


def auth():
    usuario, clave = os.environ.get("WP_USUARIO", ""), os.environ.get("WP_CLAVE_APP", "").replace(" ", "")
    if not usuario or not clave:
        sys.exit("Faltan los secretos WP_USUARIO y WP_CLAVE_APP (contraseña de aplicación de WordPress).")
    return {"Authorization": "Basic " + base64.b64encode(f"{usuario}:{clave}".encode()).decode()}


def posts_con(asin, categoria=None):
    q = {"search": asin, "per_page": 20, "_fields": "id,link,title,categories", "status": "publish"}
    if categoria:
        q["categories"] = categoria
    try:
        return json_de(f"{WEB}/wp-json/wp/v2/posts?" + urllib.parse.urlencode(q))
    except Exception as e:
        print(f"búsqueda de {asin}: {type(e).__name__}")
        return []


def elegir(cola, fichas, ofertas, estado, saltar=()):
    """(propuesta, tipo, productos) de la primera que se puede escribir; las absurdas se apuntan como descartadas."""
    for p in cola:
        asins = [a for a in p.get("asin", "").split(",") if re.fullmatch(r"[A-Z0-9]{10}", a)]
        clave = "|".join(sorted(asins))
        if not asins or clave in estado["descartadas"] or clave in estado["hechas"] or clave in saltar:
            continue
        productos = []
        for a in asins:
            f = fichas.get(a)
            if not f:
                continue
            o = ofertas.get(a, {})
            productos.append({"asin": a, "titulo": f["titulo"] or o.get("t", ""), "puntos": f["puntos"],
                              "tipo": tipo_de(f["titulo"] or o.get("t", ""))})
        if p["que"] != "Comparativa":
            if not productos:
                continue
            if posts_con(asins[0], CAT_REVIEWS):
                estado["descartadas"][clave] = {"fecha": HOY, "motivo": "Ya tiene análisis publicado."}
                continue
            return p, clave, "analisis", productos[:1]
        grupos = {}
        for x in productos:
            grupos.setdefault(x["tipo"], []).append(x)
        grupo = max(grupos.values(), key=len, default=[])
        if len(grupo) < 2 or grupo[0]["tipo"] in ("otro", "libros"):
            estado["descartadas"][clave] = {"fecha": HOY, "motivo": "Productos de tipos distintos: no tiene sentido compararlos."}
            print(f"Descartada {p['nombre'][:90]}: tipos {sorted(grupos)}")
            continue
        grupo = grupo[:4]
        # ya hay una entrada que habla de 2 o más de estos productos
        ids = {}
        for x in grupo:
            for post in posts_con(x["asin"]):
                ids.setdefault(post["id"], set()).add(x["asin"])
        if any(len(v) >= 2 for v in ids.values()):
            estado["descartadas"][clave] = {"fecha": HOY, "motivo": "Ya hay una entrada que los compara."}
            continue
        return p, clave, "comparativa", grupo
    return None, None, None, None


def marca(t):
    w = re.sub(r"[^\w\s-]", " ", t).lower().split()
    return w[1] if len(w) > 1 and w[0] in ("m", "freidora", "horno", "air", "de") else (w[0] if w else "")


def litros(t):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:l\b|litros)", t, re.I)
    return float(m.group(1).replace(",", ".")) if m else None


def clon(a, b):
    """Mismo producto en otro color o versión (títulos casi iguales)."""
    ca, cb = codigo_modelo(a), codigo_modelo(b)
    if ca and cb and ca[:6] == cb[:6]:  # MAF671B0 y MAF671C0: el mismo modelo en otro color
        return True
    x, y = ({w for w in re.sub(r"[^\w]", " ", t[:80].lower()).split() if len(w) > 2} for t in (a, b))
    return len(x & y) / (len(x | y) or 1) >= 0.6


def codigo_modelo(t):
    """Referencia del modelo en el título (JEFR1229, NV7B5750TDK...), para encontrar análisis con otro ASIN."""
    m = re.search(r"\b(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*[A-Z])[A-Z0-9-]{5,}\b", t)
    return m.group(0) if m else None


def revisar(productos, estado, limite=60):
    """Qué entradas mencionan cada producto y si ya tiene análisis (se guarda 30 días en el estado)."""
    rev, hechas = estado.setdefault("revisados", {}), 0
    for p in productos:
        r = rev.get(p["a"])
        if r and (datetime.fromisoformat(HOY) - datetime.fromisoformat(r["fecha"])).days < 30:
            continue
        if hechas >= limite:
            break
        posts = posts_con(p["a"])
        review = any(CAT_REVIEWS in x["categories"] for x in posts)
        cod, l = codigo_modelo(p["t"]), litros(p["t"])
        if not review and cod:
            review = bool(posts_con(cod, CAT_REVIEWS))
        if not review and l:  # análisis del mismo modelo con otro ASIN: «Cosori ... 5,7 L»
            num = f"{l:g}".replace(".", ",")
            review = any(marca(p["t"]) in x["title"]["rendered"].lower() and re.search(rf"\b{re.escape(num)}\s*l", x["title"]["rendered"].lower().replace(".", ","))
                         for x in posts_con(f"{marca(p['t'])} {num}", CAT_REVIEWS))
        rev[p["a"]] = {"fecha": HOY, "review": review, "posts": [x["id"] for x in posts]}
        hechas += 1


def propuestas_propias(ofertas, fichas, estado):
    """(propuestas, quiero): temas propios cuando la cola se acaba, y productos de los que falta la ficha completa."""
    # solo freidoras de aire y hornos con air fry (ofertas_recetas.json mete también freidoras de aceite, cazos...)
    productos = sorted((p for p in ofertas.values() if p.get("c") in CATS_PROPIAS and re.search(r"\baire\b|air ?fry", p["t"], re.I)
                        and not re.search(r"freidora (de aceite|el[eé]ctrica, \d)|zona fr[ií]a", p["t"], re.I)), key=lambda p: -p.get("p", 0))
    revisar(productos, estado)
    rev = estado["revisados"]
    frecuencia = {}
    for r in rev.values():
        for i in r["posts"]:
            frecuencia[i] = frecuencia.get(i, 0) + 1
    completa = lambda a: len((fichas.get(a) or {}).get("puntos") or []) >= 5
    comparativas, analisis, usados = [], [], set()
    grupos = {}
    for p in productos:
        grupos.setdefault((p["c"], marca(p["t"])), []).append(p)
    for lista in grupos.values():
        for i, a in enumerate(lista):
            for b in lista[i + 1:]:
                if a["a"] in usados or b["a"] in usados or a["a"] not in rev or b["a"] not in rev or clon(a["t"], b["t"]):
                    continue
                la, lb = litros(a["t"]), litros(b["t"])
                if la is None or lb is None or abs(la - lb) > 1.5 or max(a["p"], b["p"]) > 1.8 * min(a["p"], b["p"]):
                    continue
                # ya hay una entrada (que no sea un listado grande) que habla de los dos
                if {x for x in set(rev[a["a"]]["posts"]) & set(rev[b["a"]]["posts"]) if frecuencia[x] <= 6}:
                    continue
                usados |= {a["a"], b["a"]}
                comparativas.append({"que": "Comparativa", "asin": f"{a['a']},{b['a']}", "nombre": f"{a['t'][:70]} · {b['t'][:70]}", "propia": True})
    for p in productos:
        if p["a"] in rev and not rev[p["a"]]["review"] and p["a"] not in usados:
            analisis.append({"que": "Análisis", "asin": p["a"], "nombre": p["t"][:140], "propia": True})
    todas = comparativas + analisis
    listas = [x for x in todas if all(completa(a) for a in x["asin"].split(","))]
    quiero = list(dict.fromkeys(a for x in todas for a in x["asin"].split(",") if not completa(a)))[:20]
    return listas, quiero


ESQUEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["publicar", "motivo", "asins", "titulo", "slug", "subtitulo", "extracto", "respuesta_rapida", "intro",
                 "destacados", "filas", "productos", "que_mirar", "faq"],
    "properties": {
        "publicar": {"type": "boolean"}, "motivo": {"type": "string"},
        "asins": {"type": "array", "items": {"type": "string"}},
        "titulo": {"type": "string"}, "slug": {"type": "string"}, "subtitulo": {"type": "string"},
        "extracto": {"type": "string"}, "respuesta_rapida": {"type": "string"}, "intro": {"type": "string"},
        "destacados": {"type": "array", "items": {"type": "string"}},
        "filas": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}},
        "productos": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["asin", "nombre", "para_quien", "a_favor", "a_tener_en_cuenta"],
            "properties": {"asin": {"type": "string"}, "nombre": {"type": "string"}, "para_quien": {"type": "string"},
                           "a_favor": {"type": "array", "items": {"type": "string"}},
                           "a_tener_en_cuenta": {"type": "array", "items": {"type": "string"}}}}},
        "que_mirar": {"type": "array", "items": {"type": "string"}},
        "faq": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["pregunta", "respuesta"],
            "properties": {"pregunta": {"type": "string"}, "respuesta": {"type": "string"}}}},
    },
}


def fuente_de(productos):
    return "\n\n".join(f"ASIN: {p['asin']}\nTÍTULO: {p['titulo']}\nCARACTERÍSTICAS QUE DECLARA EL VENDEDOR:\n"
                       + "\n".join(f"- {x}" for x in p["puntos"]) for p in productos)


def pedido(tipo, fuente):
    que = "una COMPARATIVA entre estos productos" if tipo == "comparativa" else "un ANÁLISIS de este producto"
    return f"""Eres el editor de recetasdeairfryer.com (blog «Hogar Inteligente» de freidoras de aire, con enlaces de afiliado de Amazon.es).
Escribe {que} en español de España, cercano y útil, frases cortas, para ayudar a decidir, no para convencer de comprar.

Reglas que no se pueden saltar:
- Usa SOLO lo que dicen las fichas de abajo. Lo que no consta se escribe «no consta». No inventes medidas, potencias ni compatibilidades.
- No digas que lo has probado, no pongas puntuaciones ni un ganador absoluto: di para quién encaja cada uno.
- Sin precios, sin «€», sin enlaces y sin ofertas: el botón a Amazon lo pone la plantilla.
- No escribas ningún número que no aparezca tal cual en las fichas.
- Si los productos no resuelven la misma necesidad y compararlos no ayuda al lector, devuelve publicar=false con el motivo y deja lo demás vacío.
- asins: {"los productos que de verdad se comparan (2 a 4)" if tipo == "comparativa" else "solo el ASIN del producto"}.
- titulo: máximo 60 caracteres, con la palabra clave al principio ({"«X o Y: ...»" if tipo == "comparativa" else "«Marca modelo: análisis según su ficha»"}).
- slug: minúsculas con guiones, sin año ni ASIN{", termina en «-cual-elegir»" if tipo == "comparativa" else ", termina en «-review»"}.
- subtitulo: una frase que resume la diferencia. extracto: 120-155 caracteres para Google.
- respuesta_rapida: 1 o 2 frases con la respuesta directa. intro: 1 párrafo corto que diga que no los hemos probado y que todo sale de las fichas.
- destacados: 3 o 4 frases de 2 a 5 palabras para las píldoras (sin emojis).
- filas: 4 a 6 filas [característica, valor de cada producto en el orden de asins].
- productos: uno por ASIN, en el mismo orden que asins, con las claves asin, nombre, para_quien, a_favor y a_tener_en_cuenta: nombre corto (marca + modelo + capacidad si consta), para_quien (2 frases),
  a_favor (3 puntos) y a_tener_en_cuenta (2 puntos, honestos).
- que_mirar: 3 o 4 consejos concretos antes de elegir. faq: 2 o 3 preguntas reales con respuesta corta.

FICHAS:
{fuente}"""


def con_claude(texto):
    import anthropic
    r = anthropic.Anthropic().messages.create(
        model="claude-opus-5-5", max_tokens=16000,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": ESQUEMA}},
        messages=[{"role": "user", "content": texto}])
    if r.stop_reason == "refusal":
        raise RuntimeError("Claude no ha querido redactarlo")
    return json.loads(next(b.text for b in r.content if b.type == "text"))


def con_gemini(texto):
    for _, d in gemini_texto.respuestas(texto + "\n\nDevuelve solo JSON con las claves: " + ", ".join(ESQUEMA["required"]),
                                        articulos=True, hasta=PLAZO, limite=240):
        return d
    raise SinCuota("Gemini no ha respondido con ninguna clave ni modelo (cuota agotada o saturado).")


class SinCuota(RuntimeError):
    pass


def redactar(texto):
    """Gemini (gratis, las claves de los vídeos) por defecto; Claude solo si existe ANTHROPIC_API_KEY."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        a = con_claude(texto)
    elif os.environ.get("GEMINI_API_KEY"):
        a = con_gemini(texto)
    else:
        sys.exit("Falta el secreto GEMINI_API_KEY.")
    # Gemini no garantiza el esquema: lo que falte, vacío (y validar() lo rechaza si hace falta)
    vacio = {"boolean": False, "string": "", "array": []}
    a = {k: a.get(k, vacio[ESQUEMA["properties"][k]["type"]]) for k in ESQUEMA["required"]}
    a["productos"] = [{k: p.get(k, [] if k.startswith("a_") else "") for k in ("asin", "nombre", "para_quien", "a_favor", "a_tener_en_cuenta")}
                      for p in a["productos"] if isinstance(p, dict)]
    # 22/12: casi siempre faltaba el asin y se gastaba otra petición en repetir el artículo entero; van en el orden de asins
    if len(a["productos"]) == len(a["asins"]) and not any(p["asin"] for p in a["productos"]):
        for p, x in zip(a["productos"], a["asins"]):
            p["asin"] = x
    a["faq"] = [q for q in a["faq"] if isinstance(q, dict) and q.get("pregunta") and q.get("respuesta")]
    return a


NUMERO = re.compile(r"\d+(?:[.,]\d+)?")
PROHIBIDO = [
    (re.compile(r"€|\beuros?\b", re.I), "sin precios"),
    (re.compile(r"(?<!no )(?<!no lo )(?<!no la )(?<!no los )(?<!no las )\b(hemos probado|hemos usado|probamos|nuestra prueba|en nuestras pruebas)\b", re.I), "no hemos probado nada"),
    (re.compile(r"/\s*10\b|\bestrellas\b|\bpuntuaci[oó]n\b", re.I), "sin puntuaciones"),
    (re.compile(r"https?://|www\.", re.I), "sin enlaces en el texto"),
    (re.compile(r"\b(oferta|chollo|descuento|rebaja)", re.I), "sin ofertas (cambian a diario)"),
]


def textos(a):
    yield from (a["titulo"], a["subtitulo"], a["extracto"], a["respuesta_rapida"], a["intro"], *a["destacados"], *a["que_mirar"])
    for f in a["filas"]:
        yield from f
    for p in a["productos"]:
        yield from (p["nombre"], p["para_quien"], *p["a_favor"], *p["a_tener_en_cuenta"])
    for q in a["faq"]:
        yield from (q["pregunta"], q["respuesta"])


def validar(a, productos, fuente, slugs_usados):
    errores, asins = [], [p["asin"] for p in productos]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a["slug"]) or len(a["slug"]) > 80:
        errores.append(f"slug no válido: {a['slug']}")
    if a["slug"] in slugs_usados:
        errores.append(f"ya existe una entrada con el slug {a['slug']}")
    if not a["asins"] or any(x not in asins for x in a["asins"]) or len(set(a["asins"])) != len(a["asins"]):
        errores.append("asins fuera de la propuesta o repetidos")
    if len(asins) > 1 and len(a["asins"]) < 2:
        errores.append("una comparativa necesita al menos 2 productos")
    if [p["asin"] for p in a["productos"]] != a["asins"]:
        errores.append("productos debe tener uno por ASIN, en el mismo orden que asins")
    if not 3 <= len(a["filas"]) <= 7 or any(len(f) != len(a["asins"]) + 1 for f in a["filas"]):
        errores.append("tabla mal formada: 4 a 6 filas de [característica, un valor por producto]")
    if len(a["titulo"]) > 70:
        errores.append("título de más de 70 caracteres")
    if not 90 <= len(a["extracto"]) <= 170:
        errores.append("extracto fuera de 120-155 caracteres")
    if len(a["que_mirar"]) < 3 or not 1 <= len(a["faq"]) <= 4:
        errores.append("faltan consejos o preguntas")
    conocidos = set(NUMERO.findall(fuente))
    for t in textos(a):
        for patron, motivo in PROHIBIDO:
            if patron.search(t):
                errores.append(f"{motivo}: «{t[:80]}»")
        for n in NUMERO.findall(t):
            if n not in conocidos:
                errores.append(f"el número {n} no sale de las fichas: «{t[:80]}»")
    return list(dict.fromkeys(errores))


def e(t):
    return html.escape(t, quote=True)


# Las normas de Amazon no dejan guardar sus fotos: los artículos llevan fotos propias (id en la biblioteca, archivo) y
# data-raf-foto="ASIN", con el que el plugin RAF Fotos pone al mostrar la página la foto del día de la API.
FOTO_IA = "2026/12/media-generation-foto-hiperrealista-para-la-ima-0-"
PROPIAS = {"una": (15032, FOTO_IA + "488b5d68-9e52-4045-9425-741bd40549dc-1024x768.webp"),
           "doble": (15029, FOTO_IA + "74dc0199-f753-468d-92f6-94770f6302f8-1024x576.webp"),
           "horno": (15047, FOTO_IA + "18d96bbd-9974-4e49-887e-bc43ae224141-1024x768.webp"),
           "accesorio": (15081, FOTO_IA + "1801c25e-e752-496b-b6d8-e584c4dfebf6-1024x683.webp")}


def foto_propia(p):
    """(id, URL) de la foto propia que mejor representa al producto."""
    t = p["titulo"].lower()
    if p["tipo"] == "freidoras":
        cual = "doble" if re.search(r"doble (cesta|caj)|dos (cestas|cajones)|2 (cestas|cajones)|\bdual\b", t) else "una"
    else:
        cual = "horno" if re.search(r"\bhorno\b|microondas", t) else "accesorio"
    return PROPIAS[cual][0], f"{WEB}/wp-content/uploads/{PROPIAS[cual][1]}"


def enlaces_relacionados(productos):
    vistos, enlaces = set(), []
    for p in productos:
        for post in posts_con(p["asin"]):
            if post["link"] not in vistos and len(enlaces) < 4:
                vistos.add(post["link"])
                enlaces.append(f'<a href="{e(post["link"])}">{post["title"]["rendered"]}</a>')
    return enlaces


def html_articulo(a, productos, tipo, fotos, relacionados):
    por_asin = {p["asin"]: p for p in productos}
    fecha = f"{int(HOY[8:])} de {MESES[int(HOY[5:7]) - 1]} de {HOY[:4]}"
    cab = "".join(f"<th>{e(p['nombre'])}</th>" for p in a["productos"])
    filas = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in f) + "</tr>" for f in a["filas"])
    bloques = []
    for i, p in enumerate(a["productos"], 1):
        foto = fotos.get(p["asin"], "")
        bloques.append(
            f'<article class="raf-product"><div class="raf-product-head"><span class="raf-product-num">{i}</span><h3>{e(p["nombre"])}</h3></div>'
            + (f'<figure class="raf-product-photo"><img src="{e(foto)}" alt="{e(p["nombre"])}" data-raf-foto="{p["asin"]}" loading="lazy"><figcaption>Imagen ilustrativa: no es el modelo exacto</figcaption></figure>' if foto else "")
            + f'<p>Para quién: {e(p["para_quien"])}</p><div class="raf-proscons"><div class="raf-pros"><h4>👍 A favor</h4><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in p["a_favor"]) + '</ul></div><div class="raf-cons"><h4>👎 A tener en cuenta</h4><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in p["a_tener_en_cuenta"]) + "</ul></div></div>"
            + f'<p class="raf-btn-wrap"><a class="raf-amazon-btn" data-asin="{p["asin"]}" href="https://www.amazon.es/dp/{p["asin"]}?tag={TAG}" target="_blank" rel="nofollow sponsored noopener">Ver en Amazon</a></p></article>')
    portada = fotos.get(a["asins"][0], "")
    etiqueta = "COMPARATIVA" if tipo == "comparativa" else "ANÁLISIS"
    seguir = f'<p class="raf-note">Sigue leyendo: {" · ".join(relacionados)}.</p>' if relacionados else ""
    pills = "".join(f"<span>✔️ {e(x)}</span>" for x in a["destacados"][:4])
    faq = "".join(f'<details class="af-faq-item"><summary>{e(q["pregunta"])}</summary><p>{e(q["respuesta"])}</p></details>' for q in a["faq"])
    return (
        '<!-- wp:html -->\n<article class="af-recipe raf-modern-recipe"><section class="raf-hero-modern"><div class="raf-hero-image">'
        + (f'<img src="{e(portada)}" alt="Imagen ilustrativa: {e(a["productos"][0]["nombre"])}">' if portada else "")
        + f'<div class="raf-hero-overlay"></div><div class="raf-hero-content"><span class="raf-verified">{etiqueta} {HOY[:4]}</span>'
        f'<h1 class="af-hero-title">{e(a["titulo"])}</h1><p class="raf-hero-subtitle">{e(a["subtitulo"])}</p></div></div>'
        '<div class="raf-hero-info"><div class="raf-info-item"><span class="raf-info-icon">📊</span><div><small>Productos</small>'
        f'<strong>{len(a["asins"])}</strong></div></div><div class="raf-info-item"><span class="raf-info-icon">🛒</span><div><small>Datos</small>'
        '<strong>Fichas Amazon.es</strong></div></div></div>'
        f'<div class="raf-key-ingredients"><h3>Lo más destacado</h3><div class="raf-key-pills">{pills}<span>✔️ Sin precios inventados</span></div></div>'
        f'<a href="#sec-1" class="raf-main-cta">{"Ver la comparativa" if tipo == "comparativa" else "Ver el análisis"} ↓</a></section><div class="raf-layout"><main class="raf-main-content">'
        f'<div class="raf-tip-modern"><div class="raf-tip-icon">💡</div><div><h3>Respuesta rápida</h3><p>{e(a["respuesta_rapida"])}</p></div></div>'
        f'<p>{e(a["intro"])}</p><section class="raf-section" id="sec-1"><h2>{"Comparación lado a lado" if tipo == "comparativa" else "Características según la ficha"}</h2>'
        f'<div class="raf-table-wrap"><table class="af-specs-table"><thead><tr><th></th>{cab}</tr></thead><tbody>{filas}</tbody></table></div></section>'
        + "".join(bloques)
        + '<section class="raf-section"><h2>Qué mirar antes de elegir</h2><ul>' + "".join(f"<li>{e(x)}</li>" for x in a["que_mirar"]) + "</ul></section>"
        f'<section class="af-faq raf-faq-modern"><h2>❓ Preguntas frecuentes</h2>{faq}</section>{seguir}'
        '<p class="raf-note raf-amazon-list" style="text-align:center"><a href="https://recetasdeairfryer.com/lista-de-amazon-freidoras-y-accesorios/">'
        '<img src="https://recetasdeairfryer.com/wp-content/uploads/2026/10/icono-lista-amazon.png" alt="Mi lista de Amazon: todo lo recomendado en un vistazo" width="320" height="90" loading="lazy" style="max-width:100%;height:auto"></a></p>'
        '</main><aside class="raf-sidebar"><div class="raf-sidebar-card raf-sidebar-important"><div class="raf-sidebar-heading"><span>⚠️</span><h3>Sin precios inventados</h3></div>'
        '<p>No ponemos precios porque cambian a diario; los datos salen de las fichas de Amazon.es y lo que no consta se indica.</p></div>'
        '<div class="raf-community raf-share-row"><a class="raf-share raf-share-tg" style="background:#229ED9;border-color:#229ED9" href="https://t.me/recetasdeairfryer_es" target="_blank" rel="noopener"><span>Telegram</span></a>'
        '<a class="raf-share raf-share-fb" href="https://www.facebook.com/share/1QNwPyy8Rs/" target="_blank" rel="noopener"><span>Facebook</span></a>'
        '<a class="raf-share raf-share-pin" href="https://es.pinterest.com/RecetasDeAirfryer/" target="_blank" rel="noopener"><span>Pinterest</span></a></div></aside></div>'
        f'<section class="raf-final-text"><p>Datos de las fichas de Amazon.es consultadas el {fecha}. No hemos probado '
        f'{"estos productos" if tipo == "comparativa" else "este producto"}; lo que la ficha no dice se indica como «no consta». Antes de comprar, revisa la ficha actual. 🛒</p></section></article>\n<!-- /wp:html -->'
    )


def comprobar_claves():
    """--comprobar: que la clave de WordPress y las de Gemini funcionan (no escribe nada)."""
    ok = True
    try:
        yo = json_de(f"{WEB}/wp-json/wp/v2/users/me?context=edit&_fields=id,capabilities", cabeceras=auth())
        puede = yo.get("capabilities", {}).get("publish_posts")
        print(f"WordPress: acceso OK (usuario {yo['id']}, {'puede' if puede else 'NO puede'} publicar)")
        ok &= bool(puede)
    except urllib.error.HTTPError as e:
        print(f"::error::WordPress rechaza la contraseña de aplicación: HTTP {e.code}")
        ok = False
    for n, clave in enumerate(os.environ.get("GEMINI_API_KEY", "").split(), 1):
        try:
            json_de(f"https://generativelanguage.googleapis.com/v1beta/models?pageSize=1", cabeceras={"x-goog-api-key": clave})
            print(f"Gemini: clave {n} OK")
        except urllib.error.HTTPError as e:
            print(f"::warning::Gemini: clave {n} rechazada (HTTP {e.code})")
    if not os.environ.get("GEMINI_API_KEY") and not os.environ.get("ANTHROPIC_API_KEY"):
        print("::error::Falta GEMINI_API_KEY")
        ok = False
    sys.exit(0 if ok else 1)


def escribir(tipo, productos, estado, clave, guardar_en=None, slugs_reserva=()):
    """Redacta, comprueba y publica una propuesta (o la deja en la lista guardar_en). Devuelve la URL, o None si no se publica."""
    fuente = fuente_de(productos)
    texto = pedido(tipo, fuente)
    for intento in (1, 2):
        a = redactar(texto)
        if not a["publicar"]:
            estado["descartadas"][clave] = {"fecha": HOY, "motivo": a["motivo"] or "El redactor no lo ve útil."}
            print("El redactor no la escribe:", a["motivo"])
            return None
        usados = {p["slug"] for p in json_de(f"{WEB}/wp-json/wp/v2/posts?slug={a['slug']}&_fields=slug&status=publish")} if a.get("slug") else set()
        usados |= set(slugs_reserva)
        errores = validar(a, productos, fuente, usados)
        if not errores:
            break
        print(f"Intento {intento} no pasa las comprobaciones:\n- " + "\n- ".join(errores))
        texto = pedido(tipo, fuente) + "\n\nTu versión anterior tenía estos fallos; corrígelos todos:\n- " + "\n- ".join(errores) + "\n\nVersión anterior:\n" + json.dumps(a, ensure_ascii=False)
    else:
        print("El artículo no pasa las comprobaciones; no se publica.")
        return False

    elegidos = [next(p for p in productos if p["asin"] == x) for x in a["asins"]]
    for p, r in zip(elegidos, a["productos"]):
        p["nombre"] = r["nombre"]
    ids, fotos = {}, {}
    for p in elegidos:
        ids[p["asin"]], fotos[p["asin"]] = foto_propia(p)
    contenido = html_articulo(a, elegidos, tipo, fotos, enlaces_relacionados(elegidos))
    if PRUEBA:
        Path("/tmp/articulo.html").write_text(contenido, encoding="utf-8")
        print(json.dumps(a, ensure_ascii=False, indent=1))
        return "prueba"
    entrada = {"title": a["titulo"], "slug": a["slug"], "content": contenido,
               "excerpt": a["extracto"], "categories": [CAT_GUIAS if tipo == "comparativa" else CAT_REVIEWS]}
    if ids.get(a["asins"][0]):
        entrada["featured_media"] = ids[a["asins"][0]]
    listo = {"clave": clave, "tipo": tipo, "asins": a["asins"], "entrada": entrada}
    if guardar_en is not None:
        guardar_en.append(listo)
        print(f"A la reserva ({len(guardar_en)}): {a['titulo']}")
        return "reserva"
    return publicar(listo, estado)


def publicar(listo, estado):
    """Crea la entrada en WordPress y la apunta en el estado. Devuelve la URL."""
    r = json_de(f"{WEB}/wp-json/wp/v2/posts", metodo="POST", cabeceras={**auth(), "Content-Type": "application/json"},
                datos=json.dumps({**listo["entrada"], "meta": {"_jetpack_dont_email_post_to_subs": True}, "status": os.environ.get("ESTADO") or "publish"}).encode())
    estado["hechas"][listo["clave"]] = {"fecha": HOY, "id": r["id"], "url": r["link"], "estado": r["status"]}
    for x in listo["asins"]:  # que no se vuelva a proponer
        estado.setdefault("revisados", {}).setdefault(x, {"fecha": HOY, "review": False, "posts": []})["posts"].append(r["id"])
        if listo["tipo"] == "analisis":
            estado["revisados"][x]["review"] = True
    print(f"::notice::{'Publicada' if r['status'] == 'publish' else 'Borrador'}: {r['link']}")
    return r["link"]


def publicar_de_reserva(reserva, estado):
    """El día que no ha salido ninguno: publica el primero de la reserva cuyo slug siga libre. Devuelve la URL o None."""
    while reserva:
        listo = reserva.pop(0)
        if json_de(f"{WEB}/wp-json/wp/v2/posts?slug={listo['entrada']['slug']}&_fields=id&status=publish"):
            continue
        print(f"Sale un artículo de la reserva (quedan {len(reserva)})")
        return publicar(listo, estado)
    return None


def main():
    if "--comprobar" in sys.argv:
        comprobar_claves()
    estado = json.loads(ESTADO_ARCHIVO.read_text(encoding="utf-8")) if ESTADO_ARCHIVO.exists() else {"hechas": {}, "descartadas": {}}
    cola = json_de(f"{WEB}/wp-json/raf2/v1/cola")
    print(f"Propuestas en «Qué crear ahora»: {len(cola)}")
    fichas = json_de(RAW + "fichas_video.json")["fichas"]
    ofertas = {p["a"]: p for p in json_de(RAW + "ofertas_recetas.json")["productos"]}
    propias, quiero = propuestas_propias(ofertas, fichas, estado)
    print(f"Propuestas propias con ficha completa: {len(propias)}; fichas pedidas: {len(quiero)}")
    reserva = json.loads(RESERVADAS.read_text(encoding="utf-8")) if RESERVADAS.exists() else []
    ya_hoy = sum(h["fecha"] == HOY for h in estado["hechas"].values())
    cupo = 1 if PRUEBA else max(0, MAXIMO - ya_hoy)
    print(f"Automáticos ya publicados hoy: {ya_hoy}; se escriben hasta {cupo}. En reserva: {len(reserva)}")

    def guardar():
        if not PRUEBA:
            for archivo, datos in ((ESTADO_ARCHIVO, estado), (RESERVADAS, reserva)):
                archivo.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if not PRUEBA:
        QUIERO.write_text("".join(f"{a}\n" for a in quiero), encoding="utf-8")
    publicadas, saltar = [], {x["clave"] for x in reserva}
    while len(publicadas) < cupo or (len(reserva) < RESERVA and not PRUEBA):
        propuesta, clave, tipo, productos = elegir(cola + propias, fichas, ofertas, estado, saltar)
        if not propuesta:
            break
        saltar.add(clave)
        print(f"\nToca {tipo}{' (propuesta propia)' if propuesta.get('propia') else ''}: {propuesta['nombre'][:150]}")
        try:
            toca_guardar = not PRUEBA and ya_hoy + len(publicadas) >= ANTES and len(reserva) < RESERVA
            url = escribir(tipo, productos, estado, clave, reserva if toca_guardar else None, [x["entrada"]["slug"] for x in reserva])
        except SinCuota as err:
            print(f"::warning::{err} Se para aquí con {len(publicadas)} publicadas.")
            break
        if url is False and propuesta.get("propia"):  # las propias que no pasan no se vuelven a intentar
            estado["descartadas"][clave] = {"fecha": HOY, "motivo": "No pasó las comprobaciones de datos."}
        guardar()
        if url and url != "reserva":
            publicadas.append(url)
            if PRUEBA:
                return
    if not PRUEBA and not ya_hoy and not publicadas and (url := publicar_de_reserva(reserva, estado)):
        publicadas.append(url)
    guardar()
    print(f"Publicadas ahora: {len(publicadas)}; hoy en total {ya_hoy + len(publicadas)} de {MAXIMO} como máximo." if publicadas else "Nada que escribir hoy.")
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a", encoding="utf-8") as f:
        f.write(f"n={len(publicadas)}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except urllib.error.HTTPError as err:
        sys.exit(f"HTTP {err.code} en {err.url}: {err.read().decode('utf-8', 'replace')[:300]}")
