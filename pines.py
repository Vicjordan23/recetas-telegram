#!/usr/bin/env python3
"""Pins de Pinterest de las recetas de recetasdeairfryer.com, sin API ni programas de pago (22/12/2026, Vic).

Pinterest publica solo lo que encuentra en un canal RSS de una web reclamada (Ajustes > Crear Pines en bloque > Publicación
automática). Este script prepara cada día AL_DIA recetas: una imagen vertical (1000 x 1500) con la foto y el nombre, y las añade
al RSS de su tablero. El workflow «Pins de Pinterest» lo sube a la rama «pines» y el plugin RAF Pinterest lo sirve en la web:

    https://recetasdeairfryer.com/?feed=pinterest-postres   (y uno por cada tablero de TABLEROS)

Orden: primero lo recién publicado, después lo de la temporada que viene y luego el resto, repartido entre tableros.
pines.json guarda qué día salió cada receta; así ninguna se repite. En los RSS quedan las últimas EN_CANAL de cada tablero.

Uso: python3 pines.py CARPETA   (deja ahí los .jpg y .xml; CARPETA puede traer los de otros días y no se rehacen)
"""
import html
import io
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta
from email.utils import format_datetime
from itertools import zip_longest
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
WEB = "https://recetasdeairfryer.com"
IMAGENES = "https://raw.githubusercontent.com/Vicjordan23/recetas-telegram/pines/"
ESTADO = AQUI / "pines.json"
FUENTE = AQUI / "fabrica" / "motor" / "fuentes" / "Montserrat-VF.ttf"
MADRID = ZoneInfo("Europe/Madrid")
AL_DIA = 6
EN_CANAL = 100

# categoría de WordPress -> (canal, tablero, color del panel). Si una receta está en varias, vale la primera.
TABLEROS = {
    221: ("postres", "Postres en freidora de aire", "#7a2e3a"),
    223: ("pescado", "Pescado y marisco en freidora de aire", "#134e63"),
    224: ("verduras", "Verduras en freidora de aire", "#2f5d34"),
    222: ("carne", "Carne y pollo en freidora de aire", "#6b2b1a"),
    226: ("panes", "Panes y masas en freidora de aire", "#6a4a1c"),
    220: ("desayunos", "Desayunos y meriendas en freidora de aire", "#8a4b12"),
    225: ("aperitivos", "Aperitivos y picoteo en freidora de aire", "#4a2c5e"),
}

# (desde, hasta, qué recetas): la gente guarda ideas en Pinterest semanas antes de la fecha.
TEMPORADAS = [
    ("12-15", "01-04", r"roscon|canape|volovan|langostino|cordero|gambas"),
    ("01-05", "02-12", r"coulant|red-velvet|chocolate|wellington|vieiras|fresas|tarta-de-queso"),
    ("02-13", "03-28", r"torrijas|pestinos|bunuelos|bacalao|flan|croquetas|merluza"),
    ("05-01", "08-15", r"sardinas|boquerones|pimientos|brochetas|pinchos|calamares|maiz|calabacin|limon"),
    ("09-10", "10-31", r"calabaza|momias|dedos-de-bruja|castanas|huesos-de-santo|bunuelos|boniato"),
    ("11-01", "12-14", r"polvoron|mantecado|turron|roscos|jengibre|pavo|capon|pularda|cordero|cochinillo|canape|lombarda|marisco|cigala"),
]


