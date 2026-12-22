#!/usr/bin/env python3
"""Reels diarios de chollos: los 6 mayores descuentos del día, de 10:00 a 15:00, uno por hora.

12/12/2026 (Vic): vuelven al formato de los vídeos «reales», el que trae visitas (logo arriba, rótulo, fotos del
producto, subtítulos de 2 palabras, precio y cierre). Se montan con el mismo motor (fabrica/reales/montar.py) y cada
vídeo lleva su propia campaña (real-<producto> / video-<producto>) para saber en el panel cuál funciona.

Sirve para los dos repos (mismo archivo): `--sitio tesla` (tesla-telegram) o `--sitio recetas` (recetas-telegram).
Solo genera y apunta en la cola `reels/cola.json`; publican publicar_reels.py (FB e IG) y publicar_tiktok.py.

    python3 reels_dia.py --sitio tesla --toca        dice si toca generar hoy (para el workflow)
    python3 reels_dia.py --sitio tesla --medios DIR  genera los vídeos en DIR y añade las entradas a la cola
    python3 reels_dia.py --sitio tesla --prueba DIR  genera 1 vídeo en DIR sin tocar la cola
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FABRICA = AQUI / "fabrica"
RAW = "https://raw.githubusercontent.com/Vicjordan23/tesla-telegram/main/"
OFICIALES = "https://raw.githubusercontent.com/Vicjordan23/teslachollos/main/apps/web/src/datos/oficiales.json"
CUANTOS = 6
PRIMERA_HORA = 10
# 17/12/2026 (Vic): 3 reels al día por marca y red, como Chollesla y Chollo Voltio. Desde el 18/12 solo quedan los
# 3 «extra» (19, 20 y 21 h, las horas que más vistas dan); la tanda «dia» de 10 a 15 h deja de generarse.
DIA_HASTA = "2026-12-17"
POR_DIA = 3
# 14/12/2026 (Vic): además, 3 vídeos «extra» al día de productos de 20 € o más (freidoras y hornos primero),
# a las mejores horas de la tarde (las de 10 a 15 ya son de los 6 automáticos). Se montan a partir de las 16:00.
EXTRA = {"cuantos": 3, "horas": (19, 20, 21), "desde_hora": 16, "minimo": 2000, "empieza": "2026-12-15",
         "categorias": ("freidora", "doble", "horno"), "sin_repetir_dias": 14}
GANCHO_EJEMPLO = {"tesla": "Tu Tesla es un horno al sol", "recetas": "Se te pega todo en la cesta", "voltio": "Siempre buscando el cable de carga"}
MODELOS_TEXTO = ("gemini-3.8-flash", "gemini-3.5-flash", "gemini-flash-latest")

SITIOS = {
    "tesla": {
        "marca": "tesla", "url": "https://chollesla.es", "campana": "real-", "canal": "t.me/teslaaccesorios",
        "tag_telegram": "teslaaccesorios-21", "color": "#E31937",
        "voces": ["Fenrir", "Orus", "Charon", "Puck", "Algenib", "Iapetus"], "edge": ["es-ES-AlvaroNeural"],
        "locutor": "Creador joven de vídeos de coches eléctricos hablando a cámara a un amigo",
        "ganchos": [("¿Aún no lo llevas en tu Tesla?", "PARA TU TESLA"), ("¿Tienes un Tesla? Mira esto.", "MIRA ESTO"),
                    ("¿Has visto lo que ha bajado hoy?", "HA BAJADO"), ("¿Le falta esto a tu Tesla?", "¿TE FALTA?"),
                    ("¿Este accesorio merece la pena?", "¿MERECE LA PENA?"), ("¿Buscas un capricho para tu Tesla?", "CAPRICHO TESLA")],
    },
    "recetas": {
        "marca": "recetas", "url": "https://recetasdeairfryer.com", "campana": "video-", "canal": "t.me/recetasdeairfryer_es",
        "tag_telegram": "freidorastelegram-21", "color": "#B5451B",
        "voces": ["Kore", "Aoede", "Leda", "Zephyr", "Despina", "Callirrhoe"], "edge": ["es-ES-ElviraNeural", "es-ES-XimenaNeural"],
        "locutor": "Presentadora de cocina cercana y alegre, hablando a cámara a una amiga",
        "ganchos": [("¿Cocinas con freidora de aire? Mira esto.", "MIRA ESTO"), ("¿Has visto lo que ha bajado hoy?", "HA BAJADO"),
                    ("¿Te falta esto en la cocina?", "¿TE FALTA?"), ("¿Esto merece la pena?", "¿MERECE LA PENA?"),
                    ("¿Buscas un capricho para tu cocina?", "CAPRICHO DE COCINA"), ("¿Quieres cocinar más fácil?", "MÁS FÁCIL")],
    },
}


def ahora_madrid():
    try:
        from zoneinfo import ZoneInfo
    except ImportError:  # Python 3.7 del PC: el reloj ya está en hora de España
        return datetime.now()
    return datetime.now(ZoneInfo("Europe/Madrid")).replace(tzinfo=None)


def bajar(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        return r.read()


def datos(nombre):
    """El archivo del propio repo si está; si no, el público de tesla-telegram."""
    local = AQUI / nombre
    return json.loads(local.read_bytes() if local.exists() else bajar(RAW + nombre))


def nombre_corto(titulo, tope=42):
    # 15/12: títulos como «[2 pzs] GAFAT …» dejaban el nombre vacío y «Pack de 2, …» no decía qué era
    titulo = re.sub(r"^\s*(?:\[[^\]]*\]|【[^】]*】|\([^)]*\))\s*", "", titulo)
    partes = [x.strip() for x in re.split(r"\s[-–|:]\s|,|\(|\[", titulo) if x.strip()]
    t = partes[0] if partes else titulo.strip()
    if len(partes) > 1 and not [w for w in t.split() if len(w) > 3 and w.lower() not in ("pack", "piezas", "unidades")]:
        t = f"{t} {partes[1]}"
    palabras, corto = t.split(), ""
    for p in palabras:
        if len(corto) + len(p) + 1 > tope:
            break
        corto = (corto + " " + p).strip()
    return re.sub(r"\s(de|para|con|y|en|del|la|el)$", "", corto or t[:tope])


def ofertas(sitio, hoy):
    """Lista de {asin, nombre, ahora, antes, pct, ref, img} ordenada por descuento. Vacía si los datos no son de hoy."""
    if sitio == "tesla":
        d = datos("ofertas_dia.json")
        if d["f"] != hoy:
            return []
        fichas = {p["asin"]: p for p in datos("productos.json")}
        fotos = datos("imagenes_ig.json")
        lista = [{"asin": i["asin"], "nombre": nombre_corto(fichas[i["asin"]]["titulo"]), "ahora": i["ahora"],
                  "antes": i["antes"], "pct": i["pct"], "ref": "PVPR" if i.get("ref") == "pvpr" else "Antes",
                  "img": fotos[i["asin"]]}
                 for i in d["items"] if i["asin"] in fichas and i["asin"] in fotos and i["pct"] > 0]
    else:
        d = datos("ofertas_recetas.json")
        if d["f"] != hoy:
            return []
        lista = [{"asin": p["a"], "nombre": nombre_corto(p["t"]), "ahora": p["p"], "antes": p["antes"], "pct": p["d"],
                  "ref": "Antes", "img": p["img"]}
                 for p in d["productos"] if p["c"] not in ("otro", "libro") and 0 < p["d"] <= 70 and p.get("img")]
    lista.sort(key=lambda o: -o["pct"])
    vistos, sin_repetir = set(), []
    for o in lista:  # sin variantes del mismo producto
        clave = o["nombre"][:14].lower()
        if clave not in vistos:
            vistos.add(clave)
            sin_repetir.append(o)
    return sin_repetir


def euros(c):
    return (f"{c / 100:.2f}".replace(".", ",")).replace(",00", "") + " €"


# ---------------------------------------------------------------- guion
def letras(n):
    """Número en palabras (0 a 9999), para que la voz lea bien los precios."""
    u = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete "
         "dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete "
         "veintiocho veintinueve").split()
    if n < 30:
        return u[n]
    if n < 100:
        d = "treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()[n // 10 - 3]
        return d + (" y " + u[n % 10] if n % 10 else "")
    if n == 100:
        return "cien"
    if n < 1000:
        c = ("ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos").split()
        return c[n // 100 - 1] + (" " + letras(n % 100) if n % 100 else "")
    miles = "mil" if n < 2000 else letras(n // 1000) + " mil"
    return miles + (" " + letras(n % 1000) if n % 1000 else "")


def precio_texto(c):
    return f"{c // 100},{c % 100:02d} €"


def precio_dicho(c):
    e, resto = divmod(c, 100)
    t = re.sub("uno$", "un", letras(e)).replace("veintiun", "veintiún")
    return t + (" euros con " + letras(resto) if resto else " euros")


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40].strip("-")


def limpiar(s):
    """Frase apta para leer en voz alta: sin corchetes raros, emojis ni llaves."""
    s = re.sub(r"【[^】]*】|\[[^\]]*\]|[{}|★✔✅➤►●]", " ", s)
    s = "".join(c for c in s if ord(c) < 0x2190 or c == "€")
    return re.sub(r"\s+", " ", s).strip(" .,;:-–")


def recortar(s, palabras=18):
    s = re.split(r"(?<=[.!?])\s", limpiar(s))[0]
    trozos = s.split()
    if len(trozos) > palabras:
        corto = " ".join(trozos[:palabras])
        s = corto.rsplit(",", 1)[0] if "," in corto[len(corto) // 2:] else corto
        s = re.sub(r"(\s(de|para|con|y|e|o|en|del|la|el|los|las|un|una|que|su|al|a))+$", "", s)
    return s.strip(" .,;:") + "."


def en_dos_lineas(txt, tope=18):
    """Parte un texto en 2 líneas parecidas (rótulo del gancho del formato flash)."""
    if "\n" in txt or len(txt) <= tope:
        return txt
    pal = txt.split()
    if len(pal) < 2:
        return txt
    mejor = min(range(1, len(pal)), key=lambda k: abs(len(" ".join(pal[:k])) - len(" ".join(pal[k:]))))
    return " ".join(pal[:mejor]) + "\n" + " ".join(pal[mejor:])


def guion_por_reglas(puntos):
    """Sin IA: cada característica se convierte en una frase; si trae encabezado («Título: texto»), es el rótulo."""
    frases = []
    for p in puntos:
        m = re.match(r"^\s*(?:【([^】]{3,24})】|([^:.【]{3,24}):)\s*(.+)$", p)
        rotulo, cuerpo = ((m.group(1) or m.group(2)), m.group(3)) if m else ("", p)
        texto = recortar(cuerpo)
        if len(texto.split()) >= 4:
            frases.append({"texto": texto, "rotulo": limpiar(rotulo)})
        if len(frases) == 2:  # 17/12: vídeos más cortos
            break
    return frases


def guion_con_ia(nombre, puntos, sitio):
    """Frases escritas por Gemini SOLO con datos de la ficha. None si no hay clave o no cumple las comprobaciones."""
    # 17/12: el secreto puede traer varias claves (comas o saltos de línea): el guion usa la primera
    clave = (re.split(r"[\s,]+", os.environ.get("GEMINI_API_KEY", "").strip()) or [""])[0]
    if not clave or not puntos:
        return None
    fuente = nombre + "\n" + "\n".join(puntos)
    # 17/12 (métricas de TikTok 3-16/12): los vídeos que abren con el PROBLEMA concreto que resuelve el producto
    # («¿Tu Tesla es un horno al sol?») y duran poco tienen 2-3 veces más vistas que los de gancho genérico y 25 s.
    pedido = ("Escribe en español de España un vídeo corto de 12 segundos sobre este producto. Usa SOLO datos "
              "de la ficha: no inventes nada, no digas que lo has probado, sin precios ni ofertas. Devuelve JSON: "
              '{"gancho":"pregunta de 4 a 9 palabras sobre el problema concreto que resuelve, hablando al que lo ve '
              f'(«¿{GANCHO_EJEMPLO[sitio]}?»)","rotulo_gancho":"2 o 3 palabras en mayúsculas",'
              '"frases":[{"texto":"frase hablada de 7 a 12 palabras, como a un amigo","rotulo":"2 o 3 palabras"}]} '
              "con 2 frases (qué es y qué ventaja tiene); si hay un aviso de compatibilidad, añade una tercera "
              'que empiece por "Ojo".\n\nFICHA:\n' + fuente)
    cuerpo = json.dumps({"contents": [{"parts": [{"text": pedido}]}],
                         "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for modelo in MODELOS_TEXTO:
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                                         cuerpo, {"Content-Type": "application/json", "x-goog-api-key": clave})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.loads(json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"])
            frases = [{"texto": recortar(f["texto"]), "rotulo": limpiar(f.get("rotulo", ""))[:24]} for f in d["frases"][:3]]
            gancho = limpiar(d.get("gancho", "")).strip(" ¿?")
            gancho = f"¿{gancho[:1].upper()}{gancho[1:]}?" if 3 <= len(gancho.split()) <= 10 else ""
            if gancho:  # el gancho va delante de todo: sin cifras que no estén en la ficha
                frases.insert(0, {"gancho": gancho, "texto": gancho, "rotulo": limpiar(d.get("rotulo_gancho", "")).upper()[:20]})
            numeros = set(re.findall(r"\d+", fuente))
            if len(frases) >= 2 and all(set(re.findall(r"\d+", f["texto"] + f["rotulo"])) <= numeros for f in frases):
                print("guion: Gemini", modelo, "· gancho:", gancho or "(el genérico)")
                return frases
            print(f"guion: {modelo} no pasa la comprobación de datos")
        except Exception as e:
            print(f"guion: {modelo} no ha podido ({type(e).__name__} {getattr(e, 'code', '')})")
    return None


def plano(carpeta, n, mov, **extra):
    from PIL import Image
    ancho, alto = Image.open(carpeta / "fotos" / f"a{n:02d}.jpg").size
    return dict({"foto": f"a{n:02d}", "caja": [0, 0, ancho, alto], "aspecto": round(min(max(ancho / alto, 1.0), 1.5), 2),
                 "mov": mov}, **extra)


def segundo_plano(texto, carpeta, n, mov):
    """Segundo plano a mitad de una frase larga, anclado a una palabra normal (sin cifras ni llaves)."""
    palabras = re.sub(r"\{[^}]*\}", "¤", texto).split()
    if len(palabras) < 7:
        return []
    for i in range(len(palabras) // 2, len(palabras)):
        limpia = re.sub(r"[¿?¡!.,:;…«»\"()]", "", palabras[i])
        if limpia.isalpha():
            veces = sum(re.sub(r"[¿?¡!.,:;…«»\"()]", "", w).lower() == limpia.lower() for w in palabras[:i + 1])
            return [plano(carpeta, n, mov, desde=f"{limpia}#{veces}")]
    return []


def fichas_de_hoy(hoy):
    try:
        d = datos("fichas_video.json")
        return d["fichas"] if d["f"] == hoy else {}
    except Exception as e:
        print("sin fichas_video.json:", type(e).__name__)
        return {}


def web_tesla():
    try:
        return {p["id"]: p for p in json.loads(bajar(OFICIALES))}
    except Exception as e:
        print("sin datos de chollesla.es:", type(e).__name__)
        return {}


def montar_video(sitio, o, i, hoy, ficha, web, destino):
    """Prepara el guion y las fotos, monta con fabrica/reales/montar.py y devuelve los textos por red."""
    cfg = SITIOS[sitio]
    raf = sitio == "recetas"
    nombre = slug(o["nombre"]) or o["asin"].lower()
    carpeta = FABRICA / "reales" / nombre
    shutil.rmtree(carpeta, ignore_errors=True)
    (carpeta / "fotos").mkdir(parents=True)
    n = 0
    for url in (ficha.get("fotos") or [o["img"]])[:6]:
        try:
            foto = bajar(re.sub(r"\._[^./]*_\.", "._SL1500_.", url))
        except Exception:
            continue
        n += 1
        (carpeta / "fotos" / f"a{n:02d}.jpg").write_bytes(foto)
    if not n:
        raise RuntimeError("sin fotos")
    foto = lambda k: k % n + 1
    propia = web.get(o["asin"], {})
    puntos = ficha.get("puntos") or [x for x in re.split(r"(?<=\.)\s+", propia.get("descripcion", "")) if x]
    frases = guion_con_ia(o["nombre"], puntos, sitio) or guion_por_reglas(puntos)
    if not raf and propia.get("modelos") and not any(f["texto"].startswith("Ojo") for f in frases):
        frases = frases[:3] + [{"texto": f"Ojo: vale para {limpiar(propia['modelos'])}.", "rotulo": "OJO: TU MODELO"}]
    gancho, rotulo_gancho = cfg["ganchos"][i % len(cfg["ganchos"])]
    if frases and frases[0].get("gancho"):  # 17/12: gancho del problema concreto (el genérico solo de reserva)
        propio = frases.pop(0)
        gancho, rotulo_gancho = propio["gancho"], propio["rotulo"] or rotulo_gancho
    # 17/12 (vic): formato «flash» en todas las marcas: gancho grande legible sin sonido con el chip de la rebaja,
    # sin «Mira: MARCA», 2 frases, precio de antes tachado y cierre que pide compartir. 15-20 s. Mismo gasto de Gemini.
    ojos = [f for f in frases if f["texto"].startswith("Ojo")][:1]
    frases = [dict(f, texto=recortar(f["texto"], 12)) for f in frases if not f["texto"].startswith("Ojo")][:2] + ojos
    if not [f for f in frases if not f["texto"].startswith("Ojo")]:  # vídeo demasiado corto: ni se intenta (ahorra voz)
        raise RuntimeError("la ficha no tiene características para el guion")
    pct = int(round(o["pct"] or 0))
    chip = f"-{pct} % HOY" if pct >= 5 else "CHOLLO HOY"
    pantalla = en_dos_lineas(gancho.upper())
    movs = ["izq", "der", "sube", "acerca"]
    lineas = [{"id": "gancho", "voz": "narra", "pausa": 0.1, "texto": gancho,
               "planos": [plano(carpeta, 1, "acerca", rotulo={"txt": pantalla, "estilo": "gancho", "chip": chip,
                                                              "fijo": True, "y": 0.235})]}]
    for j, f in enumerate(frases):
        ojo = f["texto"].startswith("Ojo")
        uno = plano(carpeta, foto(j + 1), movs[j % 4], **({"efecto": "destello", "sonido": "golpe"} if j == 0 else {}))
        if f["rotulo"]:
            uno["rotulo"] = {"txt": f["rotulo"][:1].upper() + f["rotulo"][1:], "estilo": "etiqueta" if ojo else "beneficio"}
            if ojo:
                uno["rotulo"]["color"] = cfg["color"]
        lineas.append({"id": f"l{j}", "voz": "narra", "texto": f["texto"],
                       "planos": [uno] + segundo_plano(f["texto"], carpeta, foto(j + 3), movs[(j + 1) % 4])})
    precio = precio_texto(o["ahora"])
    if pct >= 5 and o.get("antes"):
        dicho = "Hoy, un {%d %%|%s por ciento} más barato: {%s|%s}." % (pct, letras(pct), precio, precio_dicho(o["ahora"]))
        rot = {"txt": precio, "estilo": "rebaja", "antes": precio_texto(o["antes"]), "pct": f"-{pct} %", "y": 0.24}
        planos_precio = [plano(carpeta, 1, "aleja", rotulo=rot, sonido="caja_registradora"),
                         plano(carpeta, foto(1), "acerca", rotulo=dict(rot, fijo=True), desde="barato#1")]
    else:
        dicho = "Hoy cuesta {%s|%s}… en Amazon." % (precio, precio_dicho(o["ahora"]))
        planos_precio = [plano(carpeta, 1, "aleja", rotulo={"txt": precio, "estilo": "precio", "y": 0.22}, sonido="caja_registradora")]
    lineas.append({"id": "precio", "voz": "narra", "texto": dicho, "planos": planos_precio})
    # 22/12 (Vic): el cierre dice la web en voz alta; en Facebook y YouTube no hay «enlace en la bio»
    cierre = ("Lo tienes en {recetasdeairfryer.com|recetas de airfryer punto com}. Mándaselo a quien tenga freidora de aire." if raf
              else "Lo tienes en {chollesla.es|chollesla punto es}. Mándaselo a quien tenga un Tesla.")
    lineas.append({"id": "cierre", "voz": "narra", "texto": cierre, "planos": [plano(carpeta, 1, "acerca", modo="cierre")]})

    ficha_web = f"{cfg['url']}/chollo/{propia['slug']}" if propia.get("slug") else (
        f"{cfg['url']}/producto/{o['asin'].lower()}/" if raf else cfg["url"] + "/")
    resumen = f"{o['nombre']}, rebajado hoy un {o['pct']} %." if o["pct"] else o["nombre"]
    resumen = f"{gancho} {resumen}"  # 17/12: el gancho delante, que es lo que se ve sin desplegar
    fecha = f"{hoy[8:10]}/{hoy[5:7]}/{hoy[:4]}"
    g = {"titulo": f"{o['nombre']} | {precio}", "estilo": "viral", "marca": cfg["marca"], "fecha": hoy, "sin_telegram": True,
         "producto": {"asin": o["asin"], "nombre": o["nombre"], "corto": o["nombre"], "precio": precio, "fecha_precio": fecha,
                      "ficha_web": ficha_web, "campana": cfg["campana"] + nombre,
                      "etiqueta_extra": "#Airfryer" if raf else "#Model3", "frase": resumen},
         "resumen": resumen, "fotos_origen": f"Fotos de la ficha de Amazon.es {o['asin']} (autorizado por Vic el 05/12/2026).",
         "datos": [{"dato": f"Precio {precio} en Amazon.es", "fuentes": [f"https://www.amazon.es/dp/{o['asin']} ({fecha})"]}],
         "voces": {"narra": {"gemini": cfg["voces"][i % len(cfg["voces"])], "ritmo": 1.0, "rate": "+12%",
                             "edge": cfg["edge"][i % len(cfg["edge"])],
                             "estilo": cfg["locutor"] + ": con energía y curiosidad; vocaliza bien cifras, precios y direcciones web. Nada de teletienda."}},
         "musica": [{"estilo": ["electronica", "alegre", "aventura", "intriga", "comica"][i % 5]},
                    {"linea": "precio", "desde": "Hoy", "estilo": "epica"}],
         "cola": 0.6, "lineas": lineas}
    (carpeta / "guion.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")

    final = ("raf-" if raf else "real-") + nombre
    for ext in ("mp4", "txt"):
        (FABRICA / "PUBLICAR" / f"{final}.{ext}").unlink() if (FABRICA / "PUBLICAR" / f"{final}.{ext}").exists() else None
    video = FABRICA / "PUBLICAR" / f"{final}.mp4"
    for voz in ("auto", "edge"):  # si el montador rechaza la voz de Gemini, se repite con la de Edge
        subprocess.run([sys.executable, str(FABRICA / "reales" / "montar.py"), "video", nombre],
                       env=dict(os.environ, VOZ_PROVEEDOR=voz))
        if video.exists():
            break
    if not video.exists():
        raise RuntimeError("el montador no ha dado un vídeo publicable")
    shutil.move(str(video), str(destino))
    texto = (FABRICA / "PUBLICAR" / f"{final}.txt").read_text(encoding="utf-8")

    from publicar_reels import seccion
    out = {red: seccion(texto, red) for red in ("facebook", "instagram", "tiktok")}
    botones = [[x.strip() for x in l[len("BOTON:"):].split("|", 1)] for l in texto.splitlines() if l.startswith("BOTON:")]
    enlace = f"{ficha_web}?utm_source=telegram&utm_medium=social&utm_campaign={cfg['campana']}{nombre}"
    out["telegram"] = {"texto": seccion(texto, "telegram") or f"🔥 {o['nombre']} a {precio} (precio del {fecha[:5]}).\n"
                       "En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos.",
                       "botones": botones or [["🛒 Ver en Amazon", f"https://www.amazon.es/dp/{o['asin']}?tag={cfg['tag_telegram']}"],
                                              ["🔥 Ficha y más chollos", enlace]]}
    return out


def subir_youtube(cfg, o, hoy, video, desde, red, titulo=None):
    """Short programado a la misma hora. Solo si el canal está autorizado (secretos en ~/.chollesla)."""
    if not (Path.home() / ".chollesla" / "youtube_token.json").exists() or not (AQUI / "youtube_api.py").exists():
        return
    local = datetime.strptime(desde, "%Y-%m-%d %H:%M")
    try:
        from zoneinfo import ZoneInfo
        cuando = local.replace(tzinfo=ZoneInfo("Europe/Madrid")).isoformat()
    except ImportError:
        cuando = local.astimezone().isoformat()
    desc = video.with_suffix(".txt")
    # 22/12: enlace a la web con utm_source=youtube, para contar en el panel las visitas que llegan de los Shorts
    web = re.search(r"https://\S+utm_source=facebook\S*", red["facebook"])
    web = web[0].replace("utm_source=facebook", "utm_source=youtube") if web else cfg["url"]
    desc.write_text(red["facebook"].replace("utm_source=facebook", "utm_source=youtube") if titulo else  # el de la web no lleva producto
                    f"👉 Ficha con fotos y precio: {web}\n\n" + red["tiktok"].replace(" (enlace en la bio)", "")
                    + f"\nhttps://www.amazon.es/dp/{o['asin']}?tag={cfg['tag_telegram']}\n", encoding="utf-8")
    titulo = (titulo or f"{o['nombre']} a {euros(o['ahora'])} solo hoy {hoy[8:10]}/{hoy[5:7]} #Shorts")[:99]
    r = subprocess.run([sys.executable, str(AQUI / "youtube_api.py"), "subir", str(video), "--titulo", titulo,
                        "--descripcion", str(desc), "--publicar-en", cuando, "--promocion", "--ia"])
    if r.returncode:
        print("youtube: no se ha podido subir", video.name)


def reel_espacio(carpeta, hoy):
    """22/12 (vic): el primer reel del día es el de la web («del espacio a la tienda») y sustituye a uno de producto.
    Lo deja hecho fabrica/espacio/diario.sh (recetas-telegram) en la carpeta; si no está, salen los de producto de siempre."""
    ficha = carpeta / "espacio.json"
    if not ficha.exists():
        return None
    e = json.loads(ficha.read_text(encoding="utf-8"))
    ficha.unlink()
    return e if e["fecha"] == hoy and (carpeta / "espacio.mp4").exists() else None


def leer_cola():
    ruta = AQUI / "reels" / "cola.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else []


def ids_recientes(dias):
    """ASIN usados en la cola en los últimos `dias` días (para no repetir producto)."""
    limite = (ahora_madrid() - timedelta(days=dias)).strftime("%Y-%m-%d")
    return {e["id"].rsplit("-", 1)[-1] for e in leer_cola() if e.get("desde", "") >= limite}


def ofertas_extra(sitio, hoy):
    """Productos de 20 € o más que no han salido en los últimos días: primero freidoras y hornos, luego el resto."""
    usados = ids_recientes(EXTRA["sin_repetir_dias"])
    lista = [o for o in ofertas(sitio, hoy) if o["ahora"] >= EXTRA["minimo"] and o["asin"] not in usados]
    if sitio == "recetas":
        cat = {p["a"]: p["c"] for p in datos("ofertas_recetas.json")["productos"]}
        lista.sort(key=lambda o: cat.get(o["asin"]) not in EXTRA["categorias"])  # estable: dentro, por descuento
    return lista


def recientes(hoy, dias=7):
    """ASIN que ya salieron en los reels automáticos (dia o extra) de los últimos `dias` días, hoy incluido."""
    desde = datetime.strptime(hoy, "%Y-%m-%d").toordinal() - dias
    asins = set()
    for e in leer_cola():
        m = re.match(r"(?:dia|extra)-(\d{4}-\d{2}-\d{2})-\d+-(\w+)$", e.get("id", ""))
        if m and datetime.strptime(m[1], "%Y-%m-%d").toordinal() >= desde:
            asins.add(m[2])
    return asins


def toca(sitio, tanda="dia"):
    """True si ya es la hora, hoy aún no se han generado y los precios de hoy ya están."""
    ahora = ahora_madrid()
    hoy = ahora.strftime("%Y-%m-%d")
    if tanda == "extra":
        if hoy < EXTRA["empieza"] or not EXTRA["desde_hora"] <= ahora.hour < EXTRA["horas"][0]:
            return False
        cola = leer_cola()
        if any(e["id"].startswith(f"extra-{hoy}") for e in cola):
            return False
        if sum(e["id"].startswith((f"dia-{hoy}", f"extra-{hoy}")) for e in cola) >= POR_DIA:
            return False  # 17/12: el día ya tiene sus 3 reels
        return bool(ofertas_extra(sitio, hoy)) or ahora.hour == EXTRA["horas"][0] - 1  # sin ofertas, sale al menos el de la web
    if hoy < "2026-12-13" or hoy > DIA_HASTA or (ahora.hour, ahora.minute) < (9, 20) or ahora.hour >= PRIMERA_HORA + CUANTOS:
        return False
    if any(e["id"].startswith(f"dia-{hoy}") for e in leer_cola()):
        return False
    if not fichas_de_hoy(hoy) and (ahora.hour, ahora.minute) < (9, 50):  # espera las fotos y características
        return False
    return bool(ofertas(sitio, hoy))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sitio", required=True, choices=SITIOS)
    p.add_argument("--toca", action="store_true")
    p.add_argument("--medios", help="carpeta donde dejar los vídeos; añade las entradas a la cola")
    p.add_argument("--prueba", help="carpeta para generar un solo vídeo sin tocar la cola")
    p.add_argument("--tanda", choices=("dia", "extra"), default="dia",
                   help="dia: (hasta el 17/12) 6 mayores descuentos de 10 a 15 h; extra: los 3 del día, 20 € o más, a las 19, 20 y 21 h")
    a = p.parse_args()
    extra = a.tanda == "extra"
    cfg = SITIOS[a.sitio]
    if a.toca:
        si = toca(a.sitio, a.tanda)
        print("si" if si else "no")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write(f"toca={'si' if si else 'no'}\n")
        return
    ahora = ahora_madrid()
    hoy = ahora.strftime("%Y-%m-%d")
    lista = ofertas_extra(a.sitio, hoy) if extra else ofertas(a.sitio, hoy)
    carpeta = Path(a.prueba or a.medios)
    espacio = reel_espacio(carpeta, hoy) if a.medios and extra else None
    if not lista and not espacio:
        raise SystemExit("No hay ofertas con fecha de hoy")
    ya = recientes(hoy)  # 15/12: primero los que no han salido esta semana; los repetidos solo de reserva
    lista = [o for o in lista if o["asin"] not in ya] + [o for o in lista if o["asin"] in ya]
    carpeta.mkdir(parents=True, exist_ok=True)
    fichas, web = fichas_de_hoy(hoy), web_tesla() if a.sitio == "tesla" else {}
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if clave:  # el motor de voz lee la clave de este archivo
        ruta = Path.home() / ".fabrica" / "gemini.txt"
        if not ruta.exists():
            ruta.parent.mkdir(exist_ok=True)
            ruta.write_text(clave, encoding="utf-8")
    total = EXTRA["cuantos"] if extra else CUANTOS
    cupo = 1 if a.prueba else total
    nuevas = []
    if espacio:
        id_, hora = f"extra-{hoy}-1-ESPACIO", max(EXTRA["horas"][0], ahora.hour + 1)
        video = (carpeta / "espacio.mp4").rename(carpeta / f"{id_}.mp4")
        nuevas.append(dict({"id": id_, "desde": f"{hoy} {hora:02d}:00",
                            "video": f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY', '')}/medios/{video.name}"}, **espacio["textos"]))
        subir_youtube(cfg, None, hoy, video, nuevas[0]["desde"], espacio["textos"], espacio["titulo"])
        print("hecho:", video.name, nuevas[0]["desde"])
    for o in lista[:total + 4]:  # de reserva, por si algún producto falla
        if len(nuevas) == cupo:
            break
        i = len(nuevas)
        id_ = f"{a.tanda}-{hoy}-{i + 1}-{o['asin']}"
        video = carpeta / f"{id_}.mp4"
        try:  # los extra cambian de gancho, voz y música respecto a los primeros del día
            red = montar_video(a.sitio, o, i + (3 if extra else 0), hoy, fichas.get(o["asin"], {}), web, video)
        except Exception as e:  # un producto que falle no deja el día sin los demás
            print(f"ERROR con {o['asin']}: {type(e).__name__}: {e}")
            continue
        url = f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY', '')}/medios/{video.name}"
        if extra:
            hora = max(EXTRA["horas"][i], ahora.hour + 1)
        else:
            hora = max(PRIMERA_HORA, ahora.hour + 1 if ahora.hour >= PRIMERA_HORA else PRIMERA_HORA) + i
        nuevas.append(dict({"id": id_, "desde": f"{hoy} {hora:02d}:00", "video": url}, **red))
        if a.medios:
            subir_youtube(cfg, o, hoy, video, nuevas[-1]["desde"], red)
        print("hecho:", video.name, nuevas[-1]["desde"], o["nombre"], f"-{o['pct']} %")
    if not nuevas:
        raise SystemExit("No se ha podido generar ningún vídeo")
    if a.medios:
        (AQUI / "reels").mkdir(exist_ok=True)
        (AQUI / "reels" / "cola.json").write_text(json.dumps(leer_cola() + nuevas, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
