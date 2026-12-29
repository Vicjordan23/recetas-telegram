#!/usr/bin/env python3
"""Mejora entradas ya publicadas de recetasdeairfryer.com (22/12/2026, Vic: objetivo 500 €/mes en Amazon).

- opiniones: mete en cada análisis el apartado de mejoras/opiniones/<slug>.html justo antes del <h2> «antes_de» de
  <slug>.json y cambia los textos de «reemplazos».
- juntar: igual que opiniones, con mejoras/juntar/: pasa a un análisis lo útil de otro casi idéntico, que el plugin
  raf-juntar redirige.
- accesorios: bloque «Lo que necesitas» después de los ingredientes en las recetas de mejoras/accesorios.json. Si la receta
  ya tenía «Utensilio útil» o «Herramientas útiles», el bloque ocupa el lugar de ese apartado para no repetirlo.
- papel: en las entradas de mejoras/papel.json, cambia el papel que Amazon da sin precio por otro parecido (100 hojas de
  20-24 cm) que sí se vende. Si la entrada habla del papel viejo, el JSON trae sus textos nuevos; si va vacía, solo se
  cambia el enlace.
- clics: cambia los textos de mejoras/clics.json (tablas, botones y enlaces de las entradas más vistas, 23/12/2026).
- reforzar: textos de mejoras/reforzar.json (guías que Google enseña mucho y reciben pocos clics, 29/12/2026).
- guias: mete en las guías de compra los apartados y preguntas de mejoras/guias/<slug>.json (los preparan los agentes de
  Muse, 26/12/2026). Cada bloque va al final del apartado cuyo <h2> dice «despues_de»; «reemplazos» corrige textos que lo
  nuevo deja mal.

Antes de tocar una entrada guarda su contenido en respaldo/<id>.json (el workflow lo sube como artefacto) y repetirlo no
hace nada: lo ya cambiado se salta. --restaurar deja las entradas de respaldo/ como estaban, salvo las que se hayan
editado después.

Uso: python3 mejoras_recetas.py opiniones|juntar|accesorios|papel|clics|reforzar|guias|--restaurar [--prueba] [--maximo N] [--solo slug,slug]
  --prueba lee la web pública y no necesita claves.
"""
import argparse
import hashlib
import html as _html
import json
import re
import sys
import time
import urllib.error
from pathlib import Path

from articulos_auto import TAG, WEB, auth, json_de

AQUI = Path(__file__).resolve().parent
DATOS, RESPALDO = AQUI / "mejoras", AQUI / "respaldo"
PAPEL_VIEJO, PAPEL = "B0BV6TJG7J", "B0D3VCV459"
AEROSOL = "B0F8BDDSHD"  # otro pulverizador de aceite, ya enlazado en algunas recetas
PRODUCTOS = {"T": ("B01LXI5HYH", "Termómetro de cocina"), "M": ("B0DYDG6KPH", "Molde de silicona de 19-23 cm"),
             "P": (PAPEL, "Papel para freidora de aire"), "A": ("B0D25YFS8F", "Aceitera de espray recargable"),
             "Z": ("B07MQ2CT98", "Pinzas de cocina"), "F": ("B01FGIMMWO", "Flaneras individuales de acero"),
             "L": ("B004NIH6T8", "Bases de silicona para magdalenas"), "G": ("B0G1N2HB36", "Manga pastelera")}
