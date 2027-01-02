#!/usr/bin/env python3
"""Recetas de Airfryer (07/12/2026): publica en Facebook (Reel), Instagram (si hay IG_USER_ID) y Telegram el siguiente video de la cola (reels/cola.json).

Los videos se suben directamente desde el repositorio (subida reanudable de Meta): no hace falta URL publica.
Cada ejecucion publica como mucho UN video, y solo si su hora ya paso hace menos de 24 h (nada de atrasos en bloque).
reels/publicados.json evita repetir: antes de publicar se marca «revisar» (y se guarda en el repo); si Meta
confirma pasa a «publicado». Lo que quede en «revisar» NO se reintenta solo: mirar la red y, si no salio,
borrar esa entrada del archivo. Un fallo al subir (antes de publicar) se reintenta en la siguiente ejecucion.

Variables: FB_PAGE_TOKEN (obligatoria), IG_TOKEN e IG_USER_ID (opcionales), GUARDAR_GIT=1 en GitHub Actions.

Uso:
  python publicar_reels.py --prueba                                   muestra lo que tocaria, sin enviar
  python publicar_reels.py                                            publica
  python publicar_reels.py --anadir video.mp4 textos.txt "2026-12-01 19:30"   pone un video en la cola (hora de Madrid)
"""
import json
import re
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
API = "https://graph.facebook.com/v21.0"
REDES = ("facebook", "instagram", "telegram")
FORMATO = "%Y-%m-%d %H:%M"
VIGENCIA = timedelta(hours=24)
ESPERAS, PAUSA = 30, 10  # Instagram procesa el video: hasta 5 minutos
# 22/12/2026: enlace a la web en el primer comentario del reel de Facebook (en la descripción de un reel no se puede pulsar), como en Chollesla


class Fallo(Exception):
    pass


def fila_cesta(url):
    """Botón «Añadir a la cesta» (formulario de afiliado de Amazon) para un enlace amazon.es/dp con tag; si no, nada."""
    m = re.search(r"amazon\.es/(?:[^?]*/)?dp/([A-Z0-9]{10})[^#]*?[?&]tag=([\w-]+)", url)
    if not m:
        return []
    return [[{"text": "➕ Añadir a la cesta", "url": "https://www.amazon.es/gp/aws/cart/add.html?"
              f"AssociateTag={m[2]}&ASIN.1={m[1]}&Quantity.1=1"}]]


def peticion(url, token, datos=None, cabeceras=None, cuerpo=None):
    """GET si no hay datos ni cuerpo; POST si los hay. El token va en la cabecera (nunca en la URL ni en el registro)."""
    cabeceras = dict(cabeceras or {}, Authorization="OAuth " + token)
    if datos is not None:
        cuerpo = urllib.parse.urlencode(datos).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=cuerpo, headers=cabeceras), timeout=180) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise Fallo(f"Meta devolvio {e.code}: {e.read().decode(errors='replace')[:400]}")
    except (OSError, ValueError) as e:  # red caida, tiempo agotado o respuesta que no es JSON
        raise Fallo(f"Sin respuesta valida de Meta: {e}")


def campo(respuesta, nombre):
    if not respuesta.get(nombre):
        raise Fallo(f"Meta no devolvio «{nombre}»: {str(respuesta)[:300]}")
    return respuesta[nombre]


def subir(url, video, token, llamar):
    cabeceras = {"offset": "0", "file_size": str(len(video)), "Content-Type": "application/octet-stream"}
    campo(llamar(url, token, cabeceras=cabeceras, cuerpo=video), "success")


def preparar_facebook(video, texto, token, llamar, dormir):
    """Sube el video sin publicarlo. Devuelve la funcion que lo publica."""
    ruta = f"{API}/me/video_reels"  # con un token de pagina, «me» es la pagina
    inicio = llamar(ruta, token, datos={"upload_phase": "start"})
    video_id = campo(inicio, "video_id")
    subir(campo(inicio, "upload_url"), video, token, llamar)

    def publicar():
        campo(llamar(ruta, token, datos={"upload_phase": "finish", "video_id": video_id,
                                          "video_state": "PUBLISHED", "description": texto}), "success")
        return video_id

    return publicar


class Video(bytes):
    """El vídeo y su dirección pública, para que Instagram pueda bajárselo él si rechaza la subida directa."""
    url = ""


