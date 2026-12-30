#!/usr/bin/env python3
"""Carruseles 4:5 de Recetas de Airfryer (copia con marca propia del sistema de Chollesla). Requiere Pillow.

Uso:  py carrusel.py plan.json ofertas_recetas.json
plan.json: {"carruseles": [{"hora", "slug", "grande", "gancho", "sub", "titulo",
            "items": [["ASIN", "Nombre corto", "Frase sacada del titulo"], ...]}]}
Crea carruseles/AAAA-MM-DD/<slug>/1.jpg..N.jpg + story.jpg y textos.json. Precio y referencia salen solo de
ofertas_recetas.json (Creators API de Amazon, del dia).
"""
import io
import json
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
W, H = 1080, 1350
PAPEL, TARJETA, TINTA, OXIDO = (233, 221, 197), (253, 248, 238), (43, 36, 28), (181, 69, 27)
BLANCO, GRIS, AMARILLO, AZUL = (255, 255, 255), (110, 98, 82), (255, 205, 60), (34, 139, 214)
FUENTES = Path("C:/Windows/Fonts")
WEB, CANAL = "recetasdeairfryer.com", "t.me/recetasdeairfryer_es"
AVISO = "En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos."
TAG_FB = "freidoras002-21"  # una sola etiqueta para toda la marca


def letra(tam, tipo="negra"):
    return ImageFont.truetype(str(FUENTES / {"titular": "impact.ttf", "negra": "seguibl.ttf",
                                             "normal": "segoeui.ttf", "bold": "segoeuib.ttf"}[tipo]), tam)


def euros(c):
    return f"{c / 100:.2f}".replace(".", ",") + " €"


def partir(d, texto, fuente, ancho):
    lineas, actual = [], ""
    for p in texto.split():
        prueba = f"{actual} {p}".strip()
        if d.textlength(prueba, font=fuente) <= ancho or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    return lineas + [actual]


def bloque(d, texto, y, tam, color=TINTA, tipo="negra", maximo=3, ancho=940):
    """Texto centrado; reduce la letra hasta que cabe. Devuelve la y siguiente."""
    while True:
        f = letra(tam, tipo)
        lineas = partir(d, texto, f, ancho)
        if (len(lineas) <= maximo and all(d.textlength(x, font=f) <= ancho for x in lineas)) or tam <= 24:
            break
        tam -= 4
    for linea in lineas[:maximo]:
        d.text((W / 2, y), linea, font=f, fill=color, anchor="ma")
        y += int(tam * 1.18)
    return y


def pastilla(d, centro_y, texto, tam, fondo, color=BLANCO, x=W / 2):
    f = letra(tam)
    a = d.textlength(texto, font=f) + tam * 1.4
    d.rounded_rectangle((x - a / 2, centro_y - tam, x + a / 2, centro_y + tam), radius=tam, fill=fondo)
    d.text((x, centro_y), texto, font=f, fill=color, anchor="mm")


def lienzo(n, total, pie="Desliza →"):
    im = Image.new("RGB", (W, H), PAPEL)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 14), fill=OXIDO)
    d.rounded_rectangle((40, 42, 590, 142), radius=50, fill=TARJETA)
    logo = Image.open(AQUI / "marca" / "logo_recetas.png").convert("RGB").resize((82, 82), Image.LANCZOS)
    mascara = Image.new("L", (82, 82), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, 81, 81), fill=255)
    im.paste(logo, (52, 51), mascara)
    d.text((152, 92), "Recetas de Airfryer", font=letra(38), fill=TINTA, anchor="lm")
    d.text((W - 44, 62), f"{n}/{total}", font=letra(34, "bold"), fill=TINTA, anchor="ra")
    d.text((W - 44, 108), "#publi", font=letra(26, "normal"), fill=GRIS, anchor="ra")
    d.text((44, H - 44), WEB, font=letra(36), fill=TINTA, anchor="ls")
    if pie:
        d.text((W - 44, H - 44), pie, font=letra(36), fill=OXIDO, anchor="rs")
    return im, d


