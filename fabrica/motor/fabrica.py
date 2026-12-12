"""Fábrica de Shorts: de guion.json a vídeo revisado. Funciona con Python 3.7 o posterior, Node 22 o posterior y Chrome.

  py motor/fabrica.py preparar                 instala lo necesario en este PC (se puede repetir)
  py motor/fabrica.py comprobar <nombre>       revisa el guion sin gastar nada
  py motor/fabrica.py fotos <nombre>           voz + una foto por plano (hoja.jpg) + avisos de encuadre
  py motor/fabrica.py video <nombre>           voz + sonido + vídeo + revisión automática
  py motor/fabrica.py consumo <nombre> <momento> <% de 5 h> <% semanal>   apunta el gasto de Claude

Opción: --voz gemini|edge (sin ella: Gemini y, si no se puede, edge como borrador no publicable).
Si un vídeo es publicable, queda con sus textos en PUBLICAR/ y ya no se rehace.
El guion y las medidas están en videos/<nombre>/; lo temporal, en %USERPROFILE%/proyectos/fabrica_build/<nombre>/.
"""
import sys
sys.dont_write_bytecode = True  # sin archivos temporales en Drive
import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

MOTOR = Path(__file__).resolve().parent
RAIZ = MOTOR.parent
VIDEOS = RAIZ / "videos"
PUBLICAR = RAIZ / "PUBLICAR"
BASE = Path.home() / "proyectos" / "fabrica_build"
FPS, MAXIMO = 30, 60.0
CHROMES = ("C:/Program Files/Google/Chrome/Application/chrome.exe",
           "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
           str(Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"))


def leer_json(ruta, defecto=None):
    if not ruta.exists():
        return defecto
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit("%s no es un JSON válido: %s" % (ruta.name, e))


def varios(x):
    return x if isinstance(x, list) else [] if x is None else [x]


def escribir_json(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- preparar
def preparar():
    faltan = []
    node, npm = shutil.which("node"), shutil.which("npm")
    if not node or not npm:
        faltan.append("Node.js 22 o posterior (winget install OpenJS.NodeJS.LTS)")
    elif int(subprocess.run([node, "--version"], stdout=subprocess.PIPE).stdout.decode().strip().lstrip("v").split(".")[0]) < 22:
        faltan.append("una versión de Node.js igual o posterior a la 22")
    if not any(Path(c).exists() for c in CHROMES):
        faltan.append("Google Chrome (winget install Google.Chrome)")
    if faltan:
        sys.exit("Falta instalar:\n- " + "\n- ".join(faltan))
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(MOTOR / "requisitos.txt")], check=True)
    BASE.mkdir(parents=True, exist_ok=True)
    shutil.copy2(str(MOTOR / "package.json"), str(BASE / "package.json"))
    subprocess.run([npm, "install", "--prefer-offline", "--no-audit", "--no-fund", "--loglevel", "error"], cwd=str(BASE), check=True)
    from voz import CLAVE
    print("Listo. Trabajo en:", BASE)
    print("Clave de Gemini:", "guardada" if CLAVE.exists() else "falta (solo se podrán hacer borradores)")


# ---------------------------------------------------------------- comprobar
def comprobar(g, nombre):
    """-> (errores, avisos)"""
    from sonido import EFECTOS, ESTILOS
    from voz import fichas, hablado
    nombres = leer_json(MOTOR / "nombres.json", {})
    e, a = [], []
    for k in ("titulo", "tema", "estructura", "voces", "personajes", "decorados", "lineas", "descripcion", "datos", "musica"):
        if k not in g:
            e.append("falta «%s»" % k)
    if e:
        return e, a

    def uno(valor, lista, donde):
        for v in varios(valor):
            if lista and v not in lista:
                e.append("%s: «%s» no existe" % (donde, v))

    if not 5 <= len(g["titulo"]) <= 90:
        e.append("el título debe tener entre 5 y 90 letras")
    if g["tema"] not in ("curiosidad", "historia", "humor"):
        e.append("tema: curiosidad, historia o humor")
    if g["tema"] != "humor" and len(g["datos"]) < 3:
        e.append("hacen falta al menos 3 datos con sus fuentes")
    for d in g["datos"]:
        if len({urlparse(u).netloc.replace("www.", "") for u in d.get("fuentes", [])}) < 2:
            e.append("menos de 2 webs distintas para: " + d.get("dato", "?")[:70])
    for n, p in g["personajes"].items():
        uno((p.get("pelo") or {}).get("tipo"), nombres.get("pelos"), n + ", pelo")
        uno((p.get("gorro") or {}).get("tipo"), nombres.get("gorros"), n + ", gorro")
        uno(p.get("ropa"), nombres.get("ropas"), n + ", ropa")
        for c in ("cuerpo", "piel", "cuerpo2"):
            if c in p and not re.match(r"^#[0-9a-fA-F]{6}$", p[c]):
                e.append("%s: %s debe ser un color #rrggbb" % (n, c))
    for n, d in g["decorados"].items():
        if d.get("tipo") not in ("interior", "exterior", "escenario"):
            e.append("decorado %s: tipo interior, exterior o escenario (todos son 3D)" % n)
        elif d["tipo"] == "escenario":
            uno(d.get("patron"), ["rayos", "puntos", "cuadricula", "ondas"], n + ", patrón")
        else:
            uno(d.get("patron"), nombres.get("patrones"), n + ", patrón")
        for m in d.get("piezas", []):
            uno(m if isinstance(m, str) else m[0] if isinstance(m, list) else m.get("es"), nombres.get("piezas"), "decorado " + n)
        for f in varios(d.get("fondo")):
            uno(f if isinstance(f, str) else f[0], nombres.get("fondos"), "decorado " + n)
    for m in g["musica"]:
        uno(m.get("estilo"), list(ESTILOS), "música")
    ids, palabras, hay = set(), 0, False
    for l in g["lineas"]:
        if l["id"] in ids:
            e.append("línea repetida: " + l["id"])
        ids.add(l["id"])
        uno(l["voz"], list(g["voces"]), l["id"] + ", voz")
        palabras += len(hablado(l["texto"]).split())
        if re.search(r"\d", hablado(l["texto"])):
            e.append("%s: escribe los números así: {1948|mil novecientos cuarenta y ocho}" % l["id"])
        fichas(l["texto"])
        for i, p in enumerate(l.get("planos", [])):
            donde = "%s, plano %d" % (l["id"], i + 1)
            hay = True
            uno(p.get("decorado"), list(g["decorados"]), donde)
            cam = p.get("camara")
            uno(cam if isinstance(cam, str) else (cam or {}).get("plano"), nombres.get("camaras"), donde)
            for x in p.get("actores", []):
                uno(x.get("quien"), list(g["personajes"]), donde)
                for y in [x] + x.get("cambios", []):
                    uno(y.get("cara"), nombres.get("caras"), donde)
                    uno(y.get("pose"), nombres.get("poses"), donde)
            for x in p.get("efectos", []):
                uno(x if isinstance(x, str) else x.get("tipo"), nombres.get("efectos"), donde)
            for x in p.get("sonidos", []):
                uno(x if isinstance(x, str) else x.get("tipo"), list(EFECTOS), donde)
    if not hay or not g["lineas"][0].get("planos"):
        e.append("la primera línea necesita al menos un plano")
    for n in usados(g):
        if n not in g.get("objetos", {}) and not (MOTOR / "objetos" / (n + ".svg")).exists():
            e.append("objeto sin dibujo: " + n)
    if not 60 <= palabras <= 185:
        a.append("%d palabras (lo normal: 110-165)" % palabras)
    # variedad: compara con los 3 vídeos anteriores
    otros = [leer_json(r) for r in VIDEOS.glob("[a-z0-9]*/guion.json") if r.parent.name != nombre]
    otros = sorted((o for o in otros if o.get("fecha", "") <= g.get("fecha", "9999")), key=lambda o: o.get("fecha", ""))[-3:]
    for o in otros:
        if o["estructura"] == g["estructura"]:
            a.append("misma estructura que «%s»" % o["titulo"])
        if set(json.dumps(p, sort_keys=True) for p in o["personajes"].values()) & set(json.dumps(p, sort_keys=True) for p in g["personajes"].values()):
            a.append("personaje repetido de «%s»" % o["titulo"])
        if {v.get("gemini") for v in o["voces"].values()} == {v.get("gemini") for v in g["voces"].values()}:
            a.append("mismas voces que «%s»" % o["titulo"])
        if o["musica"][0]["estilo"] == g["musica"][0]["estilo"]:
            a.append("misma música inicial que «%s»" % o["titulo"])
    return e, a


def usados(g):
    sale = set()
    for l in g["lineas"]:
        for p in l.get("planos", []):
            sale |= {o["que"] for o in p.get("objetos", [])} | {x["lleva"] for x in p.get("actores", []) if x.get("lleva")}
    return sale


# ---------------------------------------------------------------- tiempos
def limpia(w):
    return re.sub(r"[¿?¡!.,:;…«»\"()]", "", w).replace("\u00a0", " ").lower()


def cuando(valor, linea, defecto):
    """None -> defecto; número -> segundos desde el inicio de la frase; «palabra», «palabra#2» o «palabra+0.3»."""
    if valor is None:
        return defecto
    if isinstance(valor, (int, float)):
        return linea["t0"] + valor
    m = re.match(r"^(.+?)(?:#(\d+))?(?:([+-]\d*\.?\d+))?$", valor)
    halladas = [p for p in linea["palabras"] if limpia(p["w"]) == limpia(m.group(1))]
    n = int(m.group(2) or 1)
    if len(halladas) < n:
        sys.exit("Línea %s: no encuentro la palabra «%s»" % (linea["id"], valor))
    return max(0.0, halladas[n - 1]["t"] + float(m.group(3) or 0))


ENTRADAS = re.compile(r"^(entra_|cae$|aparece$|sube$|desmaya$|sale_|cruza_|corre_|camina_|despega$|crece$|encoge$|desaparece$)")


def montar(g, voz, build):
    planos, previo = [], None
    for i, l in enumerate(voz["lineas"]):
        for j, orig in enumerate(g["lineas"][i].get("planos", [])):
            p = copy.deepcopy(orig)
            inicio = 0.0 if not planos else l["t0"] - 0.05
            p["t"] = round(inicio if j == 0 and "desde" not in p else cuando(p.get("desde"), l, None if j else inicio) or 0, 3)
            if j and "desde" not in orig:
                sys.exit("Línea %s, plano %d: falta «desde»" % (l["id"], j + 1))
            if planos and p["t"] <= planos[-1]["t"]:
                sys.exit("Línea %s, plano %d: empieza antes que el anterior" % (l["id"], j + 1))
            p["linea"] = l["id"]
            p.setdefault("decorado", previo and previo["decorado"])
            if not p["decorado"]:
                sys.exit("El primer plano necesita decorado")
            for tipo, clave in (("actores", "quien"), ("objetos", "que")):
                propios = p.get(tipo, [])
                for x in propios:
                    x["t"] = round(cuando(x.pop("desde", None), l, p["t"]), 3)
                    if "hasta" in x:
                        x["hasta"] = round(cuando(x["hasta"], l, None), 3)
                    for c in x.get("cambios", []):
                        c["t"] = round(cuando(c.pop("desde", None), l, p["t"]), 3)
                if p.get("sigue") and previo:
                    fuera, base = set(p.get("fuera", [])), []
                    for x in copy.deepcopy(previo.get(tipo, [])):
                        if x[clave] in fuera or x.get("hasta"):
                            continue
                        for c in x.pop("cambios", []):
                            x.update({k: v for k, v in c.items() if k != "t"})
                        x["anim"] = [y for y in varios(x.get("anim")) if not ENTRADAS.match(y)]
                        x["t"] = p["t"]
                        nuevo = next((y for y in propios if y[clave] == x[clave]), None)
                        if nuevo:
                            propios.remove(nuevo)
                            x.update(nuevo)
                        base.append(x)
                    propios = base + propios
                p[tipo] = propios
            for tipo in ("rotulos", "efectos", "sonidos"):
                sale = []
                for x in p.get(tipo, []):
                    x = {"tipo": x} if isinstance(x, str) else x
                    x["t"] = round(cuando(x.pop("desde", None), l, p["t"]), 3)
                    if "hasta" in x:
                        x["hasta"] = round(cuando(x["hasta"], l, None), 3)
                    sale.append(x)
                p[tipo] = sale
            planos.append(p)
            previo = p
    por_id = {l["id"]: l for l in voz["lineas"]}
    musica = [{"t": 0.0 if k == 0 else round(cuando(m.get("desde"), por_id[m["linea"]], por_id[m["linea"]]["t0"] - 0.05), 3),
               "estilo": m["estilo"], "vol": m.get("vol", 1.0)} for k, m in enumerate(g["musica"])]
    objetos = {}
    for n in usados(g):
        propio = g.get("objetos", {}).get(n)
        objetos[n] = propio or (MOTOR / "objetos" / (n + ".svg")).read_text(encoding="utf-8")
    tl = {"fps": FPS, "dur": round(voz["fin"] + g.get("cola", 0.5), 3), "lineas": voz["lineas"], "planos": planos, "musica": musica,
          "semilla": int(hashlib.sha1(g["titulo"].encode("utf-8")).hexdigest()[:6], 16), "objetos": objetos,
          **{k: g[k] for k in ("personajes", "decorados", "voces", "subtitulos", "fuente", "firma") if k in g}}
    (build / "web").mkdir(parents=True, exist_ok=True)
    escribir_json(build / "web" / "timeline.json", tl)
    return tl


# ---------------------------------------------------------------- fotos, vídeo y revisión
def nodo(build, *args):
    import imageio_ffmpeg
    env = dict(os.environ, FFMPEG=imageio_ffmpeg.get_ffmpeg_exe())
    r = subprocess.run(["node", str(MOTOR / "render.js"), str(build)] + list(args), env=env)
    if r.returncode:
        sys.exit("El render ha fallado (código %d)" % r.returncode)


def hoja(build, destino, columnas=8, ancho=216):
    from PIL import Image, ImageDraw
    fotos = sorted((build / "fotos").glob("f*.jpg"))
    tiempos = leer_json(build / "fotos" / "tiempos.json", [])
    alto = ancho * 16 // 9
    filas = (len(fotos) + columnas - 1) // columnas
    im = Image.new("RGB", (columnas * (ancho + 4), filas * (alto + 4)), "#ff00ff")
    for i, f in enumerate(fotos):
        x = Image.open(str(f)).resize((ancho, alto), Image.LANCZOS)
        d = ImageDraw.Draw(x)
        d.rectangle((0, 0, 62, 13), fill="black")
        d.text((3, 1), "%d  %.1fs" % (i + 1, tiempos[i] if i < len(tiempos) else 0), fill="white")
        im.paste(x, ((i % columnas) * (ancho + 4), (i // columnas) * (alto + 4)))
    im.save(str(destino), quality=86)


def entregar(g, nombre, video):
    """Deja el vídeo y sus textos en PUBLICAR/ y guarda los dibujos nuevos en el catálogo."""
    PUBLICAR.mkdir(exist_ok=True)
    shutil.copy2(str(video), str(PUBLICAR / (nombre + ".mp4")))
    descripcion = g["descripcion"].strip()
    (PUBLICAR / (nombre + ".txt")).write_text("\n".join([
        "YOUTUBE", "Título: " + g["titulo"], "", "Descripción:", descripcion, "", "-" * 40,
        "TIKTOK, INSTAGRAM Y FACEBOOK", g["titulo"], descripcion.split("\n")[0], " ".join(re.findall(r"#\w+", descripcion)), "",
        "Al publicar: marca «contenido generado por IA» en TikTok e Instagram.",
        "No es publicidad: no marques «contenido de marca» ni «promoción de pago».", ""]), encoding="utf-8")
    for n, svg in g.get("objetos", {}).items():
        if not (MOTOR / "objetos" / (n + ".svg")).exists():
            (MOTOR / "objetos" / (n + ".svg")).write_text(svg, encoding="utf-8")


def bloquear(build):
    """Impide dos trabajos a la vez con el mismo vídeo: mezclarían sus archivos."""
    import atexit
    cerrojo = build / "en_marcha.txt"
    if cerrojo.exists() and time.time() - cerrojo.stat().st_mtime > 1200:
        cerrojo.unlink()  # resto de un trabajo interrumpido hace más de 20 minutos
    try:
        os.close(os.open(str(cerrojo), os.O_CREAT | os.O_EXCL))
    except OSError:
        sys.exit("Ya hay otro trabajo en marcha con este vídeo. Espera a que acabe (si se interrumpió, el bloqueo caduca a los 20 minutos).")
    atexit.register(lambda: cerrojo.exists() and cerrojo.unlink())


def revisar(video, build, voz, avisos, errores_guion):
    """Control automático. Devuelve {publicable, fallos, medidas}."""
    import imageio_ffmpeg
    import numpy as np
    ff = imageio_ffmpeg.get_ffmpeg_exe()

    def correr(*a):
        p = subprocess.run([ff, "-hide_banner"] + list(a), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return p.stdout, p.stderr.decode("utf-8", "replace")

    fallos, m = [], {}
    _, info = correr("-i", str(video))
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    m["duracion"] = round(int(dur.group(1)) * 3600 + int(dur.group(2)) * 60 + float(dur.group(3)), 2) if dur else 0
    m["tamano_mb"] = round(video.stat().st_size / 1e6, 1)
    if "1080x1920" not in info or "30 fps" not in info:
        fallos.append("no es 1080x1920 a 30 fps")
    if "Audio: aac" not in info:
        fallos.append("falta el audio")
    if not 15 <= m["duracion"] <= MAXIMO:
        fallos.append("dura %.1f s (máximo %d)" % (m["duracion"], MAXIMO))
    crudo, _ = correr("-v", "error", "-i", str(video), "-vf", "scale=90:160", "-pix_fmt", "gray", "-f", "rawvideo", "-")
    f = np.frombuffer(crudo, np.uint8).reshape(-1, 160, 90)
    luz = f.mean(axis=(1, 2))
    dif = np.array([np.abs(f[i + 1].astype(np.int16) - f[i]).mean() for i in range(len(f) - 1)])
    m["negros"], m["quemados"] = int((luz < 8).sum()), int((luz > 235).sum())
    if m["negros"] > 6:
        fallos.append("%d fotogramas negros" % m["negros"])
    if m["quemados"] > 30:
        fallos.append("%d fotogramas casi blancos" % m["quemados"])
    racha, quietos = 0, []
    for i, d in enumerate(dif):
        racha = racha + 1 if d < 0.05 else 0
        if racha == FPS:
            quietos.append(round((i - FPS + 1) / FPS, 1))
    if quietos:
        fallos.append("imagen congelada en: %s" % quietos)
    _, vol = correr("-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-")
    lufs, pico = re.findall(r"I:\s+(-?[\d.]+) LUFS", vol), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", vol)
    m["lufs"], m["pico"] = float(lufs[-1]) if lufs else None, float(pico[-1]) if pico else None
    if m["lufs"] is None or not -16.5 <= m["lufs"] <= -12.5:
        fallos.append("volumen fuera de rango: %s LUFS" % m["lufs"])
    if m["pico"] is None or m["pico"] > -0.3:
        fallos.append("el audio satura: %s dB" % m["pico"])
    _, sil = correr("-i", str(video), "-af", "silencedetect=n=-40dB:d=0.9", "-f", "null", "-")
    sil = [x for x in re.findall(r"silence_start: ([\d.]+)", sil) if float(x) < m["duracion"] - 1.2]
    if sil:
        fallos.append("silencios largos en: %s" % sil)
    from sonido import comprobar_voz
    malas, m["parecido_voz"], m["claridad_voz_db"] = comprobar_voz(video, build, ff)
    fallos += malas
    m["palabras_por_segundo"] = round(sum(l["n"] for l in voz["lineas"]) / voz["fin"], 2)
    if not 1.9 <= m["palabras_por_segundo"] <= 3.9:
        fallos.append("ritmo de voz raro: %s palabras/s" % m["palabras_por_segundo"])
    fallos += ["voz: " + x for x in voz["frases_raras"]] + ["guion: " + x for x in errores_guion]
    if voz["borrador"]:
        fallos.append("BORRADOR: voz provisional, no se puede publicar")
    return {"publicable": not fallos, "fallos": fallos, "avisos": avisos, "medidas": m}  # el encuadre solo avisa


def main():
    args = sys.argv[1:]
    proveedor = "auto"
    if "--voz" in args:
        i = args.index("--voz")
        proveedor = args[i + 1]
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    if args[0] == "preparar":
        return preparar()
    if len(args) < 2 or not re.match(r"^[a-z0-9_-]+$", args[1]):
        sys.exit(__doc__)
    orden, nombre = args[:2]
    carpeta, build = VIDEOS / nombre, BASE / nombre
    g = leer_json(carpeta / "guion.json")
    if not g:
        sys.exit("No existe %s" % (carpeta / "guion.json"))
    medidas = leer_json(carpeta / "medidas.json", {})
    if orden == "consumo":
        medidas.setdefault("claude", {})[args[2]] = {"5h": float(args[3]), "semana": float(args[4]), "hora": time.strftime("%Y-%m-%d %H:%M")}
        return escribir_json(carpeta / "medidas.json", medidas)
    if orden in ("fotos", "video") and (PUBLICAR / (nombre + ".mp4")).exists():
        sys.exit("Este vídeo ya está terminado y no se rehace (norma de Vic). Haz uno nuevo.")
    errores, avisos = comprobar(g, nombre)
    for x in avisos:
        print("aviso:", x)
    if errores:
        sys.exit("ERRORES en el guion:\n- " + "\n- ".join(errores))
    if orden == "comprobar":
        return print("Guion correcto.")
    if orden not in ("fotos", "video"):
        sys.exit(__doc__)

    if not (BASE / "node_modules").exists():
        sys.exit("Falta preparar este PC: py motor/fabrica.py preparar")
    build.mkdir(parents=True, exist_ok=True)
    bloquear(build)
    tiempos, reloj = {}, [time.time()]

    def paso(x):
        tiempos[x] = round(time.time() - reloj[0], 1)
        reloj[0] = time.time()

    import sonido
    import voz as modulo_voz
    v = modulo_voz.generar(g, carpeta / "voz", build, proveedor)
    paso("voz")
    tl = montar(g, v, build)
    print("voz %s%s · %.1f s · %d planos" % (v["proveedor"], " (BORRADOR)" if v["borrador"] else "", tl["dur"], len(tl["planos"])))
    if tl["dur"] > MAXIMO:
        sys.exit("Dura %.1f s: acorta el guion (máximo %d s)" % (tl["dur"], MAXIMO))
    nodo(build, "--fotos", "planos")
    hoja(build, carpeta / "hoja.jpg")
    paso("fotos")
    encuadre = leer_json(build / "avisos.json", [])
    for x in encuadre:
        print("encuadre:", x)
    if orden == "video":
        print("sonidos:", sonido.mezclar(build))
        import imageio_ffmpeg
        malas = sonido.comprobar_voz(build / "audio.wav", build, imageio_ffmpeg.get_ffmpeg_exe())[0]
        if malas:  # así no se gasta un render en un vídeo que no saldría publicable
            sys.exit("NO SE HA RENDERIZADO. Antes hay que corregir el sonido:\n- " + "\n- ".join(malas))
        paso("sonido")
        nodo(build, "--salida", str(build / "video.mp4"))
        paso("render")
        rev = revisar(build / "video.mp4", build, v, encuadre, [])
        if rev["publicable"]:
            entregar(g, nombre, build / "video.mp4")
        paso("revision")
        escribir_json(carpeta / "revision.json", rev)
        print(json.dumps(rev["medidas"], ensure_ascii=False))
        print("PUBLICABLE: está en PUBLICAR/" if rev["publicable"] else "NO PUBLICABLE:\n- " + "\n- ".join(rev["fallos"]))
    medidas.setdefault("rondas", []).append({"orden": orden, "pc": os.environ.get("COMPUTERNAME", "?"), "voz": v["proveedor"],
                                             "peticiones_voz": v["peticiones"], "segundos": tiempos, "hora": time.strftime("%Y-%m-%d %H:%M")})
    escribir_json(carpeta / "medidas.json", medidas)
    print("segundos:", tiempos)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    main()
