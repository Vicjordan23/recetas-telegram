"""Textos sobre los fotogramas. python rotula.py FOTOGRAMAS SALIDA marcas.json fuentes logo [k/n]"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ent, sal, mar, fu, lo = sys.argv[1:6]; M = json.load(open(mar)); os.makedirs(sal, exist_ok=True)
def F(n, t, p):
    f = ImageFont.truetype(f"{fu}/{n}.ttf", t); ax = f.get_variation_axes(); v = []
    for a in ax:
        nm = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
        v.append(p if nm.lower().startswith("weight") else min(144, a["maximum"]) if "optical" in nm.lower() else a["default"])
    f.set_variation_by_axes(v); return f
FT, FN, FS, FW, FG = F("Fraunces", 88, 700), F("Nunito", 46, 900), F("Nunito", 32, 700), F("Nunito", 44, 900), F("Nunito", 32, 800)
GR, OR, CL = (124, 29, 20), (217, 164, 65), (255, 248, 246)
logo = Image.open(lo).convert("RGBA").resize((92, 92), Image.LANCZOS); mk = Image.new("L", (368, 368), 0); ImageDraw.Draw(mk).ellipse((4, 4, 364, 364), fill=255); logo.putalpha(mk.resize((92, 92), Image.LANCZOS))
# sombra suave detrás del gancho: las patatas claras se comían las letras
SO = Image.new("L", (270, 480), 0); ImageDraw.Draw(SO).rounded_rectangle((38, 62, 232, 114), 26, fill=205); SO = SO.filter(ImageFilter.GaussianBlur(13)).resize((1080, 1920), Image.BICUBIC)
R = [("cristal", 3.9, 5.5, 1, "Pantalla táctil", "Aquí eliges grados y minutos"), ("placa", 5.1, 6.9, -1, "Placa electrónica", "El cerebro: controla el calor"),
     ("fresco", 6.3, 8.0, 1, "Ventilador", "Mantiene frío el motor"), ("motor", 7.3, 9.2, -1, "Motor", "Hace girar la turbina"),
     ("turbina", 8.6, 10.5, 1, "Turbina", "Empuja el aire a toda velocidad"), ("resistencia", 9.6, 11.4, -1, "Resistencia", "Calienta el aire"),
     ("rejilla", 11.2, 13.2, 1, "Rejilla", "Deja pasar el aire por debajo"), ("pat05", 12.1, 13.8, -1, "Y las patatas", "Crujientes por todos lados")]
def s(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def vis(t, a, b, d=.25): return s((t - a) / d) * s((b - t) / d)
def texto(d, xy, tx, f, c, a, anc="mm", som=True):
    if som:
        for dx, dy in ((0, 4), (3, 3), (-3, 3), (0, -2)): d.text((xy[0] + dx, xy[1] + dy), tx, font=f, fill=(20, 6, 4, int(150 * a)), anchor=anc)
    d.text(xy, tx, font=f, fill=(*c, int(255 * a)), anchor=anc)
fs = sorted(x for x in os.listdir(ent) if x.endswith(".jpg"))
if len(sys.argv) > 6: k, n = map(int, sys.argv[6].split("/")); fs = fs[k::n]
for x in fs:
    i = int(x[:4]); t = i / 30; im = Image.open(f"{ent}/{x}").convert("RGB")
    if im.width != 1080: im = im.resize((1080, 1920), Image.LANCZOS)
    c = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    # web y Telegram, siempre
    d.rounded_rectangle((210, 112, 870, 228), 58, fill=(*GR, 235), outline=(*OR, 255), width=3); c.alpha_composite(logo, (224, 124))
    d.text((590, 153), "recetasdeairfryer.com", font=FW, fill=CL, anchor="mm"); d.text((590, 198), "Telegram: @recetasdeairfryer_es", font=FG, fill=(255, 222, 160), anchor="mm")
    a = 1 - s((t - 1.5) / .35)
    if a > 0:
        z = Image.new("RGBA", im.size, (18, 6, 4, 0)); z.putalpha(SO.point(lambda v: int(v * a))); im = Image.alpha_composite(im.convert("RGBA"), z).convert("RGB")
        texto(d, (540, 304), "¿Qué hay dentro", FT, CL, a); texto(d, (540, 404), "de tu freidora?", FT, (255, 214, 140), a)
    for p, t0, t1, la, n1, n2 in R:
        a = vis(t, t0, t1)
        if a <= 0 or i >= len(M[p]): continue
        px, py = M[p][i][0] * 1080, M[p][i][1] * 1920
        w = max(d.textlength(n1, font=FN), d.textlength(n2, font=FS)) + 52; h = 124
        bx = 1080 - 36 - w if la > 0 else 36; bx += la * 40 * (1 - a); by = max(290, min(1420, py - 210))
        ax, ay = (bx + 60 if la > 0 else bx + w - 60), by + h
        g = s((t - t0) / .3); d.line((px, py, px + (ax - px) * g, py + (ay - py) * g), fill=(255, 226, 170, int(255 * a)), width=5)
        d.ellipse((px - 13, py - 13, px + 13, py + 13), fill=(*OR, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=4)
        d.rounded_rectangle((bx, by, bx + w, by + h), 26, fill=(*CL, int(240 * a)))
        d.text((bx + 26, by + 40), n1, font=FN, fill=(*GR, int(255 * a)), anchor="lm"); d.text((bx + 26, by + 88), n2, font=FS, fill=(43, 36, 34, int(255 * a)), anchor="lm")
    a = s((t - 17.9) / .4)
    if a > 0: texto(d, (540, 1450), "Grados y minutos", FT, CL, a); texto(d, (540, 1554), "para cada receta", FT, (255, 214, 140), a)
    Image.alpha_composite(im.convert("RGBA"), c).convert("RGB").save(f"{sal}/{x}", quality=95)