def pedir(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (pines)"}), timeout=60) as r:
        return r.read(), r.headers


def recetas():
    """Todas las recetas publicadas, cada una con un solo tablero."""
    salida = {}
    for categoria in TABLEROS:
        pagina = paginas = 1
        while pagina <= paginas:
            cuerpo, cab = pedir(f"{WEB}/wp-json/wp/v2/posts?categories={categoria}&per_page=100&page={pagina}"
                                "&_fields=slug,date,link,title,excerpt,featured_media")
            paginas = int(cab.get("X-WP-TotalPages") or 1)
            pagina += 1
            for p in json.loads(cuerpo):
                if p["featured_media"] and p["slug"] not in salida:
                    salida[p["slug"]] = {
                        "slug": p["slug"], "fecha": p["date"][:10], "enlace": p["link"], "categoria": categoria, "foto": p["featured_media"],
                        "titulo": limpio(p["title"]["rendered"]), "texto": limpio(p["excerpt"]["rendered"])}
    return salida


def limpio(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def elegir(todas, hechos, hoy):
    """Las recetas de hoy: AL_DIA, o una por tablero el primer día."""
    quedan = [r for s, r in todas.items() if s not in hechos]
    recientes = sorted((r for r in quedan if r["fecha"] >= (hoy - timedelta(days=7)).isoformat()), key=lambda r: r["fecha"])
    md = hoy.strftime("%m-%d")
    # Una ventana puede cruzar el fin de año («12-15» a «01-04»).
    patron = next((p for a, b, p in TEMPORADAS if (a <= md <= b if a <= b else md >= a or md <= b)), None)
    de_temporada = [r for r in quedan if patron and re.search(patron, r["slug"])]
    resto = zip_longest(*([r for r in quedan if r["categoria"] == c] for c in TABLEROS))
    # Pinterest no deja conectar un canal vacío: el primer día sale al menos una receta por tablero.
    con_pin = {todas[s]["categoria"] for s in hechos if s in todas}
    estrenos = [next(r for r in [*de_temporada, *quedan] if r["categoria"] == c) for c in TABLEROS if c not in con_pin]
    orden = {r["slug"]: r for r in [*estrenos, *recientes, *de_temporada, *(r for grupo in resto for r in grupo if r)]}
    return list(orden.values())[:max(AL_DIA, len(estrenos))]


def nombre(titulo):
    """«Torrijas en freidora de aire: la versión ligera» -> «Torrijas»."""
    corto = re.split(r"\s+(?:en|con|para)\s+(?:la\s+)?(?:freidora de aire|air ?fryer)", titulo, flags=re.I)[0]
    corto = re.sub(r"\s+(?:de\s+)?(?:freidora de aire|air ?fryer)$", "", re.split(r"[:|]", corto)[0], flags=re.I)
    return corto.strip(" ,.-") or titulo


def lineas(d, texto, fuente, ancho):
    salida, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if actual and d.textlength(prueba, font=fuente) > ancho:
            salida.append(actual)
            actual = palabra
        else:
            actual = prueba
    return [*salida, actual]


def letra(tamano, peso):
    f = ImageFont.truetype(str(FUENTE), tamano)
    f.set_variation_by_axes([peso])
    return f


def imagen(foto, titulo, color):
    """1000 x 1500: foto arriba y panel de color con el nombre abajo."""
    ANCHO, ALTO, MARGEN = 1000, 1500, 70
    lienzo = Image.new("RGB", (ANCHO, ALTO), color)
    d = ImageDraw.Draw(lienzo)
    for tamano in range(96, 47, -4):
        f = letra(tamano, 800)
        texto = lineas(d, titulo, f, ANCHO - 2 * MARGEN)
        if len(texto) <= 3 and max(d.textlength(t, font=f) for t in texto) <= ANCHO - 2 * MARGEN:
            break
    paso = round(tamano * 1.12)
    panel = 70 + paso * len(texto) + 30 + 52 + 40 + 40 + 60
    alto_foto = ALTO - panel
    escala = max(ANCHO / foto.width, alto_foto / foto.height)
    grande = foto.convert("RGB").resize((round(foto.width * escala), round(foto.height * escala)), Image.LANCZOS)
    x, y = (grande.width - ANCHO) // 2, (grande.height - alto_foto) // 2
    lienzo.paste(grande.crop((x, y, x + ANCHO, y + alto_foto)), (0, 0))
    y = alto_foto + 60
    for t in texto:
        d.text((MARGEN, y), t, font=f, fill="white")
        y += paso
    y += 24
    d.text((MARGEN, y), "en freidora de aire", font=letra(44, 600), fill="#ffd9a0")
    d.text((MARGEN, ALTO - 90), "recetasdeairfryer.com", font=letra(34, 600), fill="white")
    return lienzo


def canal(clave, tablero, piezas):
    """RSS 2.0 de un tablero. piezas: [(receta, día)], de la más reciente a la más antigua."""
    e = lambda t: html.escape(t, quote=True)
    items = []
    for r, dia, bytes_ in piezas:
        enlace = f"{r['enlace']}?utm_source=pinterest&utm_medium=social&utm_campaign=pin-{r['slug']}"
        foto = f"{IMAGENES}{r['slug']}.jpg"
        cuando = format_datetime(datetime.fromisoformat(dia).replace(hour=9, tzinfo=MADRID))
        items.append(
            f"<item><title>{e(r['titulo'][:100])}</title><link>{e(enlace)}</link><guid isPermaLink=\"false\">pin-{r['slug']}</guid>"
            f"<pubDate>{cuando}</pubDate><description>{e(r['texto'][:480])}</description>"
            f"<enclosure url=\"{e(foto)}\" length=\"{bytes_}\" type=\"image/jpeg\"/></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f"<title>{e(tablero)}</title><link>{WEB}/</link><description>{e(tablero)}: recetas de recetasdeairfryer.com</description>"
            "<language>es</language>\n" + "\n".join(items) + "\n</channel></rss>\n")


def main():
    carpeta = Path(sys.argv[1])
    carpeta.mkdir(parents=True, exist_ok=True)
    hechos = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    hoy = datetime.now(MADRID).date()
    todas = recetas()
    if len(todas) < 100:
        sys.exit(f"Solo {len(todas)} recetas: la web no ha respondido bien, no se toca nada.")
    if hoy.isoformat() not in hechos.values():
        hechos |= {r["slug"]: hoy.isoformat() for r in elegir(todas, hechos, hoy)}

    vivas = set()
    for categoria, (clave, tablero, color) in TABLEROS.items():
        suyas = [(todas[s], dia) for s, dia in hechos.items() if s in todas and todas[s]["categoria"] == categoria]
        suyas = sorted(suyas, key=lambda x: x[1], reverse=True)[:EN_CANAL]
        piezas = []
        for r, dia in suyas:
            archivo = carpeta / f"{r['slug']}.jpg"
            if not archivo.exists():
                try:
                    foto = json.loads(pedir(f"{WEB}/wp-json/wp/v2/media/{r['foto']}?_fields=source_url")[0])["source_url"]
                    imagen(Image.open(io.BytesIO(pedir(foto)[0])), nombre(r["titulo"]), color).save(archivo, quality=86)
                except Exception as fallo:  # una foto rota no para las demás; se reintenta al día siguiente
                    print(f"::warning::{r['slug']}: {fallo}")
                    continue
            vivas.add(archivo.name)
            piezas.append((r, dia, archivo.stat().st_size))
        (carpeta / f"{clave}.xml").write_text(canal(clave, tablero, piezas), encoding="utf-8")
        print(f"{tablero}: {len(piezas)} pins")
    for viejo in carpeta.glob("*.jpg"):
        if viejo.name not in vivas:
            viejo.unlink()
    ESTADO.write_text(json.dumps(hechos, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(hechos)} de {len(todas)} recetas con pin.")


if __name__ == "__main__":
    main()