CESTA = "según la ficha, para cestas cuadradas de 4,5 a 8 L; mide la tuya antes"
MOTIVOS = {
    "Ta": "para comprobar que el centro llega a 74 °C sin cortar la carne ni resecarla.",
    "Tr": "el relleno tarda más que la carne: comprueba que el centro llega a 74 °C.",
    "Tc": "para saber cuándo está hecha por dentro sin cortarla y que no se quede seca.",
    "Tv": "para sacarla justo en tu punto, sin cortarla ni perder jugo.",
    "Tm": "la carne picada tiene que llegar a 71 °C en el centro, y a ojo no se ve.",
    "Tp": "para sacar el pescado en su punto, sin que se pase ni se seque.",
    "Mb": f"la masa no se pega y se desmolda entera ({CESTA}).",
    "Mc": f"mantiene la forma y recoge el jugo ({CESTA}).",
    "Mg": f"evita que las piezas pequeñas se cuelen por la rejilla y permite removerlas ({CESTA}).",
    "Mh": f"el huevo o la masa no se desparraman y salen sin pegarse ({CESTA}).",
    "Ms": f"para lo que lleva salsa o se gratina, que no puede ir directo en la cesta ({CESTA}).",
    "P": "evita que se pegue a la cesta; ponlo siempre con la comida encima, nunca solo al precalentar.",
    "Pd": "la masa y el azúcar no se pegan a la cesta; ponlo siempre con la comida encima, nunca solo al precalentar.",
    "Pg": "recoge la grasa y la salsa, y la cesta se limpia en un momento; ponlo siempre con la comida encima.",
    "Pn": "para apoyar la masa y sacarla sin que se deforme; ponlo siempre con la masa encima.",
    "A": "reparte una capa fina de aceite, que dora sin empapar.",
    "Ae": "el rebozado necesita un velo de aceite por los dos lados para dorarse y no quedar harinoso.",
    "Av": "cubre toda la verdura con muy poco aceite y evita que se reseque.",
    "Z": "para dar la vuelta sin pinchar ni quemarte; las puntas de silicona no rayan la cesta.",
    "F": "raciones que se desmoldan bien; comprueba cuántas caben en tu cesta (8 cm de diámetro).",
    "L": "sujetan la masa y no se vuelan con el aire, como les pasa a los papeles finos.",
    "G": "para rellenar o dar forma limpio y rápido."}


def item(codigo):
    asin, nombre = PRODUCTOS[codigo[0]]
    return (f'<li><a href="https://www.amazon.es/dp/{asin}?tag={TAG}" rel="nofollow sponsored noopener" '
            f'target="_blank">{nombre}</a>: {MOTIVOS[codigo]}</li>')


def asins(texto):
    return re.findall(r"amazon\.es/dp/(\w{10})", texto)


def poner_opiniones(slug, html, carpeta="opiniones"):
    ficha = json.loads((DATOS / carpeta / f"{slug}.json").read_text(encoding="utf-8"))
    trozo = (DATOS / carpeta / f"{slug}.html").read_text(encoding="utf-8").strip()
    titulo = re.search(r"<h2>.*?</h2>", trozo).group(0)
    if titulo in html:
        return None
    anclas = list(re.finditer(r"<section[^>]*>\s*<h2[^>]*>\s*" + re.escape(ficha["antes_de"]), html))
    if len(anclas) != 1:
        raise ValueError(f"«{ficha['antes_de']}» aparece {len(anclas)} veces")
    i = anclas[0].start()
    html = html[:i] + trozo + "\n" + html[i:]
    for viejo, nuevo in ficha.get("reemplazos", []):
        if html.count(viejo) < 1:
            raise ValueError(f"no está el texto «{viejo[:50]}»")
        html = html.replace(viejo, nuevo)
    return html


def cambiar_papel(html):
    if "Stone TH" in html or PAPEL_VIEJO not in html:
        return html
    # la ficha no dice que esté perforado: el botón tampoco debe decirlo
    return html.replace(PAPEL_VIEJO, PAPEL).replace("Ver papel perforado en Amazon", "Ver papel para freidora en Amazon").replace(
        "Papel perforado para freidora de aire: consulta", "Papel para freidora de aire: consulta")


def poner_papel(textos, html):
    if not textos:
        return cambiar_papel(html)
    if not any(viejo in html for viejo, _ in textos) and all(nuevo in html for _, nuevo in textos):
        return None
    for viejo, nuevo in textos:
        if html.count(viejo) != 1:
            raise ValueError(f"«{viejo[:50]}» aparece {html.count(viejo)} veces")
        html = html.replace(viejo, nuevo)
    if f"/dp/{PAPEL_VIEJO}" in html:
        raise ValueError("queda algún enlace al papel viejo")
    return html


def reforzar(textos, html):
    """Como «clics», pero sin fijarse en los saltos de línea entre etiquetas; un texto nuevo vacío borra el viejo."""
    def patron(t):
        return re.compile(r"\s*".join(map(re.escape, re.split(r"(?<=>)(?=<)", t))))
    if all(patron(n).search(html) if n else not patron(v).search(html) for v, n in textos):
        return None
    mal = []
    for viejo, _ in textos:
        veces = len(patron(viejo).findall(html))
        if veces != 1:  # se enseña lo guardado en WordPress, que no siempre es igual que lo que sirve la web
            texto = max(re.split(r"<[^>]+>", viejo), key=len)[:30]
            i = html.find(texto)
            mal.append(f"{veces} veces: {viejo[:90]!r}\n  guardado: {html[max(0, i - 150):i + 900]!r}" if i >= 0
                       else f"{veces} veces y sin rastro: {viejo[:200]!r}")
    if mal:
        raise ValueError(f"{len(mal)} textos no encajan\n" + "\n".join(mal))
    for viejo, nuevo in textos:
        html = patron(viejo).sub(lambda _: nuevo, html)
    return html


