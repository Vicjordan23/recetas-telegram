#!/usr/bin/env python3
"""Manda al canal de Telegram de recetas una oferta del dia a y media (de 08:30 a 23:30).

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
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from titulares import titular

AQUI = Path(__file__).resolve().parent
DATOS = "https://raw.githubusercontent.com/Vicjordan23/tesla-telegram/main/ofertas_recetas.json"
ESTADO = AQUI / "ofertas_enviadas.json"
TAG = "freidoras002-21"  # una sola etiqueta para toda la marca
# Se turnan los tipos de producto (si no hay ninguno rebajado del tipo, vale cualquiera).
TIPOS = ("freidora", "accesorio", "doble", "horno")
REPETIR_TRAS = 5  # dias
COMPARTIR = "https://t.me/share/url?" + urllib.parse.urlencode({
    "url": "https://t.me/recetasdeairfryer_es",
    "text": "Recetas y ofertas para la freidora de aire. En el mensaje fijado hay un PDF gratis con los tiempos por marca.",
}, quote_via=urllib.parse.quote)


def franja_pendiente(ahora, hechas):
    """La franja de y media en la que estamos (08:30 a 23:30) si no se ha enviado ya, o None."""
    franja = f"{ahora.hour:02d}:30"
    return franja if ahora.minute >= 30 and 8 <= ahora.hour <= 23 and franja not in hechas else None


def elegir(productos, tipo, enviados, hoy):
    """El mas rebajado del tipo que no haya salido en REPETIR_TRAS dias; si ya salieron todos, el mas antiguo."""
    validos = [p for p in productos if 10 <= p["d"] <= 70 and p["c"] not in ("otro", "libro")]
    limite = str(hoy - timedelta(days=REPETIR_TRAS))
    libres = [p for p in validos if enviados.get(p["a"], "") < limite]
    if not libres:
        return min(validos, key=lambda p: enviados.get(p["a"], ""), default=None)
    return max([p for p in libres if p["c"] == tipo] or libres, key=lambda p: p["d"])


def euros(centimos):
    return f"{centimos / 100:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " €"


def mensaje(p, dia, hora=""):
    """23/12 (skill mensajes-telegram): la primera línea es la notificación, con el producto y la rebaja."""
    pvpr = bool(p.get("pvpr"))
    antes = f" ({'PVPR' if pvpr else 'antes'} <s>{euros(p['antes'])}</s>)" if p.get("antes") else ""
    url = f"https://www.amazon.es/dp/{p['a']}?tag={TAG}"
    return {
        "photo": p["img"],
        "caption": (f"🏷 <b>{html.escape(titular(p['t'], p['d'], pvpr))}</b>\n\n<b>{euros(p['p'])}</b>{antes}\n\n"
                    f"<i>Precio de Amazon.es del {dia}{f' a las {hora}' if hora else ''}; puede cambiar.</i>\n\n" "🌐 Recetas y más ofertas: https://recetasdeairfryer.com\nℹ️ Los botones son enlaces de afiliado."),
        "parse_mode": "HTML",
        "reply_markup": {"inline_keyboard": [
            [{"text": "🛒 Ver en Amazon.es", "url": url}],
            [{"text": "➕ Añadir a la cesta", "url": "https://www.amazon.es/gp/aws/cart/add.html?"
              f"AssociateTag={TAG}&ASIN.1={p['a']}&Quantity.1=1"}],
            [{"text": "🌐 Todas las ofertas de hoy",
              "url": "https://recetasdeairfryer.com/?utm_source=telegram&utm_medium=social&utm_campaign=ofertas#ofertas"}],
            [{"text": "📤 Enviar a quien tenga freidora de aire", "url": COMPARTIR}],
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
    franja = franja_pendiente(ahora, hechas) or (f"{ahora.hour:02d}:30" if prueba else None)
    if not franja:
        print("No toca oferta ahora.")
        return
    with urllib.request.urlopen(DATOS, timeout=30) as r:
        datos = json.load(r)
    if datos["f"] != str(hoy):
        print(f"Los precios son del {datos['f']}, no de hoy: no se publica.")
        return
    enviados = estado.get("enviados", {})
    p = elegir(datos["productos"], TIPOS[int(franja[:2]) % len(TIPOS)], enviados, hoy)
    if not p:
        print("No hay ofertas nuevas.")
        return
    cuerpo = mensaje(p, f"{hoy:%d/%m}", datos.get("h", ""))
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
