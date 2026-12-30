#!/usr/bin/env python3
"""Menú de la semana por correo (recetasdeairfryer.com).

Los viernes deja programada para el sábado a las 9:00 una entrada de la categoría «Boletín»; al publicarse, Jetpack la manda a
quien se haya apuntado. Los menús salen de wordpress/raf-personas/datos.php y se turnan cada semana.
Sin enlaces de Amazon: Afiliados no los permite en correos.

Uso: python3 boletin.py            (prepara el de esta semana; no duplica)
     python3 boletin.py --html F   (solo escribe el correo en F, sin claves) [--fecha AAAA-MM-DD: sábado de envío]
"""
import datetime as dt
import json
import re
import subprocess
import sys
from html import escape, unescape
from pathlib import Path
from zoneinfo import ZoneInfo

from articulos_auto import WEB, auth, json_de

AQUI = Path(__file__).resolve().parent
PAGINA = "menu-semanal-por-correo"  # publicada = boletín en marcha
ORDEN = ["pareja", "solo", "mayores", "estudiantes"]
PARA = {"pareja": "para dos", "solo": "para una persona", "mayores": "de platos de siempre", "estudiantes": "barato y con táper"}
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
RECETAS_WP = "220,221,222,223,224,225,226,782,783"
ROJO, TINTA = "#7c1d14", "#2b1512"


def api(ruta, cab=None, cuerpo=None):
    extra = {"metodo": "POST", "datos": json.dumps(cuerpo).encode()} if cuerpo is not None else {}
    return json_de(f"{WEB}/wp-json/wp/v2/{ruta}", cabeceras={**(cab or {}), "Content-Type": "application/json"}, **extra)


def menus():
    """datos.php es la única copia de los menús: se lee con PHP."""
    php = "define('ABSPATH', 1); echo json_encode(require $argv[1]);"
    return json.loads(subprocess.run(["php", "-r", php, str(AQUI / "wordpress/raf-personas/datos.php")], check=True, capture_output=True, text=True).stdout)


def slug_entero(s):  # como rafpe_receta() en raf-personas.php
    return s if re.search("freidora-de-aire|airfryer|air-fryer", s) else s + "-en-freidora-de-aire"


def nombre(titulo):  # como rafpe_nombre()
    return re.sub(r"\s*(:|\s(en|a la|para)\s+(la\s+)?(freidora( de aire)?|air ?fryer)\b).*$", "", unescape(titulo), flags=re.I)


def enlace(url):
    return f"{url}?utm_source=boletin&amp;utm_medium=email&amp;utm_campaign=menu-semanal"


def ficha(p):
    foto = ((p.get("_embedded") or {}).get("wp:featuredmedia") or [{}])[0]
    tam = (foto.get("media_details") or {}).get("sizes") or {}
    return {"nombre": nombre(p["title"]["rendered"]), "url": p["link"], "foto": (tam.get("medium") or {}).get("source_url") or foto.get("source_url", "")}


def recetas(slugs):
    hay = {}
    for i in range(0, len(slugs), 20):
        for p in api(f"posts?per_page=100&_embed=wp:featuredmedia&slug={','.join(slugs[i:i + 20])}"):
            hay[p["slug"]] = ficha(p)
    return hay


def nuevas(menos):
    ps = api(f"posts?per_page=12&categories={RECETAS_WP}&_embed=wp:featuredmedia")
    return [ficha(p) for p in ps if p["slug"] not in menos][:4]


def fila(f, linea, momento=""):
    foto = f'<a href="{enlace(f["url"])}"><img src="{f["foto"]}" width="96" height="72" alt="" style="display:block;width:96px;height:72px;object-fit:cover;border-radius:8px"></a>' if f["foto"] else ""
    return (f'<tr><td width="108" valign="top" style="width:108px;padding:10px 12px 10px 0;border:0">{foto}</td><td valign="top" style="padding:10px 0;border:0;color:{TINTA}">'
            + (f'<span style="color:{ROJO};font-size:14px;font-weight:700">{momento}</span><br>' if momento else "")
            + f'<a href="{enlace(f["url"])}" style="color:{TINTA};font-size:17px;font-weight:700">{escape(f["nombre"])}</a>'
            + (f'<br><span style="font-size:15px">{linea}</span>' if linea else "") + "</td></tr>")


