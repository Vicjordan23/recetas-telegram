#!/usr/bin/env python3
"""Lee mensajes.txt (copia de Proyectos/whatsapp-mensajes.txt) y elige el de cada franja.

Formato del archivo: bloques que empiezan con una linea  ━━━ N · TIPO ━━━  seguida del texto.
Cada bloque lleva una linea con el enlace (👉 https://recetasdeairfryer.com/...).
Solo biblioteca estandar.
"""
import os
import random
import re
import time
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CABECERA = re.compile(r"^━━━ (\d+) · ([^━\n]+?) ━━━[ \t]*$", re.M)
URL = re.compile(r"https://recetasdeairfryer\.com/[^\s<>\"']+")


# Mensajes que caducan: (ultimo dia en que se publican, patron). Pasada esa fecha dejan de salir.
# Black Friday 2026 termina el 30/11/2026 (acordado con Vic el 09/11/2026).
CADUCAN = [(date(2026, 11, 30), re.compile(r"black friday|cyber monday", re.I))]


def _hoy():
    """HOY=AAAA-MM-DD fuerza la fecha (solo para probar)."""
    forzada = os.environ.get("HOY")
    return date.fromisoformat(forzada) if forzada else date.today()


def cargar(ruta=None):
    """Devuelve [{'n': int, 'tipo': str, 'texto': str, 'url': str}] solo con los que tienen enlace
    y no han caducado."""
    t = (ruta or AQUI / "mensajes.txt").read_text(encoding="utf-8")
    hoy = _hoy()
    marcas = list(CABECERA.finditer(t))
    res = []
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(t)
        cuerpo = t[m.end():fin].strip()
        u = URL.search(cuerpo)
        caducado = any(hoy > limite and rx.search(cuerpo) for limite, rx in CADUCAN)
        if cuerpo and u and not caducado:
            res.append({"n": int(m.group(1)), "tipo": m.group(2).strip(), "texto": cuerpo, "url": u.group(0)})
    return res


def elegir(mensajes, segundos=1800):
    """Misma semilla y misma franja que en el otro proyecto: sin estado, sin repetir hasta acabar la vuelta.
    Telegram y Facebook comparten franja, asi que a la misma hora publican el mismo mensaje."""
    ns = sorted(m["n"] for m in mensajes)
    random.Random(2026).shuffle(ns)
    n = ns[int(time.time() // segundos) % len(ns)]
    return next(m for m in mensajes if m["n"] == n)


def elegir_telegram(mensajes, con_amazon, segundos=1800):
    """Telegram alterna (Vic, 30/11/2026): en punto, una reseña con botón de Amazon; a y media, el resto
    (recetas, guias, comparativas...). con_amazon(m) dice si el mensaje lleva boton. Cada grupo da su
    propia vuelta sin repetir."""
    franja = int(time.time() // segundos)
    resenas = [m for m in mensajes if con_amazon(m)]
    resto = [m for m in mensajes if not con_amazon(m)]
    grupo = (resenas if franja % 2 == 0 else resto) or mensajes
    ns = sorted(m["n"] for m in grupo)
    random.Random(2026).shuffle(ns)
    n = ns[(franja // 2) % len(ns)]
    return next(m for m in grupo if m["n"] == n)


def con_utm(url, fuente, contenido=None):
    """Añade UTM para medir en GA4 de qué red llegan las visitas (fuente = 'telegram' o 'facebook').
    contenido (opcional) = 'tipo-numero' del mensaje, para saber qué tipo de mensaje atrae más clics."""
    sep = "&" if "?" in url else "?"
    base = f"{url}{sep}utm_source={fuente}&utm_medium=social&utm_campaign=automatico"
    return f"{base}&utm_content={contenido}" if contenido else base


def etiqueta(m):
    """'review-781', 'receta-12'... (solo minusculas, sin tildes ni espacios) para utm_content."""
    base = m["tipo"].split("(")[0].split(" enviar")[0].lower().translate(str.maketrans("áéíóúñ", "aeioun"))
    tipo = re.sub(r"[^a-z0-9]+", "", base)
    return f"{tipo}-{m['n']}"


def sin_enlace(texto):
    """Quita la linea del enlace (en Facebook el enlace va aparte, como tarjeta)."""
    lineas = [l for l in texto.splitlines() if not URL.search(l)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lineas)).strip()