_fotos = {}


def foto(url, lado):
    if url not in _fotos:
        pet = urllib.request.Request(url.replace("_SL500_", "_SL1200_"), headers={"User-Agent": "publicador/1.0"})
        for intento in range(4):
            try:
                datos = urllib.request.urlopen(pet, timeout=60).read()
                break
            except OSError:
                if intento == 3:
                    raise
        _fotos[url] = Image.open(io.BytesIO(datos)).convert("RGB")
    im = _fotos[url]
    f = min(lado / im.width, lado / im.height)
    return im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)


def tarjeta(im, d, caja, url):
    x0, y0, x1, y1 = caja
    d.rounded_rectangle(caja, radius=36, fill=BLANCO)
    ft = foto(url, min(x1 - x0, y1 - y0) - 40)
    im.paste(ft, ((x0 + x1 - ft.width) // 2, (y0 + y1 - ft.height) // 2))


def portada(c, items, total, fecha):
    im, d = lienzo(1, total)
    y = bloque(d, c["grande"], 185, 230, OXIDO, "titular", 1)
    y = bloque(d, c["gancho"].upper(), y + 20, 100, TINTA, "titular", 3)
    y = bloque(d, c["sub"], y + 16, 40, GRIS, "bold", 2)
    n = min(3, len(items))
    lado = min((1000 - 20 * (n - 1)) // n, 1130 - y)
    x = (W - (lado * n + 20 * (n - 1))) // 2
    for it in items[:n]:
        tarjeta(im, d, (x, y + 30, x + lado, y + 30 + lado), it["img"])
        pastilla(d, y + 30 + lado, f"-{it['d']}%", 34, OXIDO, x=x + lado / 2)
        x += lado + 20
    pastilla(d, 1232, f"PRECIOS DE HOY {fecha} · PUEDEN CAMBIAR", 26, TINTA, AMARILLO)
    return im


def pagina(it, n, total, fecha, puesto):
    im, d = lienzo(n, total)
    tarjeta(im, d, (140, 170, 940, 810), it["img"])
    d.ellipse((800, 190, 1050, 440), fill=OXIDO)
    d.text((925, 315), f"-{it['d']}%", font=letra(88, "titular"), fill=BLANCO, anchor="mm")
    pastilla(d, 190, f"OFERTA {puesto}", 30, TINTA, AMARILLO, x=270)
    y = bloque(d, it["nombre"], 832, 58, TINTA, "negra", 2, 980)
    bloque(d, it["frase"], y + 2, 34, GRIS, "normal", 2, 960)
    precio, antes = euros(it["p"]), euros(it["antes"])
    fp, fa = letra(122, "titular"), letra(44, "bold")
    x = (W - d.textlength(precio, font=fp) - 36 - d.textlength(antes, font=fa)) / 2
    d.text((x, 1185), precio, font=fp, fill=OXIDO, anchor="ls")
    x += d.textlength(precio, font=fp) + 36
    d.text((x, 1185), antes, font=fa, fill=GRIS, anchor="ls")
    d.line((x, 1169, x + d.textlength(antes, font=fa), 1169), fill=TINTA, width=5)
    bloque(d, f"Precio del {fecha} en Amazon.es, puede cambiar. Tachado: precio de referencia de Amazon.",
           1210, 27, GRIS, "normal", 1, 1000)
    return im


def cierre(total):
    im, d = lienzo(total, total, "")
    y = bloque(d, "¿QUIERES MÁS OFERTAS Y RECETAS?", 210, 104, TINTA, "titular", 2)
    y = bloque(d, "Para sacarle partido a tu freidora de aire", y + 24, 42, GRIS, "bold", 2)
    for cabecera, enlace, color in (("1 · Recetas, guías y comparativas", WEB, OXIDO),
                                    ("2 · Nuestro canal de Telegram (gratis)", CANAL, AZUL)):
        y += 35
        d.rounded_rectangle((60, y, 1020, y + 220), radius=40, fill=color)
        bloque(d, cabecera, y + 28, 40, BLANCO, "bold", 1, 900)
        bloque(d, enlace, y + 92, 74, BLANCO, "negra", 1, 900)
        y += 220
    bloque(d, "Guarda este post y pásaselo a quien cocina con airfryer", y + 30, 40, OXIDO, "negra", 2)
    bloque(d, AVISO, 1200, 24, GRIS, "normal", 3, 900)
    return im


def textos(c, items, fecha):
    lista = "\n".join(f"-{i['d']}% {i['nombre']}: {euros(i['p'])}" for i in items)
    ig = (f"{c['titulo']} 👇\n\n{lista}\n\nPrecios de hoy {fecha} en Amazon.es, pueden cambiar.\n"
          f"🔖 Guárdalo para luego.\n🌐 {WEB} · 📢 {CANAL}\n"
          f"#publi {AVISO}\n#airfryer #freidoradeaire #recetasairfryer #ofertas")
    enlaces = "\n".join(f"-{i['d']}% {i['nombre']}: {euros(i['p'])}\n"
                        f"https://www.amazon.es/dp/{i['a']}?tag={TAG_FB}" for i in items)
    fb = (f"{c['titulo']} 👇\n\n{enlaces}\n\n🌐 Recetas y guías: https://{WEB}/?utm_source=facebook&utm_medium=social"
          f"&utm_campaign=carrusel&utm_content={c['slug']}\n📢 Telegram: https://{CANAL}\n"
          f"Precios de hoy {fecha}, pueden cambiar. #publi {AVISO}")
    return {"hora": c["hora"], "slug": c["slug"], "titulo": c["titulo"], "ig": ig, "fb": fb, "paginas": len(items) + 2}


def historia(carpeta):
    """Story 1080x1920 a partir de la portada. La Story automatica no admite enlace pulsable: la web va escrita."""
    im = Image.new("RGB", (W, 1920), PAPEL)
    portada_ = Image.open(carpeta / "1.jpg").convert("RGB")
    im.paste(portada_.crop((0, 160, W, 1262)), (0, 320))
    d = ImageDraw.Draw(im)
    bloque(d, "OFERTAS DE HOY EN AIRFRYER", 90, 80, OXIDO, "titular", 1)
    pastilla(d, 1620, WEB, 56, OXIDO)
    pastilla(d, 1760, CANAL, 46, AZUL)
    im.save(carpeta / "story.jpg", quality=90)


def main(plan, ofertas):
    plan = json.loads(Path(plan).read_text(encoding="utf-8"))
    ofertas = json.loads(Path(ofertas).read_text(encoding="utf-8"))
    fecha = "/".join(reversed(ofertas["f"].split("-")[1:]))
    por_asin = {p["a"]: p for p in ofertas["productos"]}
    salida = AQUI / "carruseles" / ofertas["f"]
    resumen = []
    for c in plan["carruseles"]:
        items = []
        for asin, nombre, frase in c["items"]:
            p = por_asin[asin]
            if not p["d"]:
                raise SystemExit(f"{asin} ya no tiene descuento")
            items.append(dict(p, nombre=nombre, frase=frase))
        total = len(items) + 2
        carpeta = salida / c["slug"]
        carpeta.mkdir(parents=True, exist_ok=True)
        paginas = [portada(c, items, total, fecha)]
        paginas += [pagina(it, i + 2, total, fecha, f"{i + 1}/{len(items)}") for i, it in enumerate(items)]
        paginas.append(cierre(total))
        for i, im in enumerate(paginas, 1):
            im.save(carpeta / f"{i}.jpg", "JPEG", quality=88)
        historia(carpeta)
        resumen.append(textos(c, items, fecha))
        print(c["slug"], total, "paginas")
    (salida / "textos.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
