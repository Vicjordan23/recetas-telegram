#!/usr/bin/env python3
"""Reels diarios de chollos (12/12/2026, Vic): los 6 mayores descuentos del día, de 10:00 a 15:00, uno por hora.

Sirve para los dos repos (mismo archivo): `--sitio tesla` (tesla-telegram) o `--sitio recetas` (recetas-telegram).
Solo genera y apunta en la cola `reels/cola.json`; publican publicar_reels.py (FB e IG) y publicar_tiktok.py.

    python3 reels_dia.py --sitio tesla --toca        dice si toca generar hoy (para el workflow)
    python3 reels_dia.py --sitio tesla --medios DIR  genera los vídeos en DIR y añade las entradas a la cola
    python3 reels_dia.py --sitio tesla --prueba DIR  genera 1 vídeo en DIR sin tocar la cola

Voz: Gemini TTS (la de Google AI Studio) si existe GEMINI_API_KEY; si no, o si se agota la cuota, edge-tts.
"""
import argparse
import asyncio
import base64
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import wave
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/Vicjordan23/tesla-telegram/main/"
CUANTOS = 6
PRIMERA_HORA = 10
W, H, FPS = 1080, 1920, 30
ROJO, VERDE, TG, BLANCO, NEGRO, AMARILLO = (220, 28, 36), (22, 138, 60), (34, 158, 217), (255, 255, 255), (12, 12, 14), (255, 208, 0)
AVISO = "En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos."

