#!/usr/bin/env python3
"""Publica en recetasdeairfryer.com los artículos escritos a mano de articulos_manual/ cuando llega su día.

22/12/2026 (Vic: «automatizar»): cada artículo son dos archivos, <slug>.json (titulo, extracto, categorias, foto = id de
la biblioteca de medios, publicar = AAAA-MM-DD) y <slug>.html (el contenido con la plantilla del blog). Lo lanza el
workflow «Artículos automáticos». Si ya existe una entrada con ese slug, no la toca: se puede corregir en WordPress
sin que este script la pise. No manda correo a los suscriptores.

Uso: python3 articulos_manual.py [--prueba]   (--prueba: solo comprueba y dice qué publicaría)
"""
import json
import re
import sys
from pathlib import Path

from articulos_auto import HOY, PRUEBA, WEB, auth, json_de

CARPETA = Path(__file__).resolve().parent / "articulos_manual"


def comprobar(slug, ficha, contenido):
    """Fallos que impiden publicar el artículo."""
    errores = []
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug) or ficha.get("slug") != slug:
        errores.append("el slug no coincide con el nombre del archivo")
    if len(ficha.get("titulo", "")) > 70 or not 90 <= len(ficha.get("extracto", "")) <= 170:
        errores.append("título de más de 70 caracteres o extracto fuera de 90-170")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ficha.get("publicar", "")):
        errores.append("falta la fecha «publicar»")
    for enlace in re.findall(r'<a [^>]*amazon\.es[^>]*>', contenido):
        if not re.search(r"[?&]tag=freidoras[a-z0-9]*-21\b", enlace) or "sponsored" not in enlace:
            errores.append(f"enlace de Amazon sin etiqueta o sin «sponsored»: {enlace[:120]}")
    if "<h1" not in contenido or "€" in contenido:
        errores.append("falta el título del artículo o lleva precios escritos a mano")
    return errores


def ya_estan(slugs, cabeceras):
    """Los slugs que ya tienen entrada. De 50 en 50: con una consulta por artículo WordPress.com cortaba la conexión."""
    estados = "publish" if PRUEBA else "publish,draft,pending,private,future,trash"
    hay = set()
    for i in range(0, len(slugs), 50):
        hay |= {p["slug"] for p in json_de(f"{WEB}/wp-json/wp/v2/posts?slug={','.join(slugs[i:i + 50])}"
                                           f"&status={estados}&per_page=100&_fields=slug", cabeceras=cabeceras)}
    return hay


def main():
    fallos = 0
    cabeceras = {} if PRUEBA else auth()
    puestos = ya_estan(sorted(a.stem for a in CARPETA.glob("*.json")), cabeceras)
    for archivo in sorted(CARPETA.glob("*.json")):
        slug, ficha = archivo.stem, json.loads(archivo.read_text(encoding="utf-8"))
        contenido = archivo.with_suffix(".html").read_text(encoding="utf-8")
        errores = comprobar(slug, ficha, contenido)
        if errores:
            fallos += 1
            print(f"::error::{slug}: " + "; ".join(errores))
            continue
        if ficha["publicar"] > HOY:
            continue
        if slug in puestos:
            continue
        if PRUEBA:
            print(f"Se publicaría: {slug}")
            continue
        r = json_de(f"{WEB}/wp-json/wp/v2/posts", metodo="POST", cabeceras={**cabeceras, "Content-Type": "application/json"},
                    datos=json.dumps({"title": ficha["titulo"], "slug": slug, "status": "publish", "content": contenido,
                                      "excerpt": ficha["extracto"], "categories": ficha["categorias"],
                                      "featured_media": ficha["foto"],
                                      "meta": {"_jetpack_dont_email_post_to_subs": True}}).encode())
        print(f"::notice::Publicado: {r['link']}")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
