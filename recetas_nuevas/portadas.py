#!/usr/bin/env python3
"""Portadas de 1280 px para las recetas que la tienen más pequeña: Google Discover pide al menos 1200.

Solo toca portadas propias hechas con IA («<receta>-freidora-de-aire.jpg»). Sube una copia ampliada («…-grande.jpg») y la pone como
imagen destacada; el texto de la entrada y la foto de antes no cambian. Repetirlo no duplica nada.

Uso: python3 portadas.py hacer | restaurar
"""
import io
import sys
import urllib.error

ANCHO = 1280


def ampliar(jpg):
    """La misma foto con 1280 px de ancho; si ya los tiene, sin tocar."""
    from PIL import Image  # publicar.py --html funciona sin Pillow

    foto = Image.open(io.BytesIO(jpg)).convert("RGB")
    if foto.width >= ANCHO:
        return jpg
    salida = io.BytesIO()
    foto.resize((ANCHO, round(foto.height * ANCHO / foto.width)), Image.LANCZOS).save(salida, "JPEG", quality=84, progressive=True)
    return salida.getvalue()


def entradas(cab):
    """(entrada, foto destacada) de todas las entradas publicadas que tienen."""
    from publicar import pedir

    pagina = 1
    while True:
        tanda = pedir(f"posts?per_page=100&page={pagina}&_fields=id,slug,featured_media", cab)
        ids = ",".join(str(p["featured_media"]) for p in tanda if p["featured_media"])
        fotos = {m["id"]: m for m in pedir(f"media?per_page=100&include={ids}&_fields=id,slug,source_url,alt_text,media_details", cab)} if ids else {}
        yield from ((p, fotos[p["featured_media"]]) for p in tanda if p["featured_media"] in fotos)
        if len(tanda) < 100:
            return
        pagina += 1


def main():
    import urllib.request

    from publicar import auth, pedir

    modo, cab, hechas, fallos = sys.argv[1], auth(), 0, 0
    if modo not in ("hacer", "restaurar"):
        sys.exit(__doc__)
    for p, m in list(entradas(cab)):
        nombre, ancho = m["source_url"].rsplit("/", 1)[-1], m["media_details"].get("width", 0)
        try:
            if modo == "restaurar":
                if not nombre.endswith("-freidora-de-aire-grande.jpg"):
                    continue
                nueva = pedir(f"media?slug={nombre[:-len('-grande.jpg')]}&_fields=id", cab)[0]["id"]
            else:
                if not nombre.endswith("-freidora-de-aire.jpg") or not 1000 <= ancho < 1200:
                    continue
                grande = nombre[:-4] + "-grande"
                ya = pedir(f"media?slug={grande}&_fields=id", cab)
                if ya:
                    nueva = ya[0]["id"]
                else:
                    pide = urllib.request.Request(m["source_url"], headers={"User-Agent": "Mozilla/5.0"})
                    nueva = pedir("media", cab, ampliar(urllib.request.urlopen(pide, timeout=60).read()),
                                  **{"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{grande}.jpg"'})["id"]
                    pedir(f"media/{nueva}", cab, {"alt_text": m["alt_text"], "title": f"IA: {m['alt_text']}"})
            pedir(f"posts/{p['id']}", cab, {"featured_media": nueva})
            hechas += 1
            print(f"{p['slug']}: {m['id']} -> {nueva}", flush=True)
        except (OSError, IndexError, ValueError) as e:
            fallos += 1
            detalle = e.read().decode(errors="replace")[:300] if isinstance(e, urllib.error.HTTPError) else ""
            print(f"::error::{p['slug']}: {e} {detalle}", flush=True)
    print(f"::notice::{hechas} portadas cambiadas, {fallos} con fallos")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
