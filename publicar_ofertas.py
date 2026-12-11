#!/usr/bin/env python3
"""Manda al canal de Telegram de recetas las ofertas del dia: una por franja (4 al dia).

Pedido por Vic el 11/12/2026. Los precios son los de la API oficial de Amazon, que genera cada
manana el repo tesla-telegram; si no son de hoy, no se publica nada.
Variables: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, GUARDAR_GIT=1 (guarda lo enviado).
Uso: python publicar_ofertas.py [--prueba]
"""
import html
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

AQUI = Path(__file__).resolve().parent
DATOS = "https://raw.githubusercontent.com/Vicjordan23/tesla-telegram/main/ofertas_recetas.json"
ESTADO = AQUI / "ofertas_enviadas.json"
TAG = "freidorastelegram-21"
# Hora de la franja -> tipo de producto que toca (si no hay ninguno rebajado, vale cualquiera).
FRANJAS = {"10:00": "freidora", "13:00": "accesorio", "17:00": "doble", "21:00": "horno"}
MARGEN = timedelta(hours=2)
REPETIR_TRAS = 14  # dias


def franja_pendiente(ahora, hechas):
    """La franja ya empezada (hace menos de MARGEN) que aun no se ha enviado hoy, o None."""
    for hora in sorted(FRANJAS, reverse=True):
        h, m = map(int, hora.split(":"))
        inicio = ahora.replace(hour=h, minute=m, second=0, microsecond=0)
        if inicio <= ahora < inicio + MARGEN:
            return None if hora in hechas else hora
    return None


def elegir(productos, tipo, enviados, hoy):
    """El producto con mas rebaja del tipo pedido que no haya salido en REPETIR_TRAS dias."""
    limite = str(hoy - timedelta(days=REPETIR_TRAS))
    libres = [p for p in productos
              if 10 <= p["d"] <= 70 and p["c"] not in ("otro", "libro") and enviados.get(p["a"], "") < limite]
    del_tipo = [p for p in libres if p["c"] == tipo]
    return max(del_tipo or libres, key=lambda p: p["d"], default=None)


def euros(centimos):
    return f"{centimos / 100:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " €"


def mensaje(p):
    titulo = p["t"] if len(p["t"]) <= 110 else p["t"][:110].rsplit(" ", 1)[0] + "…"
    antes = f"  <s>{euros(p['antes'])}</s>" if p.get("antes") else ""
    url = f"https://www.amazon.es/dp/{p['a']}?tag={TAG}"
    return {
        "photo": p["img"],
        "caption": (f"🔥 <b>-{p['d']} % hoy</b>\n{html.escape(titulo)}\n\n<b>{euros(p['p'])}</b>{antes}\n\n"
                    "Precio de Amazon.es esta mañana; puede cambiar.\nℹ️ El botón es un enlace de afiliado."),
        "parse_mode": "HTML",
        "reply_markup": {"inline_keyboard": [
            [{"text": "🛒 Ver en Amazon.es", "url": url}],
            [{"text": "➕ Añadir a la cesta", "url": "https://www.amazon.es/gp/aws/cart/add.html?"
              f"AssociateTag={TAG}&ASIN.1={p['a']}&Quantity.1=1"}],
            [{"text": "🔥 Todas las ofertas de hoy",
              "url": "https://recetasdeairfryer.com/?utm_source=telegram&utm_medium=social&utm_campaign=ofertas#ofertas"}],
        ]},
    }


def guardar_git():
    subprocess.run(["git", "add", ESTADO.name], check=True, cwd=AQUI)
    subprocess.run(["git", "commit", "-qm", "Ofertas: estado de publicacion"], check=True, cwd=AQUI)
    for _ in range(5):
        subprocess.run(["git", "pull", "-q", "--rebase"], check=True, cwd=AQUI)
        if subprocess.run(["git", "push", "-q"], cwd=AQUI).returncode == 0:
            return
    sys.exit("No se ha podido guardar el estado de las ofertas")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    prueba = "--prueba" in sys.argv
    try:
        ahora = datetime.now(ZoneInfo("Europe/Madrid"))
    except KeyError:  # Windows sin base de zonas horarias: sirve la hora del equipo
        ahora = datetime.now()
    hoy = ahora.date()
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    hechas = estado.get("franjas", {}).get(str(hoy), [])
    franja = franja_pendiente(ahora, hechas) or ("13:00" if prueba else None)
    if not franja:
        print("No toca oferta ahora.")
        return
    with urllib.request.urlopen(DATOS, timeout=30) as r:
        datos = json.load(r)
    if datos["f"] != str(hoy):
        print(f"Los precios son del {datos['f']}, no de hoy: no se publica.")
        return
    enviados = estado.get("enviados", {})
    p = elegir(datos["productos"], FRANJAS[franja], enviados, hoy)
    if not p:
        print("No hay ofertas nuevas.")
        return
    cuerpo = mensaje(p)
    if prueba:
        print(f"[{franja}] {p['a']}\n{cuerpo['caption']}\n{cuerpo['photo']}")
        return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", ""), os.environ.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        sys.exit("Falta TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID")
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendPhoto",
                                 data=json.dumps({"chat_id": chat, **cuerpo}).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"Telegram devolvio {e.code}: {e.read().decode()[:300]}")
    estado["franjas"] = {str(hoy): hechas + [franja]}
    estado["enviados"] = {**enviados, p["a"]: str(hoy)}
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("Publicada la oferta", p["a"], "de las", franja)
    if os.environ.get("GUARDAR_GIT") == "1":
        guardar_git()


if __name__ == "__main__":
    main()
