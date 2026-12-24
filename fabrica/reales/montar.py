"""Vídeos de producto con FOTOS REALES (sin muñecos): de reales/<nombre>/guion.json a un vertical 1080x1920 revisado.

  py reales/montar.py hoja <nombre>     voz edge (gratis) + un fotograma por plano en reales/<nombre>/hoja.jpg
  py reales/montar.py video <nombre>    voz Gemini (1 petición por voz) + música + efectos + render + revisión

Reutiliza del motor la voz (motor/voz.py), la música y los efectos (motor/sonido.py) y la revisión automática
(fabrica.revisar). Lo temporal va a %USERPROFILE%/proyectos/fabrica_build/real-<nombre>/.
Si sale PUBLICABLE, deja <nombre>.mp4 y <nombre>.txt en PUBLICAR/ y ya no se rehace.

Plano: {"foto": "a01", "caja": [x0,y0,x1,y1] (píxeles de la foto), "mov": acerca|aleja|izq|der|sube|baja,
        "modo": tarjeta|lleno|cierre, "fondo": "oscuro", "rotulo": {"txt","estilo": etiqueta|beneficio|precio,"y","color","fijo"},
        "efecto": "destello", "sonido": "golpe", "desde": "palabra"}
"""
import os
import sys
sys.dont_write_bytecode = True
import json
import math
import re
import shutil
import subprocess
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "motor"))
import fabrica  # noqa: E402  (solo funciones: cuando, revisar, leer_json, escribir_json, bloquear)

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

W, H, FPS = 1080, 1920, 30
FUENTES = Path("C:/Windows/Fonts")
ROJO = (227, 25, 55)
AMARILLO = (255, 210, 63)
MARGEN = 36          # margen lateral de la tarjeta
CENTRO_Y = 0.51      # centro vertical de la tarjeta (07/12: más abajo, para que el rótulo no tape la foto)
ALTO_MAX = 1150      # alto máximo de la tarjeta: queda libre la franja del rótulo (bajo el logo) y la de subtítulos
ROTULO_Y = 0.155     # el rótulo va entre el logo y la tarjeta
SUB_Y = 0.86         # subtítulos abajo, en la franja libre (Vic 05/12: no tapar la foto)
EMPUJE = 0.035       # empujón de la foto al cortar (estilo "viral": 0.07)


PESOS = {"Black": 900, "ExtraBold": 800, "Bold": 700, "SemiBold": 600, "Medium": 500}


def fuente(nombre, tam):
    if (FUENTES / nombre).exists():
        return ImageFont.truetype(str(FUENTES / nombre), tam)
    # respaldo (09/12/2026, PC sin Montserrat instalada): fuente variable en motor/fuentes
    f = ImageFont.truetype(str(AQUI.parent / "motor" / "fuentes" / "Montserrat-VF.ttf"), tam)
    f.set_variation_by_axes([PESOS[nombre.split("-")[1].split(".")[0]]])
    return f