def tabla(filas):
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;border:0;margin:0 0 8px">{filas}</table>'


def titulo(t):
    return f'<h2 style="color:{ROJO};font-size:24px;line-height:1.25;margin:30px 0 10px">{t}</h2>'


def plato(x, momento, hay):
    if isinstance(x, str):
        return (f'<tr><td colspan="2" style="padding:10px 0;border:0;color:{TINTA}"><span style="color:{ROJO};font-size:14px;font-weight:700">{momento}</span><br>'
                f'<strong style="font-size:17px">♻️ {escape(x)}</strong></td></tr>')
    slug, minutos, raciones, *nota = x
    linea = f'{minutos} min · {raciones} {"ración" if raciones == 1 else "raciones"}' + (f". {escape(nota[0])}" if nota else "")
    return fila(hay[slug_entero(slug)], linea, momento)


def montar(sabado):
    lunes = sabado + dt.timedelta(days=2)
    domingo = lunes + dt.timedelta(days=6)
    # Semanas desde un lunes fijo: el turno no salta al cambiar de año.
    tipo = ORDEN[(lunes - dt.date(2027, 1, 4)).days // 7 % len(ORDEN)]
    todos = menus()
    d = todos[tipo]
    platos = [x for dia in d["menu"] for x in dia] + ([d["postre"]] if "postre" in d else [])
    slugs = [slug_entero(x[0]) for x in platos if not isinstance(x, str)]
    hay = recetas(slugs)
    faltan = sorted(set(slugs) - set(hay))
    if faltan:
        sys.exit(f"::error::Recetas del menú sin publicar: {', '.join(faltan)}")
    mes = lambda f: MESES[f.month - 1]
    fechas = f"{lunes.day} al {domingo.day} de {mes(domingo)}" if lunes.month == domingo.month else f"{lunes.day} de {mes(lunes)} al {domingo.day} de {mes(domingo)}"
    primero = hay[slugs[0]]["nombre"]
    h = [f'<p style="font-size:17px">Aquí tienes la semana resuelta, del {fechas}. Haz hoy la compra y el lunes empiezas con {escape(primero.lower())}.</p>',
         f'<p style="font-size:16px">{d["icono"]} <strong>{escape(d["para"])}</strong></p>', titulo("🗓️ El menú")]
    for i, (comida, cena) in enumerate(d["menu"]):
        h.append(f'<h3 style="background:{ROJO};color:#ffffff;font-size:18px;line-height:1.3;margin:16px 0 4px;padding:8px 12px;border-radius:8px">{DIAS[i]}</h3>'
                 + tabla(plato(comida, "Comida", hay) + plato(cena, "Cena", hay)))
    if "postre" in d:
        h.append(f'<h3 style="background:{ROJO};color:#ffffff;font-size:18px;line-height:1.3;margin:16px 0 4px;padding:8px 12px;border-radius:8px">Y de postre</h3>' + tabla(plato(d["postre"], "Postre", hay)))
    h.append(titulo("🛒 La compra"))
    for zona, cosas in d["compra"].items():
        h.append(f'<p style="margin:14px 0 4px;font-size:17px"><strong>{zona}</strong></p><ul style="margin:0 0 10px;padding-left:22px">' + "".join(f"<li>{escape(c)}</li>" for c in cosas) + "</ul>")
    h.append(f'<p style="margin:20px 0"><a href="{enlace(WEB + "/" + d["pagina"] + "/")}" style="display:inline-block;background:{ROJO};color:#ffffff;font-weight:700;text-decoration:none;padding:13px 22px;border-radius:10px">Abrir el plan para imprimirlo o marcar la compra</a></p>')
    recientes = nuevas(set(slugs))
    if recientes:
        h.append(titulo("🆕 Recetas nuevas en la web") + tabla("".join(fila(f, "") for f in recientes)))
    h.append(titulo("¿Cocinas para otra persona?") + "<ul style=\"padding-left:22px\">" + "".join(
        f'<li style="margin-bottom:6px"><a href="{enlace(WEB + "/" + o["pagina"] + "/")}" style="color:{ROJO};font-weight:700">{o["nombre"]}</a>: {o["corto"][0].lower() + o["corto"][1:]}</li>'
        for t, o in todos.items() if t != tipo) + "</ul>")
    h.append('<p style="font-size:14px">Este menú es una idea para organizarse, no una dieta ni un consejo médico.</p>')
    html = "\n".join(h)
    if re.search(r"amazon\.|amzn\.|tag=", html, re.I):
        sys.exit("::error::El correo lleva un enlace de Amazon: Afiliados no lo permite.")
    foto = next((api(f"posts?slug={s}&_fields=featured_media")[0]["featured_media"] for s in slugs), 0)
    return {"title": f"Menú de la semana {PARA[tipo]}, del {fechas}", "slug": f"menu-semanal-{lunes}", "content": f"<!-- wp:html -->\n{html}\n<!-- /wp:html -->",
            "excerpt": f"{len(d['menu'])} días de comidas y cenas en la freidora de aire, con la lista de la compra.", "featured_media": foto}


def main():
    hoy = dt.datetime.now(ZoneInfo("Europe/Madrid")).date()
    sabado = dt.date.fromisoformat(sys.argv[sys.argv.index("--fecha") + 1]) if "--fecha" in sys.argv else hoy + dt.timedelta(days=(5 - hoy.weekday()) % 7)
    if sabado.weekday() != 5:
        sys.exit("La fecha tiene que ser un sábado.")
    if "--html" in sys.argv:
        e = montar(sabado)
        Path(sys.argv[sys.argv.index("--html") + 1]).write_text(e["content"], encoding="utf-8")
        print(e["title"])
        return
    if not api(f"pages?slug={PAGINA}&_fields=id"):
        print(f"::notice::El boletín está apagado: la página /{PAGINA}/ no está publicada.")
        return
    cab = auth()
    cat = api("categories?slug=boletin&_fields=id", cab)
    if not cat:
        sys.exit("::error::Falta la categoría «Boletín»: activa el plugin RAF Boletín.")
    slug = f"menu-semanal-{sabado + dt.timedelta(days=2)}"
    if api(f"posts?slug={slug}&status=publish,future,draft,pending,private&_fields=id", cab):
        print(f"::notice::Ya estaba preparado: {slug}")
        return
    ahora = dt.datetime.now(ZoneInfo("Europe/Madrid"))
    sale = dt.datetime.combine(sabado, dt.time(9), ZoneInfo("Europe/Madrid"))
    if sale <= ahora:
        sys.exit(f"::error::Las 9:00 del {sabado} ya han pasado: no se manda tarde.")
    e = montar(sabado)
    p = api("posts", cab, {**e, "status": "future", "date": f"{sabado}T09:00:00", "categories": [cat[0]["id"]], "comment_status": "closed",
                           "meta": {"_jetpack_dont_email_post_to_subs": False, "jetpack_publicize_feature_enabled": False}})
    if p["status"] != "future" or p["categories"] != [cat[0]["id"]]:
        sys.exit(f"::error::La entrada {p['id']} no ha quedado programada como toca ({p['status']}).")
    print(f"::notice::Programado para el sábado {sabado} a las 9:00: {e['title']} ({p['id']})")


if __name__ == "__main__":
    main()