def poner_accesorios(codigos, html):
    if "lo que necesitas" in html.lower():
        # dos pulverizadores de aceite en la misma lista: sobra el que añadimos nosotros
        for lista in re.findall(r"Lo que necesitas\s*</h2>\s*<ul[^>]*>.*?</ul>", html, re.S):
            if AEROSOL in lista:
                sin = re.sub(rf"<li>(?:(?!</li>).)*{PRODUCTOS['A'][0]}(?:(?!</li>).)*</li>\n?", "", lista, flags=re.S)
                return html.replace(lista, sin, 1)
        return None
    html = cambiar_papel(html)
    # «Herramientas útiles»: es el mismo bloque con otro nombre; se le pone el título y se añade lo que falte
    m = re.search(r"<h2[^>]*>[^<]*Herramientas útiles\s*</h2>\s*<ul[^>]*>.*?</ul>", html, re.S)
    if m:
        ya = asins(m[0])
        faltan = [item(c) for c in codigos if PRODUCTOS[c[0]][0] not in ya and not (c[0] == "A" and AEROSOL in ya)]
        nuevo = re.sub(r"<h2[^>]*>.*?</h2>", "<h2>🛒 Lo que necesitas</h2>", m[0], count=1, flags=re.S)
        nuevo = nuevo[:-len("</ul>")] + "".join(x + "\n" for x in faltan) + "</ul>"
        return html.replace(m[0], nuevo, 1)
    # «Utensilio útil» recomendaba lo mismo en una frase suelta: se quita para no repetirlo
    m = re.search(r"<section[^>]*>\s*<h2[^>]*>[^<]*Utensilio útil\s*</h2>\s*<p>(?:(?!<p|</section>).)*?</p>\s*</section>\s*",
                  html, re.S)
    if m:
        html = html.replace(m[0], "", 1)
    bloque = ('<section class="raf-section">\n<h2>🛒 Lo que necesitas</h2>\n<ul class="raf-tools-list">\n'
              + "\n".join(map(item, codigos)) + "\n</ul>\n</section>\n")
    sitio = None
    ing = re.search(r"<h2[^>]*>[^<]*Ingredientes[^<]*</h2>", html)
    if ing:
        fin = html.find("</section>", ing.end())
        if fin > 0 and "<h2" not in html[ing.end():fin] and "<section" not in html[ing.end():fin]:
            sitio = fin + len("</section>")
    if sitio is None:
        faq = re.search(r'<section class="af-faq', html)
        if not faq:
            raise ValueError("no hay ni ingredientes ni preguntas frecuentes donde ponerlo")
        # las preguntas pueden ir dentro de otro <section>: se pone fuera
        fuera = re.search(r'<section class="raf-section">\s*(<h2[^>]*>[^<]*</h2>\s*)?$', html[:faq.start()])
        sitio = fuera.start() if fuera else faq.start()
    return html[:sitio] + "\n" + bloque + html[sitio:]


def plano(t):
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", "", t))).strip()


