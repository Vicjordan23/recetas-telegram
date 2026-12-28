#!/usr/bin/env python3
"""Pone fotos en los pasos de recetas ya publicadas que no las tienen (28/12/2026, Vic; las hacen los agentes de Muse).

Las fotos son fotos_pasos/<slug>-paso-N.jpg y NO van en main: se suben a una rama de trabajo y el workflow «Mejoras en entradas
publicadas» se lanza desde esa rama, con modo = fotos-pasos. Un paso que ya tiene foto no se toca y una foto ya subida se reutiliza,
así que repetirlo no duplica nada. Guarda cada entrada en respaldo/, como mejoras_recetas.py: se deshace igual, con modo = restaurar.

Uso: python3 fotos_pasos.py [--prueba] [--maximo N] [--solo slug,slug]     (--prueba lee la web pública y no guarda nada)
"""
import argparse
import json
import re
import sys
import uuid
from collections import defaultdict
from html import escape
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI / "recetas_nuevas")]
from articulos_auto import auth  # noqa: E402
from mejoras_recetas import RESPALDO, huella, plano, revisar  # noqa: E402
from publicar import pedir  # noqa: E402

FOTOS = AQUI / "fotos_pasos"
PASO = '<div class="raf-step">'


def huecos(html):
    """{número de paso: título} de los pasos sin foto."""
    trozos = seccion(html)[1].split(PASO)[1:]
    return {i: plano(re.search(r"<h3[^>]*>(.*?)</h3>", t, re.S)[1]) for i, t in enumerate(trozos, 1) if "<img" not in t}


def seccion(html):
    """(lo de antes, el apartado de los pasos, lo de después)."""
    i = html.find('id="af-pasos"')
    fin = html.find("</section>", i)
    if i < 0 or fin < 0 or PASO not in html[i:fin]:
        raise ValueError("no encuentro el apartado de los pasos")
    return html[:i], html[i:fin], html[fin:]


def poner(html, fotos):
    """fotos: {número de paso: (dirección, texto alternativo)}."""
    antes, pasos, despues = seccion(html)
    trozos = pasos.split(PASO)
    for n, (url, alt) in fotos.items():
        img = f'<img class="af-recipe-image" loading="lazy" width="800" height="600" src="{url}" alt="{escape(alt)}">'
        trozos[n] = trozos[n].replace("</h3>", "</h3>" + img, 1)
    return antes + PASO.join(trozos) + despues


def subir(archivo, alt, cab):
    """Sube la foto con su texto alternativo en una sola petición: WordPress.com corta si van muchas seguidas."""
    raya = uuid.uuid4().hex
    campos = "".join(f'--{raya}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'
                     for k, v in (("slug", archivo.stem), ("alt_text", alt), ("title", f"IA: {alt}")))
    cuerpo = (campos + f'--{raya}\r\nContent-Disposition: form-data; name="file"; filename="{archivo.name}"\r\n'
              "Content-Type: image/jpeg\r\n\r\n").encode() + archivo.read_bytes() + f"\r\n--{raya}--\r\n".encode()
    return pedir("media?_fields=id,source_url", cab, cuerpo, **{"Content-Type": f"multipart/form-data; boundary={raya}"})["source_url"]


def una(slug, archivos, cab, prueba):
    """Pone las fotos de una receta. Devuelve cuántas."""
    ver = "" if prueba else "&context=edit"
    p = pedir(f"posts?slug={slug}&_fields=id,title,content,link{ver}", cab)
    if not p:
        raise ValueError("no está publicada")
    p = p[0]
    antes = p["content"]["rendered" if prueba else "raw"]
    faltan = {n: t for n, t in huecos(antes).items() if n in archivos}
    if not faltan:
        return 0
    receta = plano(p["title"]["rendered"]).split(":")[0]
    alts = {n: f"{t}: {receta}" for n, t in faltan.items()}
    if prueba:
        urls = {n: archivos[n].name for n in faltan}
    else:
        nombres = ",".join(archivos[n].stem for n in faltan)
        ya = {m["slug"]: m["source_url"] for m in pedir(f"media?slug={nombres}&per_page=100&_fields=slug,source_url", cab)}
        urls = {n: ya.get(archivos[n].stem) or subir(archivos[n], alts[n], cab) for n in faltan}
    despues = poner(antes, {n: (urls[n], alts[n]) for n in faltan})
    error = revisar(antes, despues, "fotos-pasos")
    if error or despues.count("<img") != antes.count("<img") + len(faltan):
        raise ValueError(error or "no cuadra el número de fotos")
    (RESPALDO / f"{p['id']}.json").write_text(json.dumps({"id": p["id"], "slug": slug, "antes": antes, "despues": huella(despues),
                                                          "nuevo": despues if prueba else ""}, ensure_ascii=False), encoding="utf-8")
    if not prueba:
        ruta = f"posts/{p['id']}?context=edit&_fields=content"
        if huella(pedir(ruta, cab, {"content": despues})["content"]["raw"]) != huella(despues):
            pedir(ruta, cab, {"content": antes})  # WordPress ha cambiado algo al guardar: se deja como estaba y se para
            sys.exit(f"::error::{slug}: WordPress no ha guardado el texto tal cual; restaurada, y se para")
    print(f"{len(faltan)} fotos: {p['link']}", flush=True)
    return len(faltan)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prueba", action="store_true")
    ap.add_argument("--maximo", type=int, default=0)
    ap.add_argument("--solo", default="")
    o = ap.parse_args()
    solo = set(filter(None, o.solo.split(",")))
    recetas = defaultdict(dict)
    for f in sorted(FOTOS.glob("*-paso-*.jpg")):
        slug, n = f.stem.rsplit("-paso-", 1)
        recetas[slug][int(n)] = f
    if not recetas:
        sys.exit("::error::no hay fotos en fotos_pasos/: lanza el workflow desde la rama que las tiene")
    cab = {} if o.prueba else auth()
    RESPALDO.mkdir(exist_ok=True)
    total = hechas = fallos = 0
    for slug, archivos in recetas.items():
        if (solo and slug not in solo) or (o.maximo and hechas >= o.maximo):
            continue
        try:
            n = una(slug, archivos, cab, o.prueba)
            total, hechas = total + n, hechas + bool(n)
        except (ValueError, OSError) as e:
            fallos += 1
            print(f"::error::{slug}: {e}", flush=True)
    print(f"::notice::fotos-pasos: {total} fotos en {hechas} recetas, {fallos} con fallos")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