SITIOS = {
    "tesla": {
        "web": "chollesla.es", "url": "https://chollesla.es", "canal": "t.me/teslaaccesorios", "arroba": "@teslaaccesorios",
        "dicho": "chollesla punto es", "etiqueta": "CHOLLO DE HOY", "voz_gemini": "Puck", "voz_edge": "es-ES-AlvaroNeural",
        "tags": {"facebook": "teslafacebook-21", "instagram": "teslainstagram-21", "tiktok": "teslaaccesorios-21", "telegram": "teslaaccesorios-21"},
        "hashtags": "#Tesla #AccesoriosTesla #Model3 #ModelY #publi",
        "ganchos": ["¿Aún no lo llevas en tu Tesla?", "Tu Tesla lo está pidiendo", "Mira lo que ha bajado hoy",
                    "Si tienes un Tesla, para", "Esto hoy cuesta menos", "El capricho de hoy para tu Tesla"],
        "serif": False,
    },
    "recetas": {
        "web": "recetasdeairfryer.com", "url": "https://recetasdeairfryer.com", "canal": "t.me/recetasdeairfryer_es",
        "arroba": "@recetasdeairfryer_es", "dicho": "recetas de airfryer punto com", "etiqueta": "OFERTA DE HOY",
        "voz_gemini": "Aoede", "voz_edge": "es-ES-ElviraNeural",
        "tags": {"facebook": "freidoras002-21", "instagram": "freidoras002-21", "tiktok": "freidoras002-21", "telegram": "freidorastelegram-21"},
        "hashtags": "#airfryer #freidoradeaire #recetasairfryer #ofertas #publi",
        "ganchos": ["¿Cocinar sin aceite por menos?", "Tu cocina te lo va a agradecer", "Mira lo que ha bajado hoy",
                    "Si tienes airfryer, para", "Esto hoy cuesta menos", "La oferta rica de hoy"],
        "serif": True,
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
    t = re.split(r"\s[-–|:]\s|,|\(|\[", titulo)[0].strip()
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


# ---------------------------------------------------------------- audio
def duracion(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def voz_gemini(texto, voz, destino):
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        return False
    cuerpo = json.dumps({
        "contents": [{"parts": [{"text": "Locución de anuncio en español de España, cercana, con energía y ritmo ágil:\n" + texto}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}},
    }).encode()
    for modelo in ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        try:
            req = urllib.request.Request(url, cuerpo, {"Content-Type": "application/json", "x-goog-api-key": clave})
            with urllib.request.urlopen(req, timeout=180) as r:
                parte = json.loads(r.read())["candidates"][0]["content"]["parts"][0]["inlineData"]
            audio = base64.b64decode(parte["data"])
            if audio[:4] == b"RIFF":
                Path(destino).write_bytes(audio)
            else:  # PCM de 16 bits
                hz = int(re.search(r"rate=(\d+)", parte.get("mimeType", "")).group(1)) if "rate=" in parte.get("mimeType", "") else 24000
                with wave.open(str(destino), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(hz)
                    w.writeframes(audio)
            print("voz: Gemini", modelo)
            return True
        except Exception as e:  # cuota agotada, modelo retirado...: se prueba el siguiente y luego edge-tts
            print(f"voz: {modelo} no ha podido ({type(e).__name__} {getattr(e, 'code', '')})")
    return False


def locutar(cfg, texto, tmp):
    wav = Path(tmp) / "voz.wav"
    if voz_gemini(texto, cfg["voz_gemini"], wav):
        return wav
    import edge_tts
    mp3 = Path(tmp) / "voz.mp3"
    asyncio.run(edge_tts.Communicate(texto, cfg["voz_edge"], rate="+15%").save(str(mp3)))
    print("voz: edge-tts")
    return mp3


# ---------------------------------------------------------------- imagen
def fuente(n, serif=False):
    candidatas = (["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf"] if serif else
                  ["/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
                   "/usr/share/fonts/opentype/montserrat/Montserrat-ExtraBold.otf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/ariblk.ttf"])
    for c in candidatas:
        if os.path.exists(c):
            return ImageFont.truetype(c, n)
    raise SystemExit("No encuentro ninguna fuente")


def pop(t, ini, dur=0.35):
    x = (t - ini) / dur
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1 + 3.2 * (x - 1) ** 3 + 2.2 * (x - 1) ** 2


def pegar(img, capa, xy, escala=1.0, angulo=0):
    if escala <= 0.02:
        return
    if escala != 1:
        capa = capa.resize((max(1, int(capa.width * escala)), max(1, int(capa.height * escala))), Image.BICUBIC)
    if angulo:
        capa = capa.rotate(angulo, expand=True, resample=Image.BICUBIC)
    img.paste(capa, (int(xy[0] - capa.width / 2), int(xy[1] - capa.height / 2)), capa)


def texto(img, xy, s, tam, color=BLANCO, borde=NEGRO, gr=6, escala=1.0, serif=False, ancho=W - 90):
    if escala <= 0.02:
        return
    f = fuente(tam, serif)
    while f.getlength(s) > ancho and tam > 24:
        tam -= 3
        f = fuente(tam, serif)
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=gr)
    capa = Image.new("RGBA", (int(x1 - x0) + 20, int(y1 - y0) + 20))
    ImageDraw.Draw(capa).text((10 - x0, 10 - y0), s, font=f, fill=color, stroke_width=gr, stroke_fill=borde)
    pegar(img, capa, xy, escala)


def dos_lineas(s):
    p = s.split()
    mejor = min(range(1, len(p)), key=lambda i: max(len(" ".join(p[:i])), len(" ".join(p[i:])))) if len(p) > 1 else 1
    return " ".join(p[:mejor]), " ".join(p[mejor:])


def pastilla(img, xy, s, tam, fondo, color=BLANCO, escala=1.0, angulo=0):
    f = fuente(tam)
    while f.getlength(s) > W - 140 and tam > 22:
        tam -= 2
        f = fuente(tam)
    x0, y0, x1, y1 = f.getbbox(s)
    w, h = int(x1 - x0) + 76, int(y1 - y0) + 36
    capa = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fondo)
    d.text((38 - x0, 18 - y0), s, font=f, fill=color)
    pegar(img, capa, xy, escala, angulo)


def fondo(cfg):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        c = (int(255 - 8 * k), int(244 - 60 * k), int(228 - 110 * k)) if cfg["serif"] else (int(30 - 20 * k), int(32 - 22 * k), int(38 - 26 * k))
        d.line((0, y, W, y), fill=c)
    return img


def tarjeta_producto(url):
    crudo = None
    for u in (url.replace("_SL500_", "_SL1500_"), url):
        try:
            crudo = bajar(u)
            break
        except Exception:
            pass
    foto = Image.open(io.BytesIO(crudo)).convert("RGBA")
    blanca = Image.new("RGBA", foto.size, BLANCO)
    blanca.alpha_composite(foto)
    k = min(720 / blanca.width, 660 / blanca.height)
    blanca = blanca.resize((int(blanca.width * k), int(blanca.height * k)), Image.LANCZOS)
    t = Image.new("RGBA", (780, 720))
    ImageDraw.Draw(t).rounded_rectangle((0, 0, 779, 719), radius=56, fill=BLANCO)
    t.paste(blanca.convert("RGB"), ((780 - blanca.width) // 2, (720 - blanca.height) // 2))
    return t


def render(cfg, o, i, hoy, destino):
    dm = f"{hoy[8:10]}/{hoy[5:7]}"
    gancho = cfg["ganchos"][i % len(cfg["ganchos"])]
    hablado = (f"{gancho.rstrip('.')}{'' if gancho.endswith('?') else '.'} {o['nombre']}. "
               f"{'Precio recomendado' if o['ref'] == 'PVPR' else 'Antes'} {euros(o['antes'])}. Hoy, {euros(o['ahora'])}. "
               f"Un {o['pct']} por ciento menos. Solo por hoy, mañana puede cambiar. Enlace en {cfg['dicho']}.")
    with tempfile.TemporaryDirectory() as tmp:
        voz = locutar(cfg, hablado, tmp)
        acel = max(1.0, duracion(voz) / 15.0)  # nunca más de ~16 s de vídeo
        dur_voz = duracion(voz) / acel
        total = dur_voz + 1.2
        t_precio, t_final = 0.30 * total, 0.68 * total
        base = fondo(cfg)
        tarjeta = tarjeta_producto(o["img"])
        serif = cfg["serif"]
        tinta = (62, 32, 20) if serif else BLANCO
        borde = BLANCO if serif else NEGRO
        acento = (232, 100, 20) if serif else AMARILLO
        l1, l2 = dos_lineas(gancho)

        def dibuja(t):
            img = base.copy()
            d = ImageDraw.Draw(img, "RGBA")
            for k in range(14):
                a = t * 0.22 + k * math.tau / 14
                d.polygon([(540, 900), (540 + 1500 * math.cos(a), 900 + 1500 * math.sin(a)),
                           (540 + 1500 * math.cos(a + 0.19), 900 + 1500 * math.sin(a + 0.19))],
                          fill=(255, 255, 255, 60 if serif else 10))
            pastilla(img, (W / 2, 215), f"{cfg['etiqueta']} {dm}", 46, ROJO, escala=1 + 0.04 * math.sin(t * 6))
            if t < t_precio:
                texto(img, (W / 2, 340), l1, 92, tinta, borde, 7, pop(t, 0.05), serif)
                texto(img, (W / 2, 460), l2, 92, acento, borde, 7, pop(t, 0.4), serif)
            elif t < t_final:
                texto(img, (W / 2, 340), f"{o['ref']}: {euros(o['antes'])}", 78, tinta, borde, 7, pop(t, t_precio), serif)
                texto(img, (W / 2, 460), f"Hoy: {euros(o['ahora'])}", 112, ROJO, BLANCO, 8, pop(t, t_precio + 0.5), serif)
            else:
                texto(img, (W / 2, 340), "Solo por hoy", 108, ROJO, BLANCO, 8, pop(t, t_final), serif)
                texto(img, (W / 2, 460), "mañana puede subir", 72, tinta, borde, 6, pop(t, t_final + 0.3), serif)
            golpe = 1 + 0.07 * max(0, 1 - abs(t - t_precio - 0.5) * 5)
            pegar(img, tarjeta, (W / 2, 945 + 12 * math.sin(t * 2)), min(pop(t, 0.12, 0.5) * golpe * (0.96 + 0.006 * t), 1.1),
                  angulo=2.2 * math.sin(t * 1.3))
            pastilla(img, (870, 640), f"-{o['pct']} %", 66, VERDE, escala=pop(t, 0.9) * (1 + 0.07 * math.sin(t * 4)),
                     angulo=9 * math.sin(t * 2.2))
            if t < t_precio:
                pastilla(img, (W / 2, 1410), o["nombre"], 40, (62, 32, 20) if serif else (60, 62, 70), escala=pop(t, 1.0))
            else:
                d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle((110, 1340, 970, 1480), radius=44, fill=(255, 255, 255, 245))
                f = fuente(60)
                antes = euros(o["antes"])
                largo = f.getlength(antes)
                d.text((330 - largo / 2, 1375), antes, font=f, fill=(125, 120, 118))
                d.line((322 - largo / 2, 1428, 338 + largo / 2, 1394), fill=ROJO, width=12)
                texto(img, (710, 1410), euros(o["ahora"]), 100, ROJO, BLANCO, 4, pop(t, t_precio + 0.5), ancho=440)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle((60, 1505, W - 60, 1690), radius=36, fill=(0, 0, 0, 220))
            texto(img, (W / 2, 1558), cfg["web"], 56, BLANCO, NEGRO, 0)
            pastilla(img, (W / 2, 1640), "Telegram: " + cfg["arroba"], 34, TG)
            texto(img, (W / 2, 1725), f"Precio de Amazon.es del {dm} · enlace de afiliado", 27, tinta, borde, 2)
            if t < 0.12:
                img = Image.blend(img, Image.new("RGB", img.size, BLANCO), 1 - t / 0.12)
            return img.convert("RGB")

        import musica_propia
        mus = Path(tmp) / "musica.wav"
        with wave.open(str(mus), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(musica_propia.SR)
            w.writeframes(musica_propia.componer(total).tobytes())
        mezcla = (f"[2:a]atempo={acel:.3f},aresample=44100,adelay=150|150,volume=1.6,asplit[voz][clave];[1:a]volume=0.45[m0];"
                  "[clave]apad[c2];[m0][c2]sidechaincompress=threshold=0.04:ratio=8:attack=15:release=350[m];"
                  "[m][voz]amix=inputs=2:duration=first:dropout_transition=0,volume=2,alimiter=limit=0.95[a]")
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-i", str(mus), "-i", str(voz), "-filter_complex", mezcla, "-map", "0:v", "-map", "[a]",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
             "-ac", "2", "-t", f"{total:.2f}", "-movflags", "+faststart", str(destino)], stdin=subprocess.PIPE)
        for n in range(int(total * FPS)):
            proc.stdin.write(dibuja(n / FPS).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("ffmpeg ha fallado")


# ---------------------------------------------------------------- textos y cola
def textos(cfg, o, hoy):
    dm = f"{hoy[8:10]}/{hoy[5:7]}"
    base = (f"🔥 Solo hoy {dm}: {o['nombre']} a {euros(o['ahora'])} ({o['ref'].lower() if o['ref'] != 'PVPR' else 'PVPR'} "
            f"{euros(o['antes'])}, -{o['pct']} %). Mañana puede cambiar.")
    pie = f"{AVISO}\nVoz creada con IA.\n{cfg['hashtags']}"
    enlace = lambda red: f"https://www.amazon.es/dp/{o['asin']}?tag={cfg['tags'][red]}"
    telegram = {"texto": f"{base}\n{AVISO}", "botones": [["🛒 Ver en Amazon", f"https://www.amazon.es/dp/{o['asin']}?tag={cfg['tags']['telegram']}"],
                                                        ["🔥 Más chollos de hoy", f"{cfg['url']}/?utm_source=telegram&utm_medium=social&utm_campaign=reel-dia"]]}
    return {
        "telegram": telegram,
        "facebook": (f"{base}\n👉 {enlace('facebook')}\n🌐 {cfg['url']}/?utm_source=facebook&utm_medium=social&utm_campaign=reel-dia\n"
                     f"📢 Telegram: https://{cfg['canal']}\n{pie}"),
        "instagram": f"{base}\n👉 Enlace en la bio · {cfg['web']}\n📢 Telegram: {cfg['canal']}\n{pie}",
        "tiktok": f"{base}\n👉 {cfg['web']} · Telegram: {cfg['canal']}\n{pie}",
    }


def subir_youtube(cfg, o, hoy, video, desde):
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
    desc.write_text(textos(cfg, o, hoy)["tiktok"] + f"\nhttps://www.amazon.es/dp/{o['asin']}?tag={cfg['tags']['tiktok']}\n",
                    encoding="utf-8")
    titulo = f"{o['nombre']} a {euros(o['ahora'])} solo hoy {hoy[8:10]}/{hoy[5:7]} #Shorts"[:99]
    r = subprocess.run([sys.executable, str(AQUI / "youtube_api.py"), "subir", str(video), "--titulo", titulo,
                        "--descripcion", str(desc), "--publicar-en", cuando, "--promocion", "--ia"])
    if r.returncode:
        print("youtube: no se ha podido subir", video.name)


def leer_cola():
    ruta = AQUI / "reels" / "cola.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else []


def toca(sitio):
    """True si son las 9:20 o más, hoy aún no se han generado y los precios de hoy ya están."""
    ahora = ahora_madrid()
    hoy = ahora.strftime("%Y-%m-%d")
    if hoy < "2026-12-13" or (ahora.hour, ahora.minute) < (9, 20) or ahora.hour >= PRIMERA_HORA + CUANTOS:
        return False
    if any(e["id"].startswith(f"dia-{hoy}") for e in leer_cola()):
        return False
    return bool(ofertas(sitio, hoy))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sitio", required=True, choices=SITIOS)
    p.add_argument("--toca", action="store_true")
    p.add_argument("--medios", help="carpeta donde dejar los vídeos; añade las entradas a la cola")
    p.add_argument("--prueba", help="carpeta para generar un solo vídeo sin tocar la cola")
    a = p.parse_args()
    cfg = SITIOS[a.sitio]
    if a.toca:
        si = toca(a.sitio)
        print("si" if si else "no")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write(f"toca={'si' if si else 'no'}\n")
        return
    ahora = ahora_madrid()
    hoy = ahora.strftime("%Y-%m-%d")
    lista = ofertas(a.sitio, hoy)[:CUANTOS]
    if not lista:
        raise SystemExit("No hay ofertas con fecha de hoy")
    carpeta = Path(a.prueba or a.medios)
    carpeta.mkdir(parents=True, exist_ok=True)
    nuevas = []
    for i, o in enumerate(lista[:1] if a.prueba else lista):
        id_ = f"dia-{hoy}-{i + 1}-{o['asin']}"
        video = carpeta / f"{id_}.mp4"
        try:
            render(cfg, o, i, hoy, video)
        except SystemExit:
            raise
        except Exception as e:  # un producto que falle no deja el día sin los demás
            print(f"ERROR con {o['asin']}: {type(e).__name__}: {e}")
            continue
        url = f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY', '')}/medios/{video.name}"
        hora = max(PRIMERA_HORA, ahora.hour + 1 if ahora.hour >= PRIMERA_HORA else PRIMERA_HORA) + len(nuevas)
        nuevas.append(dict({"id": id_, "desde": f"{hoy} {hora:02d}:00", "video": url}, **textos(cfg, o, hoy)))
        if a.medios:
            subir_youtube(cfg, o, hoy, video, nuevas[-1]["desde"])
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