def poner_guia(slug, html):
    ficha = json.loads((DATOS / "guias" / f"{slug}.json").read_text(encoding="utf-8"))

    def e(t):
        return _html.escape(t, quote=False)

    def apartado(titulo):
        """Dónde acaba el apartado con ese <h2>."""
        sitios = [m.end() for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, re.S) if plano(m[1]) == titulo]
        if len(sitios) != 1:
            raise ValueError(f"el título «{titulo}» aparece {len(sitios)} veces")
        fin = html.find("</section>", sitios[0])
        if fin < 0 or re.search(r"<section|<h2", html[sitios[0]:fin]):
            raise ValueError(f"no veo dónde acaba «{titulo}»")
        return fin

    titulos = [f"<h3>{e(b['titulo'])}</h3>" for b in ficha["bloques"]]
    if all(t in html for t in titulos):
        return None
    # primero las correcciones: entre etiquetas valen los saltos de línea que tenga la entrada
    for viejo, nuevo in ficha.get("reemplazos", []):
        # una pregunta frecuente sale dos veces: en la página y en los datos para Google
        datos = sum(viejo in x for x in re.findall(r"<script[^>]*ld\+json.*?</script>", html, re.S))
        html, n = re.subn(re.escape(viejo).replace("><", r">\s*<"), lambda _: nuevo, html)
        if n != 1 + datos:
            raise ValueError(f"«{viejo[:50]}» aparece {n} veces")
    for b, titulo in zip(ficha["bloques"], titulos):
        trozo = [titulo] + [f"<p>{e(x)}</p>" for x in b.get("parrafos", [])]
        if b.get("lista"):
            trozo.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in b["lista"]) + "</ul>")
        if b.get("tabla"):
            cab = "".join(f"<th>{e(x)}</th>" for x in b["tabla"]["cabeceras"])
            filas = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in f) + "</tr>" for f in b["tabla"]["filas"])
            trozo.append(f'<div class="raf-table-wrap"><table class="af-specs-table"><thead><tr>{cab}</tr></thead>'
                         f"<tbody>{filas}</tbody></table></div>")
        i = apartado(b["despues_de"])
        html = html[:i] + "\n".join(trozo) + "\n" + html[i:]
    preguntas = "".join(f'\n<details class="af-faq-item"><summary>{e(p["pregunta"])}</summary>'
                        f"<p>{e(p['respuesta'])}</p></details>" for p in ficha["preguntas"])
    faq = html.find('<section class="af-faq')
    fin = html.rfind("</details>", faq, html.find("</section>", faq)) if faq >= 0 else -1
    if fin < 0:
        raise ValueError("no encuentro las preguntas frecuentes")
    fin += len("</details>")
    html = html[:fin] + preguntas + html[fin:]
    nombres = [f'<a href="{_html.escape(f["url"])}" rel="nofollow noopener" target="_blank">{e(f["texto"])}</a>' if f.get("url")
               else e(f["texto"]) for f in ficha["fuentes"]]
    fuentes = f"<p>Otras fuentes, consultadas el {ficha['consulta']}: " + "; ".join(nombres) + ".</p>\n"
    hay = any(plano(x) == "Fuentes consultadas" for x in re.findall(r"<h2[^>]*>(.*?)</h2>", html, re.S))
    i = apartado("Fuentes consultadas" if hay else ficha["bloques"][-1]["despues_de"])
    return html[:i] + fuentes + html[i:]


def revisar(antes, despues, modo):
    """Fallos que impiden guardar."""
    for etiqueta in ("details", "section", "main", "article", "div", "ul", "script", "table", "aside"):
        d = [len(re.findall(rf"<{etiqueta}[\s>]", x)) - x.count(f"</{etiqueta}>") for x in (antes, despues)]
        if d[0] != d[1]:
            return f"etiquetas <{etiqueta}> descuadradas"
    viejas = set(re.findall(r"<a [^>]*amazon\.es[^>]*>", antes))
    for a in re.findall(r"<a [^>]*amazon\.es[^>]*>", despues):
        if a not in viejas and (not re.search(rf"tag=({TAG}|freidorasguia-21)\b", a) or "sponsored" not in a):
            return f"enlace de Amazon sin etiqueta: {a[:120]}"
    # solo «opiniones», «guias» y «reforzar» pueden cambiar textos que también están en los datos estructurados
    guiones = [re.findall(r"<script.*?</script>", x, re.S) for x in (antes, despues)]
    if modo in ("guias", "reforzar") and len(guiones[0]) == len(guiones[1]):  # los datos para Google cambian, pero siguen siendo JSON
        for viejo, nuevo in zip(*guiones):
            if viejo != nuevo:
                if "ld+json" not in nuevo[:80]:
                    return "cambian los scripts"
                try:
                    json.loads(re.sub(r"^<script[^>]*>|</script>$", "", nuevo))
                except ValueError:
                    return "los datos para Google quedan rotos"
    elif modo != "opiniones" and guiones[0] != guiones[1]:
        return "cambian los scripts"
    if len(despues) < len(antes) * (0.95 if modo in ("clics", "reforzar") else 0.98):  # «clics» junta enlaces sueltos en una lista
        return "el contenido se queda más corto"
    return ""


