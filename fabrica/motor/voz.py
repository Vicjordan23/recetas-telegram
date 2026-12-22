"""Voces: genera cada frase y calcula el tiempo de cada palabra.

Proveedores:
  gemini  una petición por voz y vídeo (clave gratuita en %USERPROFILE%\\.fabrica\\gemini.txt; nunca se imprime)
  edge    solo para BORRADORES: revisar.py no da por publicable un vídeo con esta voz

En el texto, {1948|mil novecientos cuarenta y ocho} se lee de la segunda forma y se ve «1948» en el subtítulo.
Los audios se guardan en videos/<nombre>/voz/ y solo se repiten si cambia el texto, la voz o el estilo.
"""
import array
import asyncio
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

import imageio_ffmpeg

SR = 24000
CLAVE = Path.home() / ".fabrica" / "gemini.txt"
MODELOS = ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts")  # el segundo, cuando el primero no puede
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
ACENTO = "Español de España, acento castellano, nunca latino. "
DOBLE = re.compile(r"\{([^|}]+)\|([^}]+)\}")


class ErrorVoz(Exception):
    pass


def hablado(texto):
    return DOBLE.sub(lambda m: m.group(2), texto)


def fichas(texto):
    """[(lo que se ve, número de palabras que se dicen)]"""
    sale, pos, pegar = [], 0, False
    for m in list(DOBLE.finditer(texto)) + [None]:
        tramo = texto[pos:m.start() if m else len(texto)]
        trozos = tramo.split()
        if pegar and trozos and not tramo[0].isspace():  # signo pegado al número: {5|cinco},
            sale[-1] = (sale[-1][0] + trozos.pop(0), sale[-1][1])
        sale += [(w, 1) for w in trozos]
        if m:
            antes = ""
            if trozos and not tramo[-1].isspace():  # «¿{5|cinco}»
                antes = sale.pop()[0]
            sale.append((antes + m.group(1).replace(" ", " "), len(m.group(2).split())))
            pos, pegar = m.end(), True
    return sale


def leer(ruta, ritmo=1.0):
    crudo = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(ruta), "-af", "atempo=%.3f" % ritmo,
                            "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], stdout=subprocess.PIPE, check=True).stdout
    return array.array("h", crudo)


