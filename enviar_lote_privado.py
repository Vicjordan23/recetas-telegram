#!/usr/bin/env python3
"""Envia al chat PRIVADO de Vic con el bot los 5 mensajes del dia (para copiarlos a mano al Canal de WhatsApp).

Cada dia salen 5 mensajes distintos de mensajes.txt: lista barajada con semilla fija y troceada por dia,
sin repetir hasta acabar la vuelta (sin archivos de estado). Texto plano con el enlace SIN UTM (se pega en WhatsApp).
Variables: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID_PRIVADO (secretos), HORA (opcional, "10": solo envia si en Madrid es esa hora).

Uso:
  python enviar_lote_privado.py            envia el lote de hoy (respeta HORA)
  python enviar_lote_privado.py --prueba   muestra el lote de hoy sin enviar
  python enviar_lote_privado.py --forzar   ignora HORA
"""
import json
import os
import random
import sys
import urllib.error
import urllib.request
from datetime import datetime

from mensajes import cargar

POR_DIA = 5


def ahora_madrid():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Madrid"))
    except Exception:
        return datetime.now()


def lote_del_dia(mensajes, dia, cuantos=POR_DIA):
    ns = sorted(m["n"] for m in mensajes)
    random.Random(2026).shuffle(ns)
    ini = (dia.toordinal() * cuantos) % len(ns)
    elegidos = [ns[(ini + i) % len(ns)] for i in range(cuantos)]
    por_n = {m["n"]: m for m in mensajes}
    return [por_n[n] for n in elegidos]


def enviar(token, chat, texto, url):
    cuerpo = {
        "chat_id": chat,
        "text": texto,
        "link_preview_options": {"url": url, "prefer_large_media": True, "show_above_text": False},
    }
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = set(sys.argv[1:])
    ahora = ahora_madrid()
    hora = os.environ.get("HORA", "")
    if "--forzar" not in args and "--prueba" not in args and hora and ahora.strftime("%H") != hora.zfill(2):
        print(f"Ahora son las {ahora:%H:%M} en Madrid; solo se envia a las {hora}. Nada que hacer.")
        return
    lote = lote_del_dia(cargar(), ahora.date())
    if "--prueba" in args:
        for m in lote:
            print(f"[#{m['n']} {m['tipo']}]\n{m['texto']}\n")
        return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", ""), os.environ.get("TELEGRAM_CHAT_ID_PRIVADO", "")
    if not token or not chat:
        sys.exit("Falta TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID_PRIVADO")
    for i, m in enumerate(lote, 1):
        try:
            res = enviar(token, chat, f"({i}/{len(lote)})\n\n{m['texto']}", m["url"])
        except urllib.error.HTTPError as e:
            sys.exit(f"Telegram devolvio {e.code}: {e.read().decode()[:300]}")
        if not res.get("ok"):
            sys.exit(f"Telegram devolvio error: {res}")
        print("Enviado", m["n"])


if __name__ == "__main__":
    main()