def entradas(consulta, prueba, cab):
    campo, extra = ("rendered", "") if prueba else ("raw", "&context=edit")
    pagina = 1
    while True:
        try:
            lote = json_de(f"{WEB}/wp-json/wp/v2/posts?{consulta}&per_page=20&page={pagina}{extra}"
                           "&_fields=id,slug,content,link", cabeceras=cab)
        except urllib.error.HTTPError as e:
            if e.code == 400 and pagina > 1:  # WordPress responde así cuando ya no hay más páginas
                return
            raise
        for p in lote:
            yield p["id"], p["slug"], p["content"][campo], p["link"]
        if len(lote) < 20:
            return
        pagina += 1


def guardar(pid, contenido, cab):
    r = json_de(f"{WEB}/wp-json/wp/v2/posts/{pid}?context=edit&_fields=id,content,status", metodo="POST",
                cabeceras={**cab, "Content-Type": "application/json"}, datos=json.dumps({"content": contenido}).encode())
    return r["content"]["raw"]


def huella(t):
    return hashlib.sha256(t.strip().encode()).hexdigest()


def restaurar(cab, prueba):
    for f in sorted(RESPALDO.glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        ahora = json_de(f"{WEB}/wp-json/wp/v2/posts/{r['id']}?context=edit&_fields=content", cabeceras=cab)["content"]["raw"]
        if huella(ahora) != r["despues"]:
            print(f"::warning::{r['slug']}: se ha editado después, no se toca")
            continue
        if not prueba:
            guardar(r["id"], r["antes"], cab)
        print(f"Restaurada: {r['slug']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", nargs="?", choices=["opiniones", "juntar", "accesorios", "papel", "clics", "reforzar", "guias"])
    ap.add_argument("--restaurar", action="store_true")
    ap.add_argument("--prueba", action="store_true")
    ap.add_argument("--maximo", type=int, default=0)
    ap.add_argument("--solo", default="")
    o = ap.parse_args()
    if o.restaurar:
        return restaurar(auth(), o.prueba)
    if not o.modo:
        ap.error("falta el modo")
    cab = {} if o.prueba else auth()
    RESPALDO.mkdir(exist_ok=True)
    if o.modo == "accesorios":
        plan = json.loads((DATOS / "accesorios.json").read_text(encoding="utf-8"))
    elif o.modo in ("opiniones", "juntar", "guias"):
        plan = {f.stem: None for f in (DATOS / o.modo).glob("*.json")}
    else:
        plan = json.loads((DATOS / f"{o.modo}.json").read_text(encoding="utf-8"))
    solo = set(filter(None, o.solo.split(",")))
    nombres = sorted(plan)
    consultas = ["slug=" + ",".join(nombres[i:i + 20]) for i in range(0, len(nombres), 20)]
    hechas = fallos = iguales = 0
    # se lee todo antes de escribir, para que guardar no cambie las páginas de la lista
    for pid, slug, antes, enlace in [e for c in consultas for e in entradas(c, o.prueba, cab)]:
        if (solo and slug not in solo) or (o.maximo and hechas >= o.maximo):
            continue
        try:
            despues = {"opiniones": lambda: poner_opiniones(slug, antes),
                       "juntar": lambda: poner_opiniones(slug, antes, "juntar"),
                       "accesorios": lambda: poner_accesorios(plan[slug], antes),
                       "guias": lambda: poner_guia(slug, antes),
                       "papel": lambda: poner_papel(plan[slug], antes),
                       "clics": lambda: poner_papel(plan[slug], antes),
                       "reforzar": lambda: reforzar(plan[slug], antes)}[o.modo]()
            if despues is None or despues == antes:
                iguales += 1
                continue
            error = revisar(antes, despues, o.modo)
            if error:
                raise ValueError(error)
        except ValueError as e:
            fallos += 1
            print(f"::error::{slug}: {e}")
            continue
        hechas += 1
        (RESPALDO / f"{pid}.json").write_text(json.dumps(
            {"id": pid, "slug": slug, "antes": antes, "despues": huella(despues), "nuevo": despues if o.prueba else ""},
            ensure_ascii=False), encoding="utf-8")
        if o.prueba:
            continue
        if huella(guardar(pid, despues, cab)) != huella(despues):
            guardar(pid, antes, cab)  # WordPress ha cambiado algo al guardar: se deja como estaba y se para
            sys.exit(f"::error::{slug}: WordPress no ha guardado el texto tal cual; restaurada, y se para")
        print(f"Actualizada: {enlace}")
        time.sleep(1)
    print(f"::notice::{o.modo}: {hechas} {'cambiarían' if o.prueba else 'actualizadas'}, {iguales} ya estaban bien, {fallos} con fallos")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
