"""Textos con Gemini gratis sin quedarse a cero (22/12/2026, Vic: «que no haya días sin publicar»).

Mismo archivo en recetas-telegram, tesla-telegram, chollovoltio y chollobrico; en JavaScript, scripts/lib/gemini.mjs.

- La cuota gratuita es POR PROYECTO DE GOOGLE Y POR MODELO (medido el 22/12/2026: 20 peticiones al día por clave y modelo) y
  se renueva a medianoche del Pacífico (9:00 en Madrid): cada modelo más de la lista es cuota nueva con las mismas claves.
- Los guiones de los reels empiezan por la primera clave y pueden usar todas. Los artículos empiezan por la última y de la
  primera solo usan los modelos ligeros.
- Casi todos los fallos son 503 (Google saturado) y no cuota: se espera y se repite hasta que se acabe el plazo.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

# gemini-flash-latest y gemini-3.5-flash no están porque gastan la cuota de otro modelo de la lista
MODELOS = ("gemini-3.8-flash", "gemini-4-hydrogen", "gemini-3.6-flash", "gemini-helium", "gemini-3-flash-preview")
LIGEROS = ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
ESPERAS = (45, 90, 180, 300)  # segundos entre vueltas
_agotadas = set()  # (n.º de clave, modelo) que hoy ya no se usan


def claves():
    """Claves del secreto GEMINI_API_KEY, separadas por comas, espacios o saltos de línea."""
    return [c for c in re.split(r"[\s,]+", os.environ.get("GEMINI_API_KEY", "")) if c]


def combinaciones(todas, articulos=False):
    """[(n.º de clave, clave, modelo)] en el orden en que se prueban."""
    todas = list(enumerate(todas, 1))
    if not articulos:
        return [(n, c, m) for m in MODELOS + LIGEROS for n, c in todas]
    propias = (todas[1:] or todas)[::-1]
    reserva = propias + todas[:1] if len(todas) > 1 else propias
    return [(n, c, m) for m in MODELOS for n, c in propias] + [(n, c, m) for m in LIGEROS for n, c in reserva]


def _pedir(texto, clave, modelo, limite):
    cuerpo = json.dumps({"contents": [{"parts": [{"text": texto}]}],
                         "generationConfig": {"responseMimeType": "application/json"}}).encode()
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                                 cuerpo, {"Content-Type": "application/json", "x-goog-api-key": clave})
    with urllib.request.urlopen(req, timeout=limite) as r:
        partes = json.loads(r.read())["candidates"][0]["content"]["parts"]
    d = json.loads("".join(p["text"] for p in partes if p.get("text") and not p.get("thought")))
    return d[0] if isinstance(d, list) else d


def respuestas(texto, articulos=False, hasta=None, limite=60):
    """Va dando (modelo, JSON): quien llama se queda con la primera que le vale y, si no, pide la siguiente.

    hasta: momento (time.monotonic) en que se deja de intentar; por defecto, 3 minutos. limite: segundos por petición."""
    hasta = hasta or time.monotonic() + 180
    for vuelta in range(100):
        vivas = [x for x in combinaciones(claves(), articulos) if (x[0], x[2]) not in _agotadas]
        for n, clave, modelo in vivas:
            queda = hasta - time.monotonic()
            if queda <= 0:
                return
            try:
                d = _pedir(texto, clave, modelo, min(limite, max(5, queda)))
            except urllib.error.HTTPError as e:
                cuerpo = e.read().decode("utf-8", "replace")
                if "PerDay" in cuerpo if e.code == 429 else e.code < 500:
                    _agotadas.add((n, modelo))
                print(f"Gemini clave {n} {modelo}: HTTP {e.code}{' (hoy ya no se usa)' if (n, modelo) in _agotadas else ''}")
                continue
            except Exception as e:  # sin red, tiempo agotado o respuesta que no es el JSON pedido
                print(f"Gemini clave {n} {modelo}: {type(e).__name__}")
                continue
            print(f"Gemini: clave {n}, {modelo}")
            yield modelo, d
        pausa = ESPERAS[min(vuelta, len(ESPERAS) - 1)]
        if all((n, m) in _agotadas for n, _, m in vivas) or time.monotonic() + pausa >= hasta:
            return
        print(f"Gemini no responde; se repite en {pausa} s")
        time.sleep(pausa)
