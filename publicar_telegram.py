#!/usr/bin/env python3
"""Publica un mensaje de mensajes.txt (los de WhatsApp) en el canal de Telegram de Recetas de Airfryer.

Pensado para GitHub Actions: sin archivos de estado; el mensaje depende de la franja de 30 min
(lista barajada con semilla fija, no se repite hasta acabar la vuelta).
Variables: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (secretos), VENTANA (opcional, "08:00-23:30").

Uso:
  python publicar_telegram.py            publica el que toca ahora (respeta VENTANA)
  python publicar_telegram.py --prueba   muestra lo que publicaria, sin enviar
  python publicar_telegram.py --forzar   ignora la ventana horaria
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime

from mensajes import cargar, con_utm, elegir, etiqueta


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


TAG_TELEGRAM = "freidorastelegram-21"


def asin_de(url_base):
    """ASIN del producto de una reseña (asin_map.json, generado leyendo las páginas); None si no hay."""
    try:
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "asin_map.json")
        with open(ruta, encoding="utf-8") as f:
            return json.load(f).get(url_base)
    except Exception:
        return None


AVISO_AFILIADO = "ℹ️ El botón de Amazon es un enlace de afiliado."


def botones(m):
    """Reseña: Amazon arriba, a todo el ancho; la web debajo. Resto: solo la web."""
    filas = [[{"text": "📖 Leer en la web", "url": m["url"]}]]
    asin = asin_de(m.get("base", ""))
    if asin:
        filas.insert(0, [{"text": "🛒 Ver en Amazon.es", "url": f"https://www.amazon.es/dp/{asin}?tag={TAG_TELEGRAM}"}])
        filas.insert(1, [{"text": "➕ Añadir a la cesta", "url": "https://www.amazon.es/gp/aws/cart/add.html?"
                          f"AssociateTag={TAG_TELEGRAM}&ASIN.1={asin}&Quantity.1=1"}])
    return filas


OFERTAS = "https://raw.githubusercontent.com/Vicjordan23/tesla-telegram/main/ofertas_recetas.json"


def producto_para(hora):
    """Un accesorio o freidora del catalogo de Amazon (se turnan cada hora) para acompanar a la receta."""
    try:
        with urllib.request.urlopen(OFERTAS, timeout=30) as r:
            todos = json.load(r)["productos"]
    except Exception:
        return None
    lista = sorted((p for p in todos if p["c"] in ("accesorio", "freidora")), key=lambda p: p["a"])
    return lista[hora % len(lista)] if lista else None


def con_producto(m, p):
    """Anade al mensaje de receta la web, el producto y sus dos botones de Amazon."""
    texto = m["texto"]
    filas = [[{"text": "📖 Ver la receta", "url": m["url"]}]]
    if p:
        nombre = p["t"] if len(p["t"]) <= 70 else p["t"][:70].rsplit(" ", 1)[0] + "…"
        texto += f"\n\n🧰 Para prepararla: {nombre}"
        filas = [[{"text": "🛒 Ver en Amazon.es", "url": f"https://www.amazon.es/dp/{p['a']}?tag={TAG_TELEGRAM}"}],
                 [{"text": "➕ Añadir a la cesta", "url": "https://www.amazon.es/gp/aws/cart/add.html?"
                   f"AssociateTag={TAG_TELEGRAM}&ASIN.1={p['a']}&Quantity.1=1"}]] + filas
    texto += "\n\n🌐 Más recetas y ofertas: https://recetasdeairfryer.com"
    if p:
        texto += f"\n{AVISO_AFILIADO}"
    return {**m, "texto": texto, "filas": filas}


def preparar(m):
    """Añade UTM al enlace y, si el mensaje lleva boton de Amazon, el aviso de afiliado."""
    destino = con_utm(m["url"], "telegram", etiqueta(m))
    texto = m["texto"].replace(m["url"], destino)
    if asin_de(m["url"]):
        texto += f"\n\n{AVISO_AFILIADO}"
    return {**m, "texto": texto, "base": m["url"], "url": destino}


def enviar(token, chat, m):
    cuerpo = {
        "chat_id": chat,
        "text": m["texto"],
        "link_preview_options": {"url": m["url"], "prefer_large_media": True, "show_above_text": False},
        "reply_markup": {"inline_keyboard": m.get("filas") or botones(m)},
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
    if "--forzar" not in args and not dentro_de_ventana(os.environ.get("VENTANA", "")):
        print("Fuera de la ventana horaria; no se publica.")
        return
    import time
    if "--forzar" not in args and "--prueba" not in args and time.gmtime().tm_min >= 30:
        print("A y media van las ofertas (publicar_ofertas.py).")
        return
    recetas = [x for x in cargar() if x["tipo"].upper().startswith("RECETA")]
    m = con_producto(preparar(elegir(recetas, 3600)), producto_para(int(time.time() // 3600)))
    if "--prueba" in args:
        print(f"[#{m['n']} {m['tipo']}]\n{m['texto']}\n\nVISTA PREVIA -> {m['url']}\nBOTONES -> {m['filas']}")
        return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", ""), os.environ.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        sys.exit("Falta TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID")
    try:
        res = enviar(token, chat, m)
    except urllib.error.HTTPError as e:
        sys.exit(f"Telegram devolvio {e.code}: {e.read().decode()[:300]}")
    if res.get("ok"):
        print("Publicado", m["n"])
    else:
        sys.exit(f"Telegram devolvio error: {res}")


if __name__ == "__main__":
    main()
