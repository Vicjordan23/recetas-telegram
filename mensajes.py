#!/usr/bin/env python3
"""Lee mensajes.txt (copia de Proyectos/whatsapp-mensajes.txt) y elige el de cada franja.

Formato del archivo: bloques que empiezan con una linea  ━━━ N · TIPO ━━━  seguida del texto.
Cada bloque lleva una linea con el enlace (👉 https://recetasdeairfryer.com/...).
Solo biblioteca estandar.
"""
import random
import re
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CABECERA = re.compile(r"^━━━ (\d+) · ([^━\n]+?) ━━━[ \t]*$", re.M)
URL = re.compile(r"https://recetasdeairfryer\.com/[^\s<>\"']+")


def cargar(ruta=None):
    """Devuelve [{'n': int, 'tipo': str, 'texto': str, 'url': str}] solo con los que tienen enlace."""
    t = (ruta or AQUI / "mensajes.txt").read_text(encoding="utf-8")
    marcas = list(CABECERA.finditer(t))
    res = []
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(t)
        cuerpo = t[m.end():fin].strip()
        u = URL.search(cuerpo)
        if cuerpo and u:
            res.append({"n": int(m.group(1)), "tipo": m.group(2).strip(), "texto": cuerpo, "url": u.group(0)})
    return res


def elegir(mensajes, segundos=1800):
    """Misma semilla y misma franja que en el otro proyecto: sin estado, sin repetir hasta acabar la vuelta.
    Telegram y Facebook comparten franja, asi que a la misma hora publican el mismo mensaje."""
    ns = sorted(m["n"] for m in mensajes)
    random.Random(2026).shuffle(ns)
    n = ns[int(time.time() // segundos) % len(ns)]
    return next(m for m in mensajes if m["n"] == n)


def con_utm(url, fuente):
    """Añade UTM para medir en GA4 de qué red llegan las visitas (fuente = 'telegram' o 'facebook')."""
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}utm_source={fuente}&utm_medium=social&utm_campaign=automatico"


def sin_enlace(texto):
    """Quita la linea del enlace (en Facebook el enlace va aparte, como tarjeta)."""
    lineas = [l for l in texto.splitlines() if not URL.search(l)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lineas)).strip()