def preparar_instagram(video, texto, token, llamar, dormir):
    usuario = os.environ.get("IG_USER_ID", "")
    if not usuario:
        cuenta = llamar(f"{API}/me?fields=instagram_business_account", token)
        usuario = campo(campo(cuenta, "instagram_business_account"), "id")
    # 08/12: los parametros van en la URL, como en la guia de Meta para subidas «resumable»; en el cuerpo Instagram perdia el texto
    parametros = urllib.parse.urlencode({"media_type": "REELS", "upload_type": "resumable", "caption": texto[:2200]})
    contenedor = llamar(f"{API}/{usuario}/media?{parametros}", token, datos={})
    id_ = campo(contenedor, "id")
    try:
        subir(campo(contenedor, "uri"), video, token, llamar)
    except Fallo as e:
        # 02/01/2027: con algunos vídeos la subida directa da siempre «ProcessingFailedError»; entonces Instagram lo baja de su dirección
        if "ProcessingFailedError" not in str(e) or not getattr(video, "url", ""):
            raise
        print("instagram: la subida directa ha fallado, se prueba con la dirección del vídeo")
        parametros = urllib.parse.urlencode({"media_type": "REELS", "video_url": video.url, "caption": texto[:2200]})
        id_ = campo(llamar(f"{API}/{usuario}/media?{parametros}", token, datos={}), "id")
    for _ in range(ESPERAS):
        estado = llamar(f"{API}/{id_}?fields=status_code,status", token)
        if estado.get("status_code") == "FINISHED":
            break
        if estado.get("status_code") in ("ERROR", "EXPIRED"):
            raise Fallo(f"Instagram rechazo el video: {str(estado)[:300]}")
        dormir(PAUSA)
    else:
        raise Fallo("Instagram no termino de procesar el video a tiempo")

    def publicar():
        media = campo(llamar(f"{API}/{usuario}/media_publish", token, datos={"creation_id": id_}), "id")
        try:
            if not llamar(f"{API}/{media}?fields=caption", token).get("caption"):
                print(f"instagram: AVISO, el reel {media} ha salido sin texto")
        except Fallo:
            pass  # la comprobacion no debe deshacer una publicacion hecha
        return media

    return publicar


def preparar_telegram(video, texto, token, llamar, dormir):
    botones = []
    if isinstance(texto, dict):  # {"texto": ..., "botones": [[rotulo, url], ...]}
        botones, texto = texto.get("botones", []), texto["texto"]
    """Envia el video al canal con sendVideo. El token va en la URL: nunca se imprime la URL."""
    bot, chat = os.environ.get("TELEGRAM_BOT_TOKEN", ""), os.environ.get("TELEGRAM_CHAT_ID", "")
    if not bot or not chat:
        raise Fallo("Faltan TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID")

    def publicar():
        limite = "----recetasvideo"
        nl = chr(13) + chr(10)
        partes = b""
        campos = [("chat_id", chat), ("caption", texto[:1024]), ("supports_streaming", "true"),
                  ("width", "1080"), ("height", "1920")]
        if botones:
            teclado = {"inline_keyboard": [fila for t, u in botones for fila in ([{"text": t, "url": u}], *fila_cesta(u))]}
            campos.append(("reply_markup", json.dumps(teclado)))
        for nombre, valor in campos:
            partes += (f"--{limite}{nl}Content-Disposition: form-data; name={chr(34)}{nombre}{chr(34)}{nl}{nl}{valor}{nl}").encode()
        partes += (f"--{limite}{nl}Content-Disposition: form-data; name={chr(34)}video{chr(34)}; filename={chr(34)}video.mp4{chr(34)}{nl}"
                   f"Content-Type: video/mp4{nl}{nl}").encode() + video + f"{nl}--{limite}--{nl}".encode()
        peticion_tg = urllib.request.Request(f"https://api.telegram.org/bot{bot}/sendVideo", data=partes,
                                             headers={"Content-Type": "multipart/form-data; boundary=" + limite})
        try:
            with urllib.request.urlopen(peticion_tg, timeout=180) as resp:
                r = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            raise Fallo(f"Telegram devolvio {e.code}: {e.read().decode(errors='replace')[:300]}")
        except (OSError, ValueError) as e:
            raise Fallo(f"Sin respuesta valida de Telegram: {type(e).__name__}")
        return str(campo(r, "result")["message_id"])

    return publicar