def suave(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def sale_atras(u):
    u = min(1.0, max(0.0, u)) - 1
    return 1 + 2.2 * u ** 3 + 1.2 * u ** 2


# ---------------------------------------------------------------- piezas gráficas
def caja_redonda(tam, radio, color):
    im = Image.new("RGBA", tam, (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, tam[0] - 1, tam[1] - 1], radio, fill=color)
    return im


def con_sombra(im, radio=18, opacidad=150, desplaza=10):
    borde = radio * 2
    base = Image.new("RGBA", (im.width + borde * 2, im.height + borde * 2 + desplaza), (0, 0, 0, 0))
    sombra = Image.new("RGBA", im.size, (0, 0, 0, opacidad))
    sombra.putalpha(im.split()[3].point(lambda a: a * opacidad // 255))
    base.paste(sombra, (borde, borde + desplaza), sombra)
    base = base.filter(ImageFilter.GaussianBlur(radio))
    base.alpha_composite(im, (borde, borde))
    return base


def rotulo_sprite(r):
    estilo, txt = r.get("estilo", "beneficio"), r["txt"]
    if estilo == "etiqueta":
        f = fuente("Montserrat-ExtraBold.ttf", 70)
        bb = f.getbbox(txt)
        w, h = bb[2] - bb[0] + 76, 116
        color = tuple(int(r.get("color", "#0E0F12")[i:i + 2], 16) for i in (1, 3, 5)) + (235,)
        im = caja_redonda((w, h), h // 2, color)
        ImageDraw.Draw(im).text((w // 2, h // 2 + 2), txt, font=f, fill="white", anchor="mm")
        return con_sombra(im)
    if estilo == "gancho":  # 17/12 formato «flash»: la frase del gancho en grande, legible sin sonido, con el chip del descuento
        f = fuente("Montserrat-Black.ttf", 84)
        lineas = txt.split("\n")
        while f.size > 56 and max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lineas) > W - 2 * MARGEN - 100:
            f = fuente("Montserrat-Black.ttf", f.size - 4)
        alto_l = int(f.size * 1.18)
        chip = r.get("chip")
        fc = fuente("Montserrat-Black.ttf", 58)
        ch = 96 if chip else 0
        w = max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lineas) + 100
        if chip:
            w = max(w, fc.getbbox(chip)[2] + 140)
        h = alto_l * len(lineas) + 56 + ch
        im = caja_redonda((w, h), 34, (14, 15, 18, 236))
        d = ImageDraw.Draw(im)
        for k, l in enumerate(lineas):
            d.text((w // 2, 28 + alto_l * k + alto_l // 2), l, font=f, fill=AMARILLO if k == len(lineas) - 1 else "white", anchor="mm")
        if chip:
            cw = fc.getbbox(chip)[2] + 64
            y = h - ch - 6
            d.rounded_rectangle([(w - cw) // 2, y, (w + cw) // 2, y + 84], 42, fill=(227, 25, 55, 255))
            d.text((w // 2, y + 44), chip, font=fc, fill="white", anchor="mm")
        return con_sombra(im)
    if estilo == "rebaja":  # precio de antes tachado, descuento y precio de hoy
        grande, media, peq = fuente("Montserrat-Black.ttf", 168), fuente("Montserrat-Bold.ttf", 64), fuente("Montserrat-SemiBold.ttf", 36)
        chip = fuente("Montserrat-Black.ttf", 52)
        antes, pct = r["antes"], r["pct"]
        w = max(grande.getbbox(txt)[2] + 120, 800)
        h = 470
        im = caja_redonda((w, h), 40, (14, 15, 18, 236))
        d = ImageDraw.Draw(im)
        ref = r.get("ref", "Antes") + " "  # «PVPR» si la referencia es el precio recomendado
        ta = ref + antes
        aw = media.getbbox(ta)[2]
        pw = chip.getbbox(pct)[2] + 48
        x = (w - aw - 28 - pw) // 2
        d.text((x, 80), ta, font=media, fill=(190, 192, 198), anchor="lm")
        d.line([(x + media.getbbox(ref)[2] - 6, 84), (x + aw + 6, 84)], fill=(227, 25, 55), width=9)
        d.rounded_rectangle([x + aw + 28, 46, x + aw + 28 + pw, 116], 35, fill=(227, 25, 55, 255))
        d.text((x + aw + 28 + pw // 2, 82), pct, font=chip, fill="white", anchor="mm")
        d.text((w // 2, 250), txt, font=grande, fill=AMARILLO, anchor="mm")
        d.text((w // 2, 400), r.get("nota", "en Amazon · precio del %s" % r["_fecha"]), font=peq, fill=(200, 202, 208), anchor="mm")
        return con_sombra(im)
    if estilo == "precio":
        grande, peq, chip = fuente("Montserrat-Black.ttf", 176), fuente("Montserrat-SemiBold.ttf", 36), fuente("Montserrat-ExtraBold.ttf", 44)
        bb = grande.getbbox(txt)
        w = max(bb[2] - bb[0] + 120, 760)
        h = 396
        im = caja_redonda((w, h), 40, (14, 15, 18, 232))
        d = ImageDraw.Draw(im)
        cw = chip.getbbox("EN AMAZON")[2] + 56
        d.rounded_rectangle([(w - cw) // 2, 30, (w + cw) // 2, 100], 35, fill=ROJO + (255,))
        d.text((w // 2, 66), "EN AMAZON", font=chip, fill="white", anchor="mm")
        d.text((w // 2, 214), txt, font=grande, fill="white", anchor="mm")
        d.text((w // 2, 346), r.get("nota", "Precio del %s" % r["_fecha"]), font=peq, fill=(200, 202, 208), anchor="mm")
        return con_sombra(im)
    f = fuente("Montserrat-Black.ttf", 76)
    lineas = txt.split("\n")
    while f.size > 48 and max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lineas) > W - 2 * MARGEN - 140:  # 17/12: que no se salga
        f = fuente("Montserrat-Black.ttf", f.size - 4)
    anchos = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lineas]
    alto_l = 92
    w, h = max(anchos) + 112, alto_l * len(lineas) + 58
    im = caja_redonda((w, h), 30, (14, 15, 18, 228))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([26, 30, 38, h - 30], 6, fill=ROJO + (255,))
    for k, l in enumerate(lineas):
        d.text((62, 29 + alto_l * k + alto_l // 2), l, font=f, fill="white", anchor="lm")
    return con_sombra(im)


# Marca activa: "tesla" (por defecto) o "recetas" (g["marca"], 07/12).
MARCA = "tesla"


def panel_cierre_voltio(p):
    w, h = W - 2 * MARGEN, 450
    im = caja_redonda((w, h), 40, (11, 23, 48, 240))
    d = ImageDraw.Draw(im)
    d.text((w // 2, 70), p.get("cierre_titulo", "Más chollos en"), font=fuente("Montserrat-SemiBold.ttf", 46), fill=(205, 207, 213), anchor="mm")
    d.text((w // 2, 160), "Chollo Voltio", font=fuente("Montserrat-Black.ttf", 92), fill="white", anchor="mm")
    d.rounded_rectangle([w // 2 - 380, 232, w // 2 + 380, 304], 36, fill=(255, 196, 0, 255))
    d.text((w // 2, 268), "chollovoltio.es", font=fuente("Montserrat-Black.ttf", 42), fill=(11, 23, 48), anchor="mm")
    d.text((w // 2, 346), "Telegram: t.me/CholloVoltio", font=fuente("Montserrat-SemiBold.ttf", 36), fill=(205, 207, 213), anchor="mm")
    if p.get("precio"):
        d.text((w // 2, 404), "%s en Amazon el %s" % (p["precio"], p["fecha_precio"][:5]),
               font=fuente("Montserrat-Medium.ttf", 30), fill=(170, 172, 180), anchor="mm")
    return con_sombra(im)


def panel_cierre(p):
    if MARCA == "voltio":
        return panel_cierre_voltio(p)
    f1, f2, f3, f4 = (fuente("Montserrat-SemiBold.ttf", 46), fuente("Montserrat-Black.ttf", 104),
                      fuente("Montserrat-Bold.ttf", 44), fuente("Montserrat-Medium.ttf", 30))
    w, h = W - 2 * MARGEN, 400
    im = caja_redonda((w, h), 40, (14, 15, 18, 236))
    d = ImageDraw.Draw(im)
    d.text((w // 2, 62), "Enlace en", font=f1, fill=(205, 207, 213), anchor="mm")
    raf = MARCA == "recetas"
    d.text((w // 2, 150), "recetasdeairfryer.com" if raf else "chollesla.es",
           font=fuente("Montserrat-Black.ttf", 62) if raf else f2, fill="white", anchor="mm")
    ancho = 360 if raf else 420
    d.rounded_rectangle([w // 2 - ancho, 222, w // 2 + ancho, 294], 36, fill=ROJO + (255,))
    d.text((w // 2, 258), "t.me/recetasdeairfryer_es" if raf else "Telegram: t.me/teslaaccesorios", font=fuente("Montserrat-Bold.ttf", 40), fill="white", anchor="mm")
    pie = ("%s en Amazon el %s · Enlace de afiliado" % (p["precio"], p["fecha_precio"][:5])
           if p.get("precio") else
           ("Enlace de afiliado de Amazon" if MARCA == "recetas" else "Accesorios Tesla en Amazon · Enlaces de afiliado"))
    d.text((w // 2, 352), pie, font=f4, fill=(170, 172, 180), anchor="mm")
    return con_sombra(im)


class Logo:
    """Logo de Chollesla arriba: cae al empezar, el sello se balancea y late, y un brillo cruza la píldora."""
    ALTO = 140          # alto del logo dentro de la píldora
    CENTRO_Y = 128      # logo más arriba (Vic 05/12)

    def _piezas_recetas(self):
        """Sello = icono de la web; texto = nombre de la marca en dos líneas."""
        d2 = self.ALTO * 2
        ico = Image.open(str(AQUI / "marca" / "logo_recetas.png")).convert("RGBA").resize((d2, d2), Image.LANCZOS)
        mascara = Image.new("L", ico.size, 0)
        ImageDraw.Draw(mascara).ellipse([4, 4, d2 - 5, d2 - 5], fill=255)
        ico.putalpha(mascara)
        texto = Image.new("RGB", (390, self.ALTO), (255, 255, 255))
        d = ImageDraw.Draw(texto)
        d.text((8, 46), "Recetas de", font=fuente("Montserrat-Bold.ttf", 46), fill=(43, 36, 28), anchor="lm")
        d.text((8, 98), "Airfryer", font=fuente("Montserrat-Black.ttf", 66), fill=(181, 69, 27), anchor="lm")
        return ico, texto

    def _piezas_voltio(self):
        d2 = self.ALTO * 2
        ico = Image.open(str(AQUI / "marca" / "logo_voltio.png")).convert("RGBA").resize((d2, d2), Image.LANCZOS)
        mascara = Image.new("L", ico.size, 0)
        ImageDraw.Draw(mascara).ellipse([4, 4, d2 - 5, d2 - 5], fill=255)
        ico.putalpha(mascara)
        texto = Image.new("RGB", (330, self.ALTO), (255, 255, 255))
        d = ImageDraw.Draw(texto)
        d.text((8, 42), "Chollo", font=fuente("Montserrat-Black.ttf", 66), fill=(11, 23, 48), anchor="lm")
        d.text((8, 102), "Voltio", font=fuente("Montserrat-Black.ttf", 66), fill=(226, 154, 0), anchor="lm")
        return ico, texto

    def __init__(self):
        if MARCA == "voltio":
            self.sello, self.texto = self._piezas_voltio()
            return self._montar()
        if MARCA == "recetas":
            self.sello, self.texto = self._piezas_recetas()
            return self._montar()
        orig = Image.open(str(AQUI / "marca" / "logo_original.webp")).convert("RGB")
        k = self.ALTO / 580.0
        sello = orig.crop((40, 40, 622, 622)).resize((int(582 * k * 2), int(582 * k * 2)), Image.LANCZOS)  # a doble tamaño
        mascara = Image.new("L", sello.size, 0)
        ImageDraw.Draw(mascara).ellipse([4, 4, sello.width - 5, sello.height - 5], fill=255)
        self.sello = sello.convert("RGBA")
        self.sello.putalpha(mascara)
        self.texto = orig.crop((622, 40, 1930, 622)).resize((int(1308 * k), int(582 * k)), Image.LANCZOS)
        self._montar()

    def _montar(self):
        ss = self.sello.width // 2
        self.w, self.h = 24 + ss + 6 + self.texto.width + 30, self.ALTO + 30
        pil = caja_redonda((self.w, self.h), self.h // 2, (255, 255, 255, 255))
        pil.paste(self.texto, (24 + ss + 6, 15))
        self.pildora = pil
        self.base = con_sombra(pil, radio=16, opacidad=140, desplaza=8)
        self.margen = 32  # borde que añade con_sombra (radio * 2)
        self.brillo = Image.new("RGBA", (70, self.h), (255, 255, 255, 0))
        d = ImageDraw.Draw(self.brillo)
        for x in range(70):
            d.line([(x, 0), (x, self.h)], fill=(255, 255, 255, int(110 * math.sin(math.pi * x / 69))))
        self.mascara_pildora = pil.split()[3]

    def pintar(self, lienzo, t):
        entra = sale_atras(t / 0.5) if t < 0.5 else 1.0
        dy = int(-260 * (1 - entra))
        flota = math.sin(t * 2 * math.pi / 2.4) * 4
        x0 = (W - self.base.width) // 2
        y0 = int(self.CENTRO_Y - self.base.height / 2 + dy + flota)
        capa = self.base.copy()
        fase = (t % 3.2) / 3.2
        if 0.55 < fase < 0.9:  # brillo que cruza la píldora
            bx = int((fase - 0.55) / 0.35 * (self.w + 140)) - 70
            luz = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            luz.paste(self.brillo, (bx, 0))
            luz.putalpha(Image.composite(luz.split()[3], Image.new("L", luz.size, 0), self.mascara_pildora))
            capa.alpha_composite(luz, (self.margen, self.margen))
        latido = 1 + 0.07 * max(0.0, math.sin(t * 2 * math.pi / 1.6)) ** 8
        giro = 9 * math.sin(t * 2 * math.pi / 1.6 + 0.6)
        tam = max(2, int(self.sello.width / 2 * latido))
        s = self.sello.rotate(giro, Image.BICUBIC).resize((tam, tam), Image.LANCZOS)
        cx = self.margen + 24 + self.sello.width // 4
        cy = self.margen + self.h // 2
        capa.alpha_composite(s, (cx - tam // 2, cy - tam // 2))
        lienzo.alpha_composite(capa, (x0, y0))


def marca():
    return Logo()


# ---------------------------------------------------------------- planos
class Plano:
    def __init__(self, p, t, fin, fotos, extra):
        self.p, self.t, self.fin = p, t, fin
        self.modo = p.get("modo", "tarjeta")
        src = fotos[p["foto"]]
        x0, y0, x1, y1 = p.get("caja", [0, 0, src.width, src.height])
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(src.width, x1), min(src.height, y1)
        if self.modo == "lleno":
            self.cw, self.ch, self.cx, self.cy = W, H, 0, 0
        else:
            aspecto = p.get("aspecto") or min(1.05, max(0.75, (x1 - x0) / float(y1 - y0)))
            self.cw = W - 2 * MARGEN
            self.ch = int(round(self.cw / aspecto))
            centro = 0.30 if self.modo == "cierre" else CENTRO_Y
            if self.modo == "cierre":
                self.ch = min(self.ch, 640)
            elif self.ch > ALTO_MAX:  # tarjeta alta: se estrecha sin deformar
                self.ch = ALTO_MAX
                self.cw = int(round(ALTO_MAX * aspecto))
            self.cx, self.cy = (W - self.cw) // 2, int(H * centro - self.ch / 2)
        # caja de la foto con el aspecto de la tarjeta (recorta lo que sobre, sin deformar)
        ar = self.cw / float(self.ch)
        bw, bh = x1 - x0, y1 - y0
        if bw / float(bh) > ar:
            nw = bh * ar
            x0, x1 = x0 + (bw - nw) / 2, x0 + (bw + nw) / 2
        else:
            nh = bw / ar
            y0, y1 = y0 + (bh - nh) / 2, y0 + (bh + nh) / 2
        self.caja, self.src = (x0, y0, x1, y1), src
        self.ampliacion = self.cw / float(x1 - x0)
        # fondo: la misma foto muy difuminada y oscurecida
        pequena = src.crop((int(x0), int(y0), int(x1), int(y1))).resize((54, 96))
        if p.get("fondo") == "oscuro" or self.modo == "lleno":
            fondo = Image.new("RGB", (W, H), (12, 13, 16))
        else:
            fondo = pequena.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC)
            fondo = Image.blend(fondo, Image.new("RGB", (W, H), (8, 9, 12)), 0.58)
        self.fondo = fondo
        self.mascara = None
        if self.modo != "lleno":
            self.mascara = Image.new("L", (self.cw, self.ch), 0)
            ImageDraw.Draw(self.mascara).rounded_rectangle([0, 0, self.cw - 1, self.ch - 1], 34, fill=255)
            sombra = Image.new("RGBA", (self.cw + 80, self.ch + 80), (0, 0, 0, 0))
            ImageDraw.Draw(sombra).rounded_rectangle([40, 52, self.cw + 40, self.ch + 52], 34, fill=(0, 0, 0, 170))
            self.fondo = self.fondo.convert("RGBA")
            self.fondo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)), (self.cx - 40, self.cy - 40))
            self.fondo = self.fondo.convert("RGB")
        r = p.get("rotulo")
        self.rotulo = None
        if r:
            r = dict(r, _fecha=extra["fecha_precio"][:5])
            spr = rotulo_sprite(r)
            ry = r.get("y", 0.22 if r.get("estilo") in ("precio", "rebaja") else ROTULO_Y)
            self.rotulo = (spr, r, int(H * ry - spr.height / 2))
        self.cierre = panel_cierre(extra) if self.modo == "cierre" else None

    def caja_en(self, u):
        mov = self.p.get("mov", "acerca")
        x0, y0, x1, y1 = self.caja
        w, h = x1 - x0, y1 - y0
        z0, z1 = {"acerca": (1.0, 1.10), "aleja": (1.10, 1.0)}.get(mov, (1.08, 1.08))
        e = suave(u) * 0.85 + u * 0.15
        z = z0 + (z1 - z0) * e
        golpe = max(0.0, 1 - u * (self.fin - self.t) / 0.28)  # pequeño empuje al entrar
        z *= 1 + EMPUJE * golpe * golpe
        cw, ch = w / z, h / z
        libre_x, libre_y = (w - cw) / 2, (h - ch) / 2
        dx = {"izq": 1, "der": -1}.get(mov, 0) * libre_x * (1 - 2 * e)
        dy = {"sube": 1, "baja": -1}.get(mov, 0) * libre_y * (1 - 2 * e)
        cx, cy = x0 + w / 2 + dx, y0 + h / 2 + dy
        return (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)

    def dibujar(self, t, subs, marca_im):
        u = (t - self.t) / max(0.01, self.fin - self.t)
        lienzo = self.fondo.copy()
        foto = self.src.transform((self.cw, self.ch), Image.EXTENT, self.caja_en(u), Image.BICUBIC)
        if self.mascara is None:
            lienzo.paste(foto, (0, 0))
        else:
            lienzo.paste(foto, (self.cx, self.cy), self.mascara)
        lienzo = lienzo.convert("RGBA")
        marca_im.pintar(lienzo, t)
        if self.cierre is not None:
            a = 1.0 if self.p.get("fijo") else suave((t - self.t) / 0.3)
            spr = self.cierre if a >= 1 else _alfa(self.cierre, a)
            lienzo.alpha_composite(spr, ((W - spr.width) // 2, int(H * 0.53) + int(30 * (1 - a))))
        if self.rotulo:
            spr, r, y = self.rotulo
            k = 1.0 if r.get("fijo") else (t - self.t - 0.08) / 0.3
            if k > 0:
                a = min(1.0, k)
                esc = 0.9 + 0.1 * sale_atras(k) if k < 1 else 1.0
                s = spr if esc == 1.0 else spr.resize((max(1, int(spr.width * esc)), max(1, int(spr.height * esc))), Image.BICUBIC)
                if a < 1:
                    s = _alfa(s, a)
                lienzo.alpha_composite(s, ((W - s.width) // 2, y + (spr.height - s.height) // 2 + int(36 * (1 - a))))
        if self.p.get("circulo") and self.mascara is not None:
            self._circulo(lienzo, t, u)
        if subs is not None:
            lienzo.alpha_composite(subs, (0, int(H * SUB_Y) - subs.height // 2))
        if self.p.get("efecto") == "destello":
            f = max(0.0, 1 - (t - self.t) / 0.22)
            if f > 0:
                lienzo = Image.blend(lienzo, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.55 * f)
        return lienzo.convert("RGB")

    def _circulo(self, lienzo, t, u):
        """Círculo rojo que se dibuja solo alrededor de un detalle (07/12, copiado de los Shorts virales).
        "circulo": [x, y, radio] en píxeles de la foto; "circulo_desde": segundos tras el corte (0.3)."""
        x, y, r = self.p["circulo"]
        p = (t - self.t - self.p.get("circulo_desde", 0.3)) / 0.35
        if p <= 0:
            return
        bx0, by0, bx1, by1 = self.caja_en(u)
        k = self.cw / (bx1 - bx0)
        cx, cy, rr = self.cx + (x - bx0) * k, self.cy + (y - by0) * k, r * k
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        caja = [cx - rr, cy - rr * 0.82, cx + rr, cy + rr * 0.82]
        fin = -100 + 370 * suave(min(1.0, p))
        d.arc(caja, -100, fin, fill=(0, 0, 0, 150), width=22)
        d.arc(caja, -100, fin, fill=ROJO + (255,), width=13)
        recorte = Image.new("L", (W, H), 0)
        recorte.paste(self.mascara, (self.cx, self.cy))
        capa.putalpha(Image.composite(capa.split()[3], Image.new("L", (W, H), 0), recorte))
        lienzo.alpha_composite(capa)


def _alfa(im, a):
    im = im.copy()
    im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    return im


# ---------------------------------------------------------------- subtítulos
class Subtitulos:
    def __init__(self, voz, dur, por=3, salto=False):
        """por: palabras por grupo (3 de siempre; 2 en el estilo viral del 07/12).
        salto: cada grupo nuevo entra con un pequeño rebote, como en los Shorts más vistos."""
        self.grupos, self.cache, self.salto = [], {}, salto
        self.f = fuente("Montserrat-Black.ttf", 98 if por <= 2 else 86)
        for l in voz["lineas"]:
            pal = l["palabras"]
            for i in range(0, len(pal), por):
                g = pal[i:i + por]
                fin = pal[i + por]["t"] if i + por < len(pal) else l["t1"] + 0.12
                self.grupos.append((g[0]["t"], fin, g))

    def en(self, t):
        for k, (a, b, g) in enumerate(self.grupos):
            if a <= t < b:
                activa = max([i for i, p in enumerate(g) if p["t"] <= t] or [0])
                clave = (k, activa)
                if clave not in self.cache:
                    self.cache = {clave: self._pintar(g, activa)}
                im = self.cache[clave]
                p = (t - a) / 0.16
                if self.salto and p < 1:
                    esc = 0.72 + 0.28 * sale_atras(p)
                    w, h = max(1, int(im.width * esc)), max(1, int(im.height * esc))
                    peq = im.resize((w, h), Image.BICUBIC)
                    im = Image.new("RGBA", (W, im.height), (0, 0, 0, 0))
                    im.alpha_composite(peq, ((W - w) // 2, (im.height - h) // 2))
                return im
        return None

    def _pintar(self, g, activa):
        palabras = [p["w"].replace("\u00a0", " ") for p in g]
        f = self.f
        while True:
            esp = f.getbbox(" ")[2] or 22
            anchos = [f.getbbox(w)[2] - f.getbbox(w)[0] for w in palabras]
            total = sum(anchos) + esp * (len(palabras) - 1)
            if total <= W - 110 or f.size <= 56:
                break
            f = fuente("Montserrat-Black.ttf", f.size - 6)
        im = Image.new("RGBA", (W, 170), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = (W - total) // 2
        for i, (w, a) in enumerate(zip(palabras, anchos)):
            d.text((x, 85), w, font=f, fill=AMARILLO if i == activa else (255, 255, 255), anchor="lm",
                   stroke_width=10, stroke_fill=(0, 0, 0))
            x += a + esp
        return im


# ---------------------------------------------------------------- montaje
def preparar_planos(g, v, fotos):
    planos = []
    for i, l in enumerate(v["lineas"]):
        for j, orig in enumerate(g["lineas"][i].get("planos", [])):
            if j and "desde" not in orig:
                sys.exit("Línea %s, plano %d: falta «desde»" % (l["id"], j + 1))
            t = (0.0 if not planos else l["t0"] - 0.05) if j == 0 else fabrica.cuando(orig["desde"], l, None)
            if planos and t <= planos[-1][1]["t"]:
                sys.exit("Línea %s, plano %d: empieza antes que el anterior" % (l["id"], j + 1))
            planos.append([orig, {"t": round(t, 3), "linea": l["id"]}])
    return planos


def linea_tiempo(g, v, planos, dur):
    por_id = {l["id"]: l for l in v["lineas"]}
    musica = [{"t": 0.0 if k == 0 else round(fabrica.cuando(m.get("desde"), por_id[m["linea"]], por_id[m["linea"]]["t0"] - 0.05), 3),
               "estilo": m["estilo"], "vol": m.get("vol", 1.0)} for k, m in enumerate(g["musica"])]
    tl_planos = []
    for orig, info in planos:
        t = info["t"]
        rot = [{"t": t + 0.08, "estilo": "caja"}] if orig.get("rotulo") and not orig["rotulo"].get("fijo") else []
        efe = [{"tipo": orig["efecto"], "t": t}] if orig.get("efecto") else []
        son = [{"tipo": orig["sonido"], "t": t, "vol": 0.5}] if orig.get("sonido") else []
        tl_planos.append({"t": t, "decorado": orig["foto"] + str(orig.get("caja")), "rotulos": rot, "efectos": efe,
                          "sonidos": son, "actores": [], "objetos": []})
    return {"fps": FPS, "dur": dur, "lineas": v["lineas"], "planos": tl_planos, "musica": musica,
            "semilla": int(sum(map(ord, g["titulo"]))) * 7919 % 9999991}


def avisos_de(planos_obj, dur):
    avisos = []
    for k, pl in enumerate(planos_obj):
        d = pl.fin - pl.t
        if not 1.2 <= d <= 2.9:
            avisos.append("plano %d (%s) dura %.1f s" % (k + 1, pl.p["foto"], d))
        if pl.ampliacion > 1.7:
            avisos.append("plano %d (%s) amplía la foto x%.2f (puede verse blanda)" % (k + 1, pl.p["foto"], pl.ampliacion))
    return avisos


def construir(g, v, carpeta):
    fotos = {}
    for f in sorted((carpeta / "fotos").glob("*.jpg")):
        fotos[f.stem] = Image.open(f).convert("RGB")
    dur = round(v["fin"] + g.get("cola", 0.6), 3)
    planos = preparar_planos(g, v, fotos)
    objs = []
    for k, (orig, info) in enumerate(planos):
        fin = planos[k + 1][1]["t"] if k + 1 < len(planos) else dur
        objs.append(Plano(orig, info["t"], fin, fotos, g["producto"]))
    return planos, objs, dur


def fotograma(objs, subs, marca_im, t):
    pl = next(p for p in reversed(objs) if p.t <= t + 1e-6)
    return pl.dibujar(t, subs.en(t), marca_im)


def hoja(objs, subs, destino):
    marca_im = marca()
    col, aw = 6, 216
    ah = int(aw * H / W)
    filas = (len(objs) + col - 1) // col
    im = Image.new("RGB", (col * aw, filas * (ah + 22)), "white")
    d = ImageDraw.Draw(im)
    for k, pl in enumerate(objs):
        t = pl.t + (pl.fin - pl.t) * 0.6
        f = fotograma(objs, subs, marca_im, t).resize((aw, ah), Image.LANCZOS)
        x, y = (k % col) * aw, (k // col) * (ah + 22)
        im.paste(f, (x, y + 22))
        d.text((x + 4, y + 4), "%d %s %.1fs x%.2f" % (k + 1, pl.p["foto"], pl.fin - pl.t, pl.ampliacion), fill="red")
    im.save(str(destino), quality=88)


def nivel_lufs(ff, wav):
    p = subprocess.run([ff, "-hide_banner", "-i", str(wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    txt = p.stderr.decode("utf-8", "replace")
    i, pk = re.findall(r"I:\s+(-?[\d.]+) LUFS", txt), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", txt)
    return (float(i[-1]) if i else None), (float(pk[-1]) if pk else None)


def ajustar_volumen(ff, build):
    """Deja la mezcla cerca de -14 LUFS sin pasar de -1 dB de pico (la revisión pide -16,5 a -12,5 y pico < -0,3)."""
    import numpy as np
    import wave
    lufs, pico = nivel_lufs(ff, build / "audio.wav")
    if lufs is None:
        return "sin medida"
    with wave.open(str(build / "audio.wav"), "rb") as f:
        prm, base = f.getparams(), np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768.0
    techo = 10 ** (-2.2 / 20)  # limitador suave (el AAC se pasa ~1 dB: 06/12 un vídeo salió con +0,1 dB)
    objetivo, ganancia = -14.0, -14.0 - lufs
    for _ in range(3):
        s = techo * np.tanh(base * 10 ** (ganancia / 20) / techo)
        with wave.open(str(build / "audio.wav"), "wb") as f:
            f.setparams(prm)
            f.writeframes((s * 32767).astype(np.int16).tobytes())
        medido = nivel_lufs(ff, build / "audio.wav")[0]
        if medido is None or abs(medido - objetivo) < 0.3:
            break
        ganancia += objetivo - medido
    lufs2, pico2 = nivel_lufs(ff, build / "audio.wav")
    return "%.1f -> %.1f LUFS, pico %.1f dB" % (lufs, lufs2, pico2)


def render(objs, subs, dur, build, ff):
    marca_im = marca()
    salida = build / "video.mp4"
    n = int(math.ceil(dur * FPS))
    cmd = [ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
           "-r", str(FPS), "-i", "-", "-i", str(build / "audio.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "%.3f" % dur,
           "-movflags", "+faststart", str(salida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        proc.stdin.write(fotograma(objs, subs, marca_im, i / float(FPS)).tobytes())
        if i % 150 == 0:
            print("  fotograma %d/%d" % (i, n), flush=True)
    proc.stdin.close()
    if proc.wait():
        sys.exit("ffmpeg falló")
    return salida


def textos_promo(g, p):
    """Vídeo de promoción del canal de Telegram y de la web (sin producto ni precio)."""
    aviso = "En la web y en Telegram hay enlaces de afiliado de Amazon: como afiliado, obtengo ingresos por las compras adscritas que cumplen los requisitos."
    ia = "Imágenes: capturas del canal de Telegram y de la web de Chollesla. Voz creada con IA."
    etiquetas = "#Tesla #AccesoriosTesla #ModelY #Model3 #Chollos #publi"
    web = lambda red: "https://chollesla.es/?utm_source=%s&utm_medium=social&utm_campaign=%s" % (red, p["campana"])
    bloques = []
    for red in ("YouTube", "TikTok", "Instagram", "Facebook", "Pinterest"):
        r = red.lower()
        cuerpo = ["## " + red, "TITULO: " + g["titulo"], g["resumen"]]
        if red in ("YouTube", "Pinterest", "Facebook"):
            cuerpo += ["Web: " + web(r), "Telegram: https://t.me/teslaaccesorios"]
        else:
            cuerpo += ["Web: chollesla.es · Telegram: t.me/teslaaccesorios (enlaces en la bio)."]
        cuerpo += [aviso, ia, etiquetas, "ENLACE: " + (web(r) if red != "TikTok" and red != "Instagram" else "https://t.me/teslaaccesorios"), ""]
        bloques.append("\n".join(cuerpo))
    fuentes = ["## Notas (no publicar)", "Fotos: " + g["fotos_origen"],
               "Al publicar: marca «contenido de marca» (hay enlaces de afiliado) y «contenido generado por IA» (la voz es de IA).", ""]
    return "\n".join(bloques + fuentes)


def textos_recetas(g, p):
    """Textos de Recetas de Airfryer (Vic 07/12): cortos, sin hashtags, con precio; botones en Telegram."""
    # 09/12: un ID de seguimiento de Amazon por red
    tags = {"YouTube": "freidorasyoutube-21", "TikTok": "freidorastiktok-21", "Instagram": "freidorasinstagram-21",
            "Facebook": "freidorasfacebook-21", "Pinterest": "freidoraspinterest-21", "Telegram": "freidorastelegram-21"}
    web = lambda red: "%s?utm_source=%s&utm_medium=social&utm_campaign=%s" % (p["ficha_web"], red, p["campana"])
    base = ["🔥 " + p["corto"], ""]
    if p.get("precio"):
        base += ["💶 PRECIO: %s (el %s)" % (p["precio"], p["fecha_precio"][:5]), ""]
    base += [p.get("frase") or g["resumen"], ""]
    aviso = "Enlace de afiliado de Amazon. Voz creada con IA."
    bloques = []
    for red in ("YouTube", "TikTok", "Instagram", "Facebook", "Pinterest", "Telegram"):
        amazon = "https://www.amazon.es/dp/%s?tag=%s" % (p["asin"], tags[red])
        cuerpo = ["## " + red, "TITULO: " + g["titulo"]] + base
        if red in ("YouTube", "Pinterest", "Facebook"):
            cuerpo += ["🌐 Ficha y recetas: " + web(red.lower()), "🛒 Comprar: " + amazon]
        elif red != "Telegram":
            cuerpo += ["👉 Ficha, precio y recetas en recetasdeairfryer.com (enlace en la bio)"]
        cuerpo += [aviso]
        if red == "Telegram":
            cuerpo += ["BOTON: 🛒 Comprar en Amazon | " + amazon,
                       "BOTON: 🔥 Más en recetasdeairfryer.com | " + web("telegram"),
                       "BOTON: 📘 Síguenos en Facebook | https://www.facebook.com/1144067245466140"]
        cuerpo += ["ENLACE: " + amazon, ""]
        bloques.append(chr(10).join(cuerpo))
    fuentes = ["## Fuentes y notas (no publicar)", "Fotos: " + g["fotos_origen"]]
    fuentes += ["- %s: %s" % (d["dato"], " | ".join(d["fuentes"])) for d in g["datos"]]
    return chr(10).join(bloques + fuentes + [""])


def textos_voltio(g, p):
    """Sin enlace de Amazon: los vídeos llevan a la ficha de chollovoltio.es y al Telegram (16/12: web en el texto;
    Instagram y TikTok no tienen enlace pulsable en la descripción: «enlace en la bio»; Facebook lo pone en el primer comentario)."""
    web = lambda red: "%s?utm_source=%s&utm_medium=social&utm_campaign=%s" % (p["ficha_web"], red, p["campana"])
    salida = []
    for red in ("Facebook", "Instagram", "TikTok"):
        enlace = web(red.lower())
        linea_web = "🌐 Ficha con fotos y precio: " + enlace if red == "Facebook" else "🌐 Ficha y más chollos: chollovoltio.es (enlace en la bio)"
        base = ["⚡ %s" % (g.get("resumen") or p["corto"]), "💶 %s en Amazon (precio del %s)" % (p["precio"], p["fecha_precio"][:5]), "",
                linea_web, "📢 Telegram: t.me/CholloVoltio", "",
                "#CocheElectrico #Chollos #AccesoriosCoche %s" % p.get("etiqueta_extra", "")]
        salida.append("\n".join(["## " + red, "TITULO: " + g["titulo"]] + base + [""]))
    return "\n".join(salida)


def textos(g, nombre):
    p = g["producto"]
    if g.get("marca") == "voltio":
        return textos_voltio(g, p)
    if g.get("marca") == "recetas":
        return textos_recetas(g, p)
    if p.get("promo"):
        return textos_promo(g, p)
    corto, precio, fecha = p["corto"], p["precio"], p["fecha_precio"][:5]
    resumen = g["resumen"]
    etiquetas = " ".join(dict.fromkeys(("#Tesla #AccesoriosTesla #ModelY #Juniper %s #publi" % p.get("etiqueta_extra", "")).split()))
    aviso = "En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos."
    linea_precio = "%s en Amazon (precio del %s)." % (precio, fecha)
    ia = "Fotos reales del producto (ficha de Amazon del vendedor). Voz creada con IA."
    amazon = "https://www.amazon.es/dp/%s?tag=" % p["asin"]
    web = lambda red: "%s?utm_source=%s&utm_medium=social&utm_campaign=%s" % (p["ficha_web"], red, p["campana"])
    bloques = []
    # 09/12: un ID de seguimiento de Amazon por red (para saber de dónde vienen las ventas)
    for red, tag in (("YouTube", "teslayoutube-21"), ("TikTok", "teslatiktok-21"), ("Instagram", "teslainstagram-21"),
                     ("Facebook", "teslafacebook-21"), ("Pinterest", "teslapinterest-21")):
        r = red.lower()
        cuerpo = ["## " + red, "TITULO: " + (g["titulo"] if red != "Pinterest" else p["nombre"])]
        if red in ("YouTube", "Pinterest", "Facebook"):
            # 08/12 (objetivo 200 €/mes): los enlaces, arriba del todo, que es lo que se ve sin desplegar; Facebook no tiene enlace en la bio
            # 22/12 (Vic): la web, primero: los reels tienen que llevar visitas a la web
            cuerpo += ["👉 Más fotos y compatibilidad: " + web(r), "🛒 %s en Amazon: %s" % (precio, amazon + tag),
                       "📢 Chollos cada día en Telegram: https://t.me/teslaaccesorios", "", resumen + " (precio del %s)." % fecha]
        else:
            cuerpo += [resumen, linea_precio, "👉 Ficha, fotos y compatibilidad en chollesla.es (enlace en la bio)", "📢 Telegram: t.me/teslaaccesorios"]
        cuerpo += [aviso, ia, etiquetas, "ENLACE: " + (web(r) if red in ("YouTube", "Pinterest") else amazon + tag), ""]
        bloques.append("\n".join(cuerpo))
    fuentes = ["## Fuentes y notas (no publicar)", "Fotos: " + g["fotos_origen"]]
    fuentes += ["- %s: %s" % (d["dato"], " | ".join(d["fuentes"])) for d in g["datos"]]
    fuentes += ["Al publicar: marca «contenido de marca» (es publicidad con enlace de afiliado) y «contenido generado por IA» (la voz es de IA).", ""]
    return "\n".join(bloques + fuentes)


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("hoja", "video") or not re.match(r"^[a-z0-9-]+$", args[1]):
        sys.exit(__doc__)
    orden, nombre = args[:2]
    carpeta = AQUI / nombre
    g = fabrica.leer_json(carpeta / "guion.json")
    if not g:
        sys.exit("No existe %s" % (carpeta / "guion.json"))
    final = "real-" + nombre
    if g.get("marca") != "recetas" and not g.get("sin_telegram"):  # Vic 07/12: el cierre de Chollesla recomienda siempre la web y el canal de Telegram
        for l in g["lineas"]:
            if any(p.get("modo") == "cierre" for p in l.get("planos", [])) and "telegram" not in l["texto"].lower():
                l["texto"] = l["texto"].rstrip(" .") + ". Y más chollos en nuestro canal de Telegram."
    global MARCA, ROJO
    if g.get("marca") == "recetas":
        MARCA, ROJO = "recetas", (181, 69, 27)
        final = "raf-" + nombre
    if g.get("marca") == "voltio":
        MARCA, ROJO = "voltio", (20, 96, 200)
        final = "voltio-" + nombre
    if (fabrica.PUBLICAR / (final + ".mp4")).exists():
        sys.exit("Este vídeo ya está terminado y no se rehace (norma de Vic).")
    build = fabrica.BASE / final
    build.mkdir(parents=True, exist_ok=True)
    fabrica.bloquear(build)
    import imageio_ffmpeg
    import sonido
    import voz as modulo_voz
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    reloj = time.time()
    if orden != "hoja":
        os.environ["VOZ_EDGE_FINAL"] = "1"  # si Gemini no puede (límite diario), la voz Edge cuenta como definitiva
    v = modulo_voz.generar(g, carpeta / "voz", build, "edge" if orden == "hoja" else os.environ.get("VOZ_PROVEEDOR", "auto"))
    planos, objs, dur = construir(g, v, carpeta)
    viral = g.get("estilo", "viral") == "viral"  # 07/12: fórmula viral (reales/FORMULA_VIRAL.md), la de siempre desde ahora; "clasico" para la antigua
    if viral:
        global EMPUJE
        EMPUJE = 0.07
    subs = Subtitulos(v, dur, 2 if viral else 3, viral)
    avisos = avisos_de(objs, dur)
    print("voz %s · %.1f s · %d planos · %d peticiones" % (v["proveedor"], dur, len(objs), v["peticiones"]))
    for a in avisos + ["voz: " + x for x in v["frases_raras"]]:
        print("aviso:", a)
    if dur > fabrica.MAXIMO:
        sys.exit("Dura %.1f s: acorta el guion" % dur)
    if orden == "hoja":
        hoja(objs, subs, carpeta / "hoja.jpg")
        return print("hoja en", carpeta / "hoja.jpg")
    if v["borrador"]:
        sys.exit("La voz ha salido como borrador: no se renderiza.")
    (build / "web").mkdir(parents=True, exist_ok=True)
    fabrica.escribir_json(build / "web" / "timeline.json", linea_tiempo(g, v, planos, dur))
    print("sonidos:", sonido.mezclar(build))
    print("volumen:", ajustar_volumen(ff, build))
    malas = sonido.comprobar_voz(build / "audio.wav", build, ff)[0]
    if malas:
        sys.exit("NO SE HA RENDERIZADO. Antes hay que corregir el sonido:\n- " + "\n- ".join(malas))
    video = render(objs, subs, dur, build, ff)
    rev = fabrica.revisar(video, build, v, avisos, [])
    medidas = {"orden": orden, "peticiones_gemini": v["peticiones"], "segundos": round(time.time() - reloj, 1),
               "hora": time.strftime("%Y-%m-%d %H:%M"), "revision": rev}
    fabrica.escribir_json(carpeta / "revision.json", medidas)
    print(json.dumps(rev["medidas"], ensure_ascii=False))
    if rev["publicable"]:
        fabrica.PUBLICAR.mkdir(exist_ok=True)
        shutil.copy2(str(video), str(fabrica.PUBLICAR / (final + ".mp4")))
        (fabrica.PUBLICAR / (final + ".txt")).write_text(textos(g, final), encoding="utf-8")
        print("PUBLICABLE: está en PUBLICAR/%s.mp4" % final)
    else:
        print("NO PUBLICABLE:\n- " + "\n- ".join(rev["fallos"]))


if __name__ == "__main__":
    main()
