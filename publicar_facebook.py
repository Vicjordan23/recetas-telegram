#!/usr/bin/env python3
"""Publica un mensaje de mensajes.txt (los de WhatsApp) en la pagina de Facebook «Recetas de airfryer».

Pensado para GitHub Actions (sin archivos de estado): mismo mensaje que Telegram en la misma franja de 30 min.
El enlace va en el parametro "link" (tarjeta con foto), no en el texto.
Variables: FB_PAGE_ID, FB_PAGE_TOKEN (secretos), VENTANA (opcional), TELEGRAM_CANAL (opcional, url del canal).

Uso:
  python publicar_facebook.py             publica el que toca ahora
  python publicar_facebook.py --prueba    muestra lo que publicaria, sin enviar
  python publicar_facebook.py --forzar    ignora la ventana horaria
"""
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

from mensajes import cargar, con_utm, elegir, etiqueta, sin_enlace

API = "https://graph.facebook.com/v21.0"


def dentro_de_ventana(texto):
    if not texto:
        return True
    ini, fin = texto.split("-")
    try:
        from zoneinfo import ZoneInfo
        ahora = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%H:%M")
    except Exception:
        ahora = datetime.now().strftime("%H:%M")
    return ini.strip() <= ahora <= fin.strip()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = set(sys.argv[1:])
    if "--forzar" not in args and not dentro_de_ventana(os.environ.get("VENTANA", "")):
        print("Fuera de la ventana horaria; no se publica.")
        return
    m = elegir(cargar())
    m = {**m, "url": con_utm(m["url"], "facebook", etiqueta(m))}
    texto = sin_enlace(m["texto"])
    canal = os.environ.get("TELEGRAM_CANAL", "")
    if canal:
        texto += f"\n\nMás recetas en Telegram: {canal}"
    if "--prueba" in args:
        print(f"[#{m['n']} {m['tipo']}]\n{texto}\n\nTARJETA -> {m['url']}")
        return
    pagina, token = os.environ.get("FB_PAGE_ID", ""), os.environ.get("FB_PAGE_TOKEN", "")
    if not pagina or not token:
        sys.exit("Faltan FB_PAGE_ID o FB_PAGE_TOKEN")
    datos = urllib.parse.urlencode({"message": texto, "link": m["url"], "access_token": token}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{API}/{pagina}/feed", data=datos), timeout=30) as r:
            print("Publicado", m["n"], r.read().decode()[:120])
    except urllib.error.HTTPError as e:
        sys.exit(f"Facebook devolvio {e.code}: {e.read().decode()[:400]}")


if __name__ == "__main__":
    main()
