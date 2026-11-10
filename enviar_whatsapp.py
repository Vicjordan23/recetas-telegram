#!/usr/bin/env python3
"""Envia a tu Telegram privado 5 mensajes del dia para copiar y pegar en el canal de WhatsApp.

Cada mensaje va en un Telegram aparte (mantener pulsado -> Copiar), con el texto tal cual esta en
mensajes.txt y el enlace con utm_source=whatsapp, para que WhatsApp muestre la vista previa.
Sin estado: lista barajada con semilla fija; cada dia toca el siguiente tramo de 5, sin repetir
hasta acabar la vuelta (y los 5 del mismo dia nunca se repiten entre si).

Variables: TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID_PRIVADO (tu chat personal con el bot; NO el del canal).

Uso:
  python enviar_whatsapp.py            envia los 5 de hoy
  python enviar_whatsapp.py --prueba   los muestra sin enviar
"""
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request
from datetime import date

from mensajes import _hoy, cargar, con_utm

CUANTOS = 5


def elegir_del_dia(mensajes, cuantos=CUANTOS):
    ns = sorted(m["n"] for m in mensajes)
    random.Random(7777).shuffle(ns)
    dia = (_hoy() - date(2026, 1, 1)).days
    ini = dia * cuantos
    elegidos = [ns[(ini + i) % len(ns)] for i in range(cuantos)]
    por_n = {m["n"]: m for m in mensajes}
    return [por_n[n] for n in elegidos]


def enviar(token, chat, texto):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps({"chat_id": chat, "text": texto, "link_preview_options": {"is_disabled": True}}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    prueba = "--prueba" in sys.argv[1:]
    elegidos = elegir_del_dia(cargar())
    textos = []
    for m in elegidos:
        limpia = re.sub(r"[?&]utm_[a-z]+=[^&\s]*", "", m["url"])
        destino = con_utm(limpia, "whatsapp")
        textos.append(m["texto"].replace(m["url"], destino)[:4096])
    if prueba:
        for i, t in enumerate(textos, 1):
            print(f"===== {i}/{CUANTOS} =====\n{t}\n")
        return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", ""), os.environ.get("TELEGRAM_CHAT_ID_PRIVADO", "")
    if not token or not chat:
        sys.exit("Falta TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID_PRIVADO")
    try:
        enviar(token, chat, f"📲 Tus {CUANTOS} mensajes de WhatsApp de hoy ({_hoy().strftime('%d/%m/%Y')}). Copia y pega cada uno 👇")
        for t in textos:
            res = enviar(token, chat, t)
            if not res.get("ok"):
                sys.exit(f"Telegram devolvio error: {res}")
    except urllib.error.HTTPError as e:
        sys.exit(f"Telegram devolvio {e.code}: {e.read().decode()[:300]}")
    print("Enviados", [m["n"] for m in elegidos])


if __name__ == "__main__":
    main()