def enlace_comentario(texto):
    """Enlace a la web que lleva el texto de Facebook, con la campaña marcada para contar sus visitas aparte."""
    m = re.search(r"https://recetasdeairfryer\.com/[^\s]*utm_source=facebook[^\s]*utm_campaign=[^\s&]+", texto)
    return m[0].replace("utm_campaign=", "utm_campaign=comentario.") if m else ""


def comentar(video_id, texto, token, llamar, dormir):
    """Primer comentario con el enlace. Devuelve «ok» o el error; nunca hace fallar la publicación."""
    mensaje = "👉 Ficha, precio y recetas: " + enlace_comentario(texto)
    for intento in range(6):  # el reel tarda un poco en existir después de publicarlo
        dormir(20)
        try:
            campo(llamar(f"{API}/{video_id}/comments", token, datos={"message": mensaje}), "id")
            return "ok"
        except Fallo as e:
            error = str(e)[:200]
    print(f"facebook: AVISO, no se pudo poner el comentario en {video_id}: {error}")
    return "error: " + error


PREPARAR = {"facebook": preparar_facebook, "instagram": preparar_instagram, "telegram": preparar_telegram}


def pendiente(cola, estado, ahora):
    """Primera entrada cuya hora toca y a la que le falta alguna red."""
    todas = pendientes(cola, estado, ahora)
    return todas[0] if todas else None


def pendientes(cola, estado, ahora):
    """Entradas cuya hora toca y a las que les falta alguna red, en orden de prioridad.

    14/12/2026: antes solo se miraba la primera, así que si Facebook fallaba (token caducado) esa entrada se
    reintentaba siempre y las siguientes no salían ni en Telegram. Ahora se publican todas las que tocan."""
    lista = []
    for e in sorted(cola, key=lambda e: (not e["id"].startswith("dia-"), bool(estado.get(e["id"])), e["desde"])):
        desde = datetime.strptime(e["desde"], FORMATO)
        if desde.date() != ahora.date():  # 18/12: un reel solo sale el día en que se creó (su precio es de ese día); nada de reintentos al día siguiente
            continue
        if (m := __import__("re").search(r"\d{4}-\d{2}-\d{2}", e["id"])) and m.group(0) != e["desde"][:10]:  # su fecha no es la de salida: el vídeo lleva el precio de otro día
            continue
        if desde <= ahora <= desde + VIGENCIA and any(e.get(red) and red not in estado.get(e["id"], {}) for red in REDES):
            lista.append(e)
    return lista


def procesar(entrada, video, token, estado, guardar, llamar=peticion, dormir=time.sleep, tokens=None):
    """Publica en cada red que falte. Devuelve False si alguna fallo."""
    bien = True
    hecho = estado.setdefault(entrada["id"], {})
    for red in REDES:
        if not entrada.get(red) or red in hecho:
            continue
        try:
            publicar = PREPARAR[red](video, entrada[red], (tokens or {}).get(red) or token, llamar, dormir)
            hecho[red] = {"estado": "revisar", "fecha": datetime.utcnow().strftime(FORMATO) + " UTC"}
            try:
                guardar(estado)
            except Exception:
                del hecho[red]  # sin constancia guardada no se publica
                raise
            id_ = publicar()
            hecho[red].update(estado="publicado", id=id_)
            guardar(estado)
            print(f"{red}: publicado {entrada['id']} ({id_})")
            if red == "facebook" and enlace_comentario(entrada[red]):
                hecho[red]["comentario"] = comentar(id_, entrada[red], (tokens or {}).get(red) or token, llamar, dormir)
                guardar(estado)
        except (Fallo, OSError, subprocess.SubprocessError) as e:
            bien = False
            print(f"{red}: ERROR con {entrada['id']}: {e}")
    return bien


def leer(ruta, defecto):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def escribir(ruta, datos):
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def guardar_estado(estado):
    escribir(AQUI / "reels" / "publicados.json", estado)
    if not os.environ.get("GUARDAR_GIT"):
        return

    def git(*args):
        subprocess.run(["git", *args], cwd=str(AQUI), check=True, timeout=60)

    git("add", "reels/publicados.json")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(AQUI)).returncode:
        git("commit", "-m", "Reels: estado de publicacion")
    # 22/12: otro trabajo puede subir a main en el mismo instante; sin reintentar, el reel se quedaba sin su comentario con enlace
    for intento in range(4):
        git("pull", "--rebase")
        try:
            return git("push")
        except subprocess.CalledProcessError:
            if intento == 3:
                raise
            time.sleep(3 * (intento + 1))


