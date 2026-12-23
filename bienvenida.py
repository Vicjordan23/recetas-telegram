#!/usr/bin/env python3
"""Mensaje de bienvenida fijado en el canal: el PDF de regalo y los destacados de la semana (23/12/2026, pedido de Vic).

Igual en tesla-telegram, recetas-telegram, chollovoltio y chollobrico; lo propio de cada canal va en bienvenida.json y
los productos los elige destacados.py. No guarda estado: mira qué mensaje está fijado en el canal.

  python bienvenida.py --crear    manda el mensaje, lo fija sin aviso y pone la descripción del canal (solo a mano)
  python bienvenida.py            una vez por semana cambia los destacados del mensaje fijado; si el fijado es otro, no hace nada
  python bienvenida.py --prueba   enseña el mensaje sin mandar nada

Sin precios a propósito: el mensaje dura una semana y Amazon Afiliados pide que un precio vaya con su hora y al día.
"""
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from destacados import elegir

AQUI = Path(__file__).resolve().parent
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
AFILIADO = "En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos."
LIMITE = 1024  # texto visible de un archivo en Telegram


def semana(hoy):
    """«21 al 27 de diciembre»: identifica la semana y dice hasta cuándo valen los destacados."""
    lunes = hoy - timedelta(days=hoy.weekday())
    domingo = lunes + timedelta(days=6)
    mes = "" if lunes.month == domingo.month else f" de {MESES[lunes.month - 1]}"
    return f"{lunes.day}{mes} al {domingo.day} de {MESES[domingo.month - 1]}"


def corto(titulo, n=60):
    """Título de Amazon hasta la primera coma, barra o paréntesis con sentido, sin partir palabras."""
    t = re.sub(r"^\[[^\]]*\]\s*", "", html.unescape(titulo)).strip()
    corte = next((m.start() for m in re.finditer(r"\s[|–—-]\s|,(?!\d)|[;(|]", t) if m.start() >= 22), len(t))
    t = t[:corte].strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:-") + "…"


def visible(texto):
    return html.unescape(re.sub(r"<[^>]+>", "", texto))


def construir(cfg, productos, hoy):
    """Pie del PDF en HTML. `productos` = [(título, enlace de afiliado)]."""
    def armar(lista):
        partes = [f"👋 <b>{html.escape(cfg['titulo'], quote=False)}</b>",
                  f"🎁 <b>Tu regalo es este PDF:</b> {html.escape(cfg['regalo'], quote=False)}"]
        if lista:
            partes.append(f"📌 <b>Destacados del {semana(hoy)}</b>\n" + "\n".join(
                f'{i}. <a href="{html.escape(u, quote=True)}">{html.escape(corto(t), quote=False)}</a>' for i, (t, u) in enumerate(lista, 1)))
        partes += [html.escape(cfg["que_llega"], quote=False), f"<i>Los productos son enlaces de afiliado. {AFILIADO}</i>"]
        return "\n\n".join(partes)

    lista = productos[:5]
    while len(visible(armar(lista))) > LIMITE and lista:
        lista = lista[:-1]
    return armar(lista)


def teclado(cfg):
    compartir = "https://t.me/share/url?" + urllib.parse.urlencode({"url": cfg["canal"], "text": cfg["compartir"]}, quote_via=urllib.parse.quote)
    return {"inline_keyboard": [[{"text": cfg["boton_web"], "url": cfg["web"]}], [{"text": cfg["boton_compartir"], "url": compartir}]]}


def telegram(metodo, campos, archivo=None):
    """Llama al bot. Devuelve la respuesta de Telegram aunque sea un error; el token nunca se imprime."""
    limite = uuid.uuid4().hex
    partes = [f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in campos.items()]
    if archivo:
        partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="document"; filename="{archivo.name}"\r\nContent-Type: application/pdf\r\n\r\n'.encode()
                      + archivo.read_bytes() + b"\r\n")
    partes.append(f"--{limite}--\r\n".encode())
    req = urllib.request.Request(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{metodo}", data=b"".join(partes),
                                 headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode())


def exigir(respuesta, que):
    if not respuesta.get("ok"):
        sys.exit(f"{que}: {respuesta.get('description', respuesta)}")
    return respuesta["result"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = json.loads((AQUI / "bienvenida.json").read_text(encoding="utf-8"))
    pdf = AQUI / "regalo" / cfg["pdf"]
    ahora = datetime.now(ZoneInfo("Europe/Madrid"))
    if "--prueba" in sys.argv:
        texto = construir(cfg, elegir(), ahora.date())
        print(f"{texto}\n\n{len(visible(texto))} caracteres\n{json.dumps(teclado(cfg), ensure_ascii=False, indent=1)}\nPDF: {pdf.name}\nDescripción: {cfg['descripcion']}")
        return
    chat = os.environ.get("TELEGRAM_CHAT_ID") or cfg["chat"]
    fijado = exigir(telegram("getChat", {"chat_id": chat}), "No se pudo mirar el canal").get("pinned_message") or {}
    es_nuestro = (fijado.get("document") or {}).get("file_name") == pdf.name
    crear = "--crear" in sys.argv
    if not es_nuestro and not crear:
        print("El mensaje fijado no es el de bienvenida; no se toca.")
        return
    if es_nuestro and not crear and (ahora.hour < 11 or semana(ahora.date()) in fijado.get("caption", "")):
        print("La bienvenida ya está al día.")
        return
    comunes = {"chat_id": chat, "caption": construir(cfg, elegir(), ahora.date()), "parse_mode": "HTML", "reply_markup": json.dumps(teclado(cfg))}
    if es_nuestro:
        r = telegram("editMessageCaption", {**comunes, "message_id": fijado["message_id"]})
        if "not modified" not in r.get("description", ""):
            exigir(r, "No se pudo cambiar el mensaje fijado")
        print("Destacados de la semana cambiados en el mensaje", fijado["message_id"])
    else:
        numero = exigir(telegram("sendDocument", {**comunes, "disable_notification": "true"}, pdf), "No se pudo mandar la bienvenida")["message_id"]
        r = telegram("pinChatMessage", {"chat_id": chat, "message_id": numero, "disable_notification": "true"})
        if not r.get("ok"):  # sin fijar no sirve: se quita para no dejar el canal a medias
            telegram("deleteMessage", {"chat_id": chat, "message_id": numero})
            exigir(r, "No se pudo fijar (el bot necesita el permiso «Editar mensajes» del canal)")
        print("Bienvenida mandada y fijada: mensaje", numero)
    if crear:
        r = telegram("setChatDescription", {"chat_id": chat, "description": cfg["descripcion"]})
        if not r.get("ok") and "not modified" not in r.get("description", ""):
            print("::warning::No se pudo cambiar la descripción del canal:", r.get("description"))


if __name__ == "__main__":
    main()