def guardar(ruta, m):
    with wave.open(str(ruta), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(m.tobytes())


def silencios(m, minimo):
    """Silencios internos de más de `minimo` s, y principio y fin de la voz."""
    paso = SR // 100
    voz = [i for i in range(len(m) // paso) if max(abs(v) for v in m[i * paso:(i + 1) * paso]) > 500]
    rachas = []
    for i in voz:
        if rachas and i - rachas[-1][-1] <= 3:
            rachas[-1].append(i)
        else:
            rachas.append([i])
    voz = [i for r in rachas if len(r) > 4 for i in r]
    if not voz:
        raise ErrorVoz("el audio está vacío")
    sil = [(a / 100 + 0.01, b / 100) for a, b in zip(voz, voz[1:]) if (b - a) / 100 > minimo]
    return sil, voz[0] / 100, voz[-1] / 100 + 0.01


def trocear(m, textos):
    """Corta el audio en frases eligiendo los silencios que mejor cuadran con la longitud de cada texto."""
    sil, ini, fin = silencios(m, 0.15)
    n = len(textos)
    if n == 1:
        return [(ini, fin)]
    if len(sil) < n - 1:
        raise ErrorVoz("hay menos pausas (%d) que frases (%d)" % (len(sil), n))
    por_letra = (fin - ini - sum(b - a for a, b in sil)) / sum(len(t) for t in textos)
    cortes = [(ini, ini)] + sil + [(fin, fin)]
    acum = [0.0]
    for a, b in cortes[1:]:
        acum.append(acum[-1] + b - a)

    def coste(i, j, k):
        voz = cortes[j][0] - cortes[i][1] - (acum[j - 1] - acum[i])
        d = (voz - por_letra * len(textos[k])) / 0.4
        return d * d - (0 if j == len(cortes) - 1 else 6 * (cortes[j][1] - cortes[j][0]))

    mejor = {(0, 0): (0.0, [0])}
    for k in range(n):
        for j in range(1, len(cortes)):
            if (k == n - 1) != (j == len(cortes) - 1):
                continue
            op = [(mejor[(k, i)][0] + coste(i, j, k), mejor[(k, i)][1] + [j]) for i in range(j) if (k, i) in mejor]
            if op:
                mejor[(k + 1, j)] = min(op)
    camino = mejor[(n, len(cortes) - 1)][1]
    return [(cortes[i][1], cortes[j][0]) for i, j in zip(camino, camino[1:])]


def estimar(m, texto):
    """Tiempo de cada palabra: reparte la voz según las letras y ancla la puntuación a las pausas reales."""
    sil, ini, fin = silencios(m, 0.12)
    trozos = texto.split()
    peso = [len(w.strip("¿¡.,:;?!…")) + 1.5 for w in trozos]

    def repartir(p0, p1, a, b):
        tramos, x = [], a
        for s0, s1 in [s for s in sil if s[0] >= a - 0.01 and s[1] <= b + 0.01]:
            tramos.append((x, s0))
            x = s1
        tramos.append((x, b))
        voz = sum(y - x for x, y in tramos)

        def real(v, abre):
            for x, y in tramos:
                if v < y - x - 1e-6 or (not abre and v <= y - x + 1e-6):
                    return x + v
                v -= y - x
            return b

        total, v, sale = sum(peso[p0:p1]), 0.0, []
        for k in range(p0, p1):
            d = voz * peso[k] / total
            t0, t1 = real(v, True), real(v + d, False)
            sale.append((t0, max(0.08, t1 - t0)))
            v += d
        return sale

    anclas, usados, base = [(0, ini, ini)], set(), repartir(0, len(trozos), ini, fin)
    for k, w in enumerate(trozos[:-1]):
        if w[-1] not in ".,:;?!…":
            continue
        est = base[k][0] + base[k][1]
        cerca = [s for s in sil if s not in usados and s[0] > anclas[-1][2] and abs(s[0] - est) < 0.6]
        if cerca:
            s = max(cerca, key=lambda q: (q[1] - q[0]) - 0.3 * abs(q[0] - est))
            usados.add(s)
            anclas.append((k + 1, s[0], s[1]))
    anclas.append((len(trozos), fin, fin))
    sale = []
    for (p0, _, a), (p1, b, _) in zip(anclas, anclas[1:]):
        sale += repartir(p0, p1, a, b)
    return sale


def claves_gemini():
    """Claves de Gemini: la variable GEMINI_API_KEY (secreto de GitHub; varias separadas por comas o saltos de línea)
    o, en el PC, el archivo CLAVE (una por línea)."""
    texto = os.environ.get("GEMINI_API_KEY", "")
    if not texto.strip() and CLAVE.exists():
        texto = CLAVE.read_text(encoding="utf-8-sig")
    return texto.replace(",", " ").split()


def pedir_gemini(texto, voz, estilo):
    claves = claves_gemini()
    if not claves:
        raise ErrorVoz("falta la clave de Gemini (GEMINI_API_KEY o %s)" % CLAVE)
    cuerpo = {"input": [{"type": "user_input", "content": [{"type": "text", "text": texto, "annotations": [
                  {"type": "speech_metadata", "style": ACENTO + estilo}]}]}],
              "response_format": {"type": "audio"},
              "generation_config": {"speech_config": [{"voice": voz}]}}
    # 22/12/2026: la cuota es por clave y por modelo. Se prueban todas las claves con cada modelo y, si Google está saturado
    # o es el límite por minuto, se repite una vez tras un minuto antes de pasar a la voz de Edge. En total, 6 minutos.
    quedan, ultimo = [(m, k, c) for m in MODELOS for k, c in enumerate(claves)], None
    hasta = time.monotonic() + 360
    for vuelta in range(2):
        if vuelta and quedan:
            time.sleep(65)
        for combinacion in list(quedan):
            if time.monotonic() > hasta:
                break
            modelo, k, clave = combinacion
            pet = urllib.request.Request(URL, json.dumps(dict(cuerpo, model=modelo)).encode("utf-8"), {
                "Content-Type": "application/json", "x-goog-api-key": clave})
            try:
                with urllib.request.urlopen(pet, timeout=150) as r:
                    datos = json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                detalle = e.read().decode("utf-8", "replace")
                if "PerDay" in detalle if e.code == 429 else e.code < 500:
                    quedan.remove(combinacion)
                motivo = {400: "petición o clave no válida", 403: "clave sin permiso", 429: "límite gratuito agotado",
                          503: "servicio saturado"}.get(e.code, "error")
                ultimo = ErrorVoz("Gemini: %s (%d) [clave %d de %d, %s]" % (motivo, e.code, k + 1, len(claves), modelo))
            except (OSError, ValueError) as e:  # sin conexión, tiempo agotado o respuesta cortada
                ultimo = ErrorVoz("Gemini: sin respuesta (%s)" % type(e).__name__)
            else:
                for paso in datos.get("steps", []):
                    if paso.get("type") == "model_output":
                        for c in paso.get("content", []):
                            if c.get("type") == "audio" and c.get("data"):
                                print("  voz: clave %d, %s" % (k + 1, modelo))
                                return base64.b64decode(c["data"])
                ultimo = ErrorVoz("Gemini no devolvió audio")
            print("  %s" % ultimo)
    raise ultimo


HUECO = 0.35


def cortar_con_guia(m, nums, guia, ids):
    """Corta la toma y sitúa cada palabra comparándola con otra lectura del mismo texto de tiempos conocidos (la de edge,
    que no suena en el vídeo). Las pausas solas no bastan: Gemini no siempre respeta las largas.
    -> ([(inicio, fin, tiempos)], dudas)"""
    from alinear import mapa
    ref, lim = array.array("h", [0] * int(HUECO * SR)), []
    for i in nums:
        a = len(ref) / SR
        ref.extend(guia[i][0])
        lim.append((a, len(ref) / SR))
        ref.extend([0] * int(HUECO * SR))
    pasa, _ = mapa(ref, m)
    sil, ini, fin = silencios(m, 0.06)
    dudas, bordes = [], [(ini, ini)]
    for k in range(len(nums) - 1):
        a, b = pasa(lim[k][1] - 0.12), pasa(lim[k + 1][0] + 0.05)
        a, b = min(a, b), max(a, b)
        lejos = lambda s: max(0.0, s[0] - b, a - s[1])
        mejor = max(sil, key=lambda s: min(0.6, s[1] - s[0]) - 2 * lejos(s)) if sil else None
        if not mejor or lejos(mejor) > 0.2 or mejor[0] <= bordes[-1][1]:
            raise ErrorVoz("no encuentro la pausa entre «%s» y «%s»" % (ids[k], ids[k + 1]))
        if mejor[1] - mejor[0] < 0.1:
            dudas.append("corte dudoso entre «%s» y «%s»" % (ids[k], ids[k + 1]))
        bordes.append(mejor)
    bordes.append((fin, fin))
    sale = []
    for k, i in enumerate(nums):
        a, b = bordes[k][1], bordes[k + 1][0]
        desde, tiempos = max(0.0, a - 0.03), guia[i][1]
        if tiempos:
            inicios = [min(max(pasa(lim[k][0] + t), a), b - 0.06) - desde for t, _ in tiempos]
            finales = [min(max(pasa(lim[k][0] + t + d), a), b) - desde for t, d in tiempos]
            inicios[0] = a - desde
            for n in range(1, len(inicios)):
                inicios[n] = max(inicios[n], inicios[n - 1])
            tope = inicios[1:] + [b - desde]
            tiempos = [(x, max(0.06, min(y, z) - x)) for x, y, z in zip(inicios, finales, tope)]
        sale.append((desde, b + 0.1, tiempos))
    return sale, dudas


def con_gemini(guion, carpeta):
    """-> {n de línea: (audio, tiempos)}, peticiones hechas y dudas."""
    sale, peticiones, dudas = {}, 0, []
    for quien, v in guion["voces"].items():
        nums = [i for i, l in enumerate(guion["lineas"]) if l["voz"] == quien]
        if not nums:
            continue
        textos = [hablado(guion["lineas"][i]["texto"]) for i in nums]
        voz, estilo = v.get("gemini", "Charon"), v.get("estilo", "Voz natural y cercana.")
        todo = " <long pause> ".join(textos)
        huella = hashlib.sha1("|".join((MODELOS[0], voz, estilo, todo)).encode("utf-8")).hexdigest()[:10]
        ruta = carpeta / ("gemini-%s-%s.wav" % (quien, huella))
        if not ruta.exists():
            ruta.write_bytes(pedir_gemini(todo, voz, estilo))
            peticiones += 1
        m, ids = leer(ruta, v.get("ritmo", 1.08)), [guion["lineas"][i]["id"] for i in nums]
        try:
            guia = con_edge(guion, carpeta, nums)[0]
        except ErrorVoz as e:
            guia = None
            dudas.append("cortes de «%s» sin comprobar (%s)" % (quien, e))
        if guia:
            trozos, d = cortar_con_guia(m, nums, guia, ids)
            dudas += d
        else:
            trozos = [(max(0, a - 0.03), b + 0.1, None) for a, b in trocear(m, textos)]
        for i, (a, b, tiempos) in zip(nums, trozos):
            sale[i] = (m[int(a * SR):int(b * SR)], tiempos)
    return sale, peticiones, dudas


async def _edge(texto, voz, v):
    import edge_tts
    audio, marcas = b"", []
    com = edge_tts.Communicate(texto, voz, rate=v.get("rate", "+10%"), pitch=v.get("pitch", "+0Hz"), boundary="WordBoundary")
    async for c in com.stream():
        if c["type"] == "audio":
            audio += c["data"]
        elif c["type"] == "WordBoundary":
            marcas.append([c["offset"] / 1e7, c["duration"] / 1e7, c["text"]])
    return audio, marcas


def con_edge(guion, carpeta, solo=None):
    sale, peticiones = {}, 0
    for i, l in enumerate(guion["lineas"]):
        if solo is not None and i not in solo:
            continue
        v = guion["voces"][l["voz"]]
        voz, texto = v.get("edge", "es-ES-AlvaroNeural"), hablado(l["texto"])
        huella = hashlib.sha1("|".join((voz, v.get("rate", ""), v.get("pitch", ""), texto)).encode("utf-8")).hexdigest()[:10]
        mp3, js = carpeta / ("edge-%s.mp3" % huella), carpeta / ("edge-%s.json" % huella)
        if not (mp3.exists() and js.exists()):
            try:
                audio, marcas = asyncio.run(_edge(texto, voz, v))
            except Exception as e:  # la librería lanza tipos muy distintos (red, servidor, formato)
                raise ErrorVoz("edge-tts: %s" % e)
            mp3.write_bytes(audio)
            js.write_text(json.dumps(marcas, ensure_ascii=False), encoding="utf-8")
            peticiones += 1
        marcas, m = json.loads(js.read_text(encoding="utf-8")), leer(mp3)
        ini = max(0.0, marcas[0][0] - 0.04) if marcas else 0.0
        _, _, fin = silencios(m, 0.15)
        tiempos = [(a - ini, d) for a, d, _ in marcas] if len(marcas) == len(texto.split()) else None
        sale[i] = (m[int(ini * SR):int((fin + 0.1) * SR)], tiempos)
    return sale, peticiones, []


def generar(guion, carpeta, build, proveedor="auto"):
    """Crea build/voz/NN.wav y build/voz.json. Devuelve el resumen."""
    carpeta.mkdir(parents=True, exist_ok=True)
    (build / "voz").mkdir(parents=True, exist_ok=True)
    orden = {"auto": ["gemini", "edge"]}.get(proveedor, [proveedor])
    for nombre in orden:
        try:
            audios, peticiones, raras = {"gemini": con_gemini, "edge": con_edge}[nombre](guion, carpeta)
            break
        except ErrorVoz as e:
            print("  voz %s no disponible: %s" % (nombre, e))
    else:
        sys.exit("No se ha podido generar la voz.")
    t, lineas = 0.1, []
    for i, l in enumerate(guion["lineas"]):
        m, tiempos = audios[i]
        guardar(build / "voz" / ("%02d.wav" % i), m)
        d, texto = len(m) / SR, hablado(l["texto"])
        tiempos = tiempos or estimar(m, texto)
        palabras, k = [], 0
        for visto, n in fichas(l["texto"]):
            tramo = tiempos[k:k + n]
            palabras.append({"t": round(t + tramo[0][0], 3), "d": round(tramo[-1][0] + tramo[-1][1] - tramo[0][0], 3), "w": visto})
            k += n
        if k != len(tiempos):
            sys.exit("Línea %s: no cuadran las palabras (%d y %d)" % (l["id"], k, len(tiempos)))
        ritmo = len(texto) / d
        if not 9 <= ritmo <= 24:
            raras.append("%s (%.1f letras/s)" % (l["id"], ritmo))
        lineas.append({"id": l["id"], "voz": l["voz"], "t0": round(t, 3), "t1": round(t + d, 3), "palabras": palabras, "n": len(texto.split())})
        t += d + l.get("pausa", 0.12)
    datos = {"proveedor": nombre, "borrador": nombre == "edge" and not os.environ.get("VOZ_EDGE_FINAL"), "peticiones": peticiones, "frases_raras": raras,
             "fin": round(t, 3), "lineas": lineas}
    (build / "voz.json").write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return datos