def seccion(texto, red):
    """Texto de la seccion «## Red» sin las lineas TITULO: ni ENLACE:."""
    dentro, lineas = False, []
    for linea in texto.splitlines():
        if linea.startswith("## "):
            dentro = linea[3:].strip().lower() == red
        elif dentro and not linea.startswith(("TITULO:", "ENLACE:", "BOTON:")):
            lineas.append(linea)
    return "\n".join(lineas).strip()


def anadir(video, textos, desde, raiz=AQUI):
    video, raiz = Path(video), Path(raiz)
    datetime.strptime(desde, FORMATO)
    if video.suffix.lower() != ".mp4" or not video.is_file():
        raise Fallo(f"No es un video .mp4: {video}")
    id_ = video.stem[:-len("_musica")] if video.stem.endswith("_musica") else video.stem
    ruta_cola = raiz / "reels" / "cola.json"
    cola = leer(ruta_cola, [])
    if any(e["id"] == id_ for e in cola):
        raise Fallo(f"«{id_}» ya esta en la cola")
    texto = Path(textos).read_text(encoding="utf-8")
    entrada = {"id": id_, "desde": desde, "video": f"reels/{id_}.mp4"}
    entrada.update({red: seccion(texto, red) for red in REDES})
    botones = [[x.strip() for x in l[len("BOTON:"):].split("|", 1)] for l in texto.splitlines() if l.startswith("BOTON:")]
    if botones and entrada["telegram"]:
        entrada["telegram"] = {"texto": entrada["telegram"], "botones": botones}
    if not any(entrada[red] for red in REDES):
        raise Fallo("El archivo de textos no tiene secciones «## Facebook» ni «## Instagram»")
    if seccion(texto, "tiktok"):  # lo publica publicar_tiktok.py (API de Buffer)
        entrada["tiktok"] = seccion(texto, "tiktok")
    ruta_cola.parent.mkdir(exist_ok=True)
    shutil.copyfile(str(video), str(raiz / entrada["video"]))
    escribir(ruta_cola, cola + [entrada])
    return entrada


def ahora_madrid():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Madrid")).replace(tzinfo=None)
    except ImportError:
        return datetime.now()


def bajar_video(url, intentos=4, espera=15):
    """Baja el vídeo; GitHub a veces responde 503 unos segundos, así que reintenta."""
    for i in range(intentos):
        try:
            with urllib.request.urlopen(url, timeout=180) as resp:
                return resp.read()
        except OSError as e:
            if getattr(e, "code", 0) == 404 or i == intentos - 1:
                raise
            print(f"Reintento {i + 1} de la descarga: {e}")
            time.sleep(espera * (i + 1))


def main(args):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args[:1] == ["--anadir"]:
        if len(args) != 4:
            sys.exit('Uso: --anadir video.mp4 textos.txt "AAAA-MM-DD HH:MM"')
        print("En la cola:", anadir(*args[1:])["id"])
        return
    if args not in ([], ["--prueba"]):
        sys.exit(f"Opcion desconocida: {' '.join(args)}")  # una errata en --prueba no debe publicar
    estado = leer(AQUI / "reels" / "publicados.json", {})
    entradas = pendientes(leer(AQUI / "reels" / "cola.json", []), estado, ahora_madrid())
    if not entradas:
        print("No hay ningun Reel que publicar ahora.")
        return
    token = os.environ.get("FB_PAGE_TOKEN", "")
    if not args and not token:
        sys.exit("Falta FB_PAGE_TOKEN")
    bien = True
    for entrada in entradas:
        try:
            if entrada["video"].startswith("http"):  # los reels del día viven en la rama «medios»
                video = Video(bajar_video(entrada["video"]))
                video.url = entrada["video"]
            else:
                video = (AQUI / entrada["video"]).read_bytes()
        except OSError as e:
            print(f"ERROR al bajar el video de {entrada['id']}: {e}")
            bien = False
            continue
        if args:
            print(f"Tocaria publicar {entrada['id']} ({len(video)} bytes)")
            for red in REDES:
                print(f"--- {red} ---\n{entrada.get(red) or '(sin texto: no se publica)'}")
            continue
        if not procesar(entrada, video, token, estado, guardar_estado, tokens={"instagram": os.environ.get("IG_TOKEN")}):
            bien = False
    if not bien:
        sys.exit(1)

if __name__ == "__main__":
    main(sys.argv[1:])
