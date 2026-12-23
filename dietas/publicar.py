#!/usr/bin/env python3
"""Publica en recetasdeairfryer.com las recetas de dietas (recetas_a.py y recetas_b.py) y sus páginas.

Campos de cada receta: slug, cat (categoría de WordPress), dietas (etiquetas dieta-<clave>), titulo, sub, extracto, etiqueta (sello),
prep/coc (minutos, texto), rac, dif, claves (3), acc (códigos de PRODUCTOS/MOTIVOS de mejoras_recetas.py), rapida, intro,
dato (temperatura, tiempo, clave), ing, pasos (título, texto, texto alternativo, indicaciones de la foto), error, fallos, ojo, var,
conservar, acompanar, faq y foto (indicaciones de la portada). [slug|texto] es un enlace a otra receta.

No duplica: la foto o la entrada que ya existe se deja como está, para no pisar lo que se cambie después en WordPress.
No manda correo a los suscriptores ni publica en redes.

Uso: python3 publicar.py FOTOS [--html CARPETA]    (--html: solo escribe las recetas en archivos, sin conectarse a nada)
"""
import json
import re
import sys
import time
import urllib.error
from html import escape, unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from articulos_auto import TAG, WEB, auth, json_de  # noqa: E402
from fotos import nombre  # noqa: E402
from mejoras_recetas import item  # noqa: E402
from recetas_a import CELIACOS, LECHE, RECETAS as A  # noqa: E402
from recetas_b import HUEVO, RECETAS as B  # noqa: E402

RESPALDO = Path("respaldo")
SCHEMA = {"vegana": "VeganDiet", "vegetariana": "VegetarianDiet", "sin-gluten": "GlutenFreeDiet", "sin-lactosa": "LowLactoseDiet"}
PAGINA = {"vegana": ("recetas-veganas-en-freidora-de-aire", "recetas veganas"),
          "vegetariana": ("recetas-vegetarianas-en-freidora-de-aire", "recetas vegetarianas"),
          "sin-gluten": ("recetas-sin-gluten-en-freidora-de-aire", "recetas sin gluten"),
          "sin-lactosa": ("recetas-sin-lactosa-en-freidora-de-aire", "recetas sin lactosa"),
          "sin-huevo": ("recetas-sin-huevo-en-freidora-de-aire", "recetas sin huevo")}
CATEGORIA = {220: "Desayuno y merienda", 221: "Postre", 222: "Plato principal", 223: "Plato principal", 224: "Plato principal",
             225: "Aperitivo", 226: "Pan"}
# Recetas que ya estaban publicadas y entran en las listas nuevas
YA_PUBLICADAS = {"croquetas-de-espinacas-y-queso-en-freidora-de-aire": ["vegetariana"],
                 "hamburguesas-veganas-de-garbanzos-en-freidora-de-aire": ["vegana", "sin-huevo", "sin-lactosa"]}


def enlaces(t):
    return re.sub(r"\[([a-z0-9-]+)\|([^\]]+)\]", lambda m: f'<a href="{WEB}/{m[1]}/">{m[2]}</a>', t)


def plano(t):
    return unescape(re.sub(r"<[^>]+>", "", re.sub(r"\[[a-z0-9-]+\|([^\]]+)\]", r"\1", t)))


def montar(r, fotos):
    """HTML de la receta con la plantilla del blog. fotos: {nombre: dirección en la web}."""
    n = nombre(r["slug"])
    portada = fotos[f"{n}-freidora-de-aire"]
    dato = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>\n' for a, b in zip(("Temperatura", "Tiempo", "Clave"), r["dato"]))
    info = "".join(f'<div class="raf-info-item"><span class="raf-info-icon">{i}</span><div><small>{a}</small><strong>{b}</strong></div></div>\n'
                   for i, a, b in (("⏱️", "Preparación", r["prep"][1]), ("🔥", "Cocción", r["coc"][1]), ("🍽️", "Raciones", r["rac"]),
                                   ("📊", "Dificultad", r["dif"])))
    pasos = "".join(
        f'<div class="raf-step"><div class="raf-step-number">{i}</div><h3>{t}</h3><img class="af-recipe-image" loading="lazy" '
        f'src="{fotos[f"{n}-paso-{i}"]}" alt="{escape(alt)}"><p>{enlaces(x)}</p></div>\n' for i, (t, x, alt, _) in enumerate(r["pasos"], 1))
    dietas = " · ".join(f'<a href="{WEB}/{PAGINA[d][0]}/">{PAGINA[d][1]}</a>' for d in r["dietas"])
    datos = {"@context": "https://schema.org", "@type": "Recipe", "name": r["titulo"], "description": r["extracto"], "image": [portada],
             "author": {"@type": "Organization", "name": "Recetas de Airfryer", "url": f"{WEB}/"},
             "recipeCategory": CATEGORIA[r["cat"]], "recipeCuisine": "Española",
             "prepTime": f"PT{r['prep'][0]}M", "cookTime": f"PT{r['coc'][0]}M", "recipeYield": r["rac"],
             "recipeIngredient": [plano(x) for x in r["ing"]],
             "recipeInstructions": [{"@type": "HowToStep", "name": t, "text": plano(x), "image": fotos[f"{n}-paso-{i}"]}
                                    for i, (t, x, _, _) in enumerate(r["pasos"], 1)]}
    esquema = [f"https://schema.org/{SCHEMA[d]}" for d in r["dietas"] if d in SCHEMA]
    if esquema:
        datos["suitableForDiet"] = esquema
    return f"""<!-- wp:html -->
<article class="af-recipe raf-modern-recipe">
<section class="raf-hero-modern">
<div class="raf-hero-image"><img src="{portada}" alt="{escape(r['titulo'])}" loading="eager" fetchpriority="high">
<div class="raf-hero-overlay"></div>
<div class="raf-hero-content"><span class="raf-verified">{r['etiqueta']}</span>
<h1 class="af-hero-title">{r['titulo']}</h1>
<p class="raf-hero-subtitle">{r['sub']}</p></div></div>
<div class="raf-hero-info">
{info}</div>
<div class="raf-key-ingredients"><h3>Ingredientes clave</h3><div class="raf-key-pills">{''.join(f'<span>{c}</span>' for c in r['claves'])}</div></div>
<a href="#af-pasos" class="raf-main-cta">Ir a la receta ↓</a>
</section>
<div class="raf-layout"><main class="raf-main-content">
<div class="raf-tip-modern"><div class="raf-tip-icon">💡</div><div><h3>Respuesta rápida</h3><p>{r['rapida']}</p></div></div>
<p>{enlaces(r['intro'])}</p>
<div class="raf-temperature-card"><h3>🌡️ Dato rápido de cocción</h3><table class="af-specs-table"><tbody>
{dato}</tbody></table></div>
<section class="raf-section"><h2>🛒 Ingredientes</h2><div class="raf-ingredient-card"><ul>
{''.join(f'<li>{x}</li>' + chr(10) for x in r['ing'])}</ul></div></section>
<section class="raf-section">
<h2>🛒 Lo que necesitas</h2>
<ul class="raf-tools-list">
{chr(10).join(map(item, r['acc']))}
</ul>
</section>
<section class="raf-section" id="af-pasos"><h2>👩‍🍳 Preparación paso a paso</h2>
{pasos}</section>
<div class="raf-important-modern"><div class="raf-important-icon">!</div><div><h3>Error frecuente</h3><p>{r['error']}</p></div></div>
<section class="raf-section"><h2>🩺 Si algo sale mal</h2><div class="af-specs"><table><tbody>
<tr><th scope="col"><strong>Fallo</strong></th><th scope="col"><strong>Causa y arreglo</strong></th></tr>
{''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' + chr(10) for a, b in r['fallos'])}</tbody></table></div></section>
<section class="raf-section"><h2>⚠️ Antes de servirla: etiquetas y alergias</h2>
<p>{enlaces(r['ojo'])}</p></section>
<section class="raf-section"><h2>🔄 Variaciones</h2>
{''.join(f'<p>{i} <strong>{a}:</strong> {enlaces(b)}</p>' + chr(10) for i, a, b in r['var'])}</section>
<section class="raf-section"><h2>🧊 Conservar y recalentar</h2>
<p>{enlaces(r['conservar'])}</p></section>
<section class="raf-section"><h2>🍽️ Con qué acompañar</h2>
<p>{enlaces(r['acompanar'])} Los tiempos de otros alimentos están en la <a href="{WEB}/tiempos-y-temperatura-de-freidora-de-aire-tabla-2026/">tabla de tiempos y temperatura</a>.</p></section>
<section class="af-faq raf-faq-modern"><h2>Preguntas frecuentes</h2>
{''.join(f'<details class="af-faq-item"><summary>{q}</summary><p>{enlaces(a)}</p></details>' + chr(10) for q, a in r['faq'])}</section>
</main></div>
<section class="raf-final-text"><p>Esta receta está en: {dietas}. Los tiempos son orientativos: cambian con el modelo y con lo llena que vaya la cesta.</p></section>
<script type="application/ld+json">{json.dumps(datos, ensure_ascii=False)}</script>
</article>
<!-- /wp:html -->"""


def comprobar(html, existentes):
    """Fallos que impiden publicar."""
    fallos = [f"<{e}> descuadrada" for e in ("section", "main", "article", "div", "ul", "li", "table", "p", "a", "details", "strong")
              if len(re.findall(rf"<{e}[\s>]", html)) != html.count(f"</{e}>")]
    fallos += [f"enlace a una página que no existe: {s}" for s in re.findall(rf'href="{WEB}/([a-z0-9-]+)/"', html) if s not in existentes]
    fallos += [f"enlace de Amazon sin etiqueta: {a[:90]}" for a in re.findall(r"<a [^>]*amazon\.es[^>]*>", html)
               if f"tag={TAG}" not in a or "sponsored" not in a]
    if "€" in html or re.search(r"\[[a-z0-9-]+\|", html):
        fallos.append("lleva precios o un enlace mal escrito")
    return fallos


def pagina(clave, entrada, ojo, extra, preguntas):
    slug, que = PAGINA[clave]
    faq = "".join(f'<details class="af-faq-item"><summary>{q}</summary><p>{a}</p></details>' for q, a in preguntas)
    return slug, {"title": f"{que[0].upper()}{que[1:]} en freidora de aire", "slug": slug, "status": "publish", "content": f"""<!-- wp:html -->
<div class="rafsec">[raf_dieta tipo="{clave}" lista="menu"]
<p>{entrada}</p>
<h2>⭐ Pensadas para esta dieta</h2>
[raf_dieta tipo="{clave}" lista="nuevas"]
<h2>⚠️ Antes de cocinar</h2><p>{ojo}</p>
<h2>📋 Más recetas del blog que también sirven</h2><p>{extra}</p>
[raf_dieta tipo="{clave}" lista="todas"]
<section class="af-faq raf-faq-modern"><h2>Preguntas frecuentes</h2>{faq}</section></div>
<!-- /wp:html -->"""}


PAGINAS = [
    pagina("sin-gluten", "Aquí están las <strong>recetas sin gluten en freidora de aire</strong> del blog, para personas celíacas o con sensibilidad al gluten: "
           "pan, pizza, rebozados y dulces hechos con otras harinas, y platos de siempre que no llevan trigo.", CELIACOS,
           "Estas no se pensaron para celíacos, pero sus ingredientes principales no llevan gluten. Debajo de algunas te decimos qué mirar o qué versión evitar.",
           [("¿Puede un celíaco usar una freidora de aire compartida?", "Solo si se limpia a fondo antes: cesta, rejilla y la zona de la resistencia, donde se quedan migas. Lo más seguro es un molde o una cesta de uso exclusivo."),
            ("¿Qué uso para rebozar sin gluten?", "Pan rallado sin gluten, copos de maíz certificados, sémola de maíz o harina de garbanzo, siempre con la mención «sin gluten» en el envase."),
            ("¿La avena es apta para celíacos?", "Solo la certificada sin gluten, y no todas las personas celíacas la toleran. Consúltalo antes con tu médico.")]),
    pagina("sin-lactosa", "Estas son las <strong>recetas sin lactosa en freidora de aire</strong>: croquetas, bizcochos y rebozados con aceite y bebidas vegetales, "
           "y platos de siempre que nunca han llevado leche.", LECHE + " En esta lista casi todas las recetas van sin ningún lácteo; la tarta de queso es la excepción.",
           "Hemos revisado sus ingredientes: no llevan leche, queso, nata ni mantequilla. Debajo de algunas te decimos qué envasado hay que mirar.",
           [("¿Qué bebida vegetal va mejor para una bechamel?", "La de soja sin azúcar, porque tiene más proteína y espesa mejor. Las de avena y arroz quedan más dulces y sueltas."),
            ("¿Con qué cambio la mantequilla?", "Con aceite de oliva suave. Por cada 100 g de mantequilla, usa unos 80 ml de aceite."),
            ("¿El pan rallado lleva leche?", "Algunos sí. Mira en la etiqueta si pone leche, suero o lactosa.")]),
    pagina("sin-huevo", "En esta página están las <strong>recetas sin huevo en freidora de aire</strong>: bizcochos que suben, albóndigas que no se abren y rebozados "
           "que se agarran sin él.", HUEVO,
           "Tampoco llevan huevo entre sus ingredientes. Debajo de algunas te decimos qué envasado hay que mirar.",
           [("¿Con qué rebozo si no puedo usar huevo?", "Con una crema de harina y agua, o de harina de garbanzo y agua. Tiene que quedar como un yogur líquido."),
            ("¿Qué sustituye al huevo en un bizcocho?", "Yogur o bebida vegetal con un poco de vinagre y bicarbonato. Hay que hornearlo nada más mezclar."),
            ("¿Cómo ligo unas albóndigas?", "Con patata cocida machacada, la misma que usamos en nuestra receta, o con semillas de lino molidas y agua.")])]
DESCRIPCION = {"sin-gluten": "Recetas sin gluten en freidora de aire para celíacos: pan, pizza, croquetas, nuggets, bizcochos y platos de siempre, con lo que hay que mirar.",
               "sin-lactosa": "Recetas sin lactosa en freidora de aire: croquetas, bizcochos, rebozados y platos de siempre sin leche, con trucos para sustituirla.",
               "sin-huevo": "Recetas sin huevo en freidora de aire: bizcochos, magdalenas, albóndigas, rebozados y más platos aptos para alergia al huevo."}


def pedir(ruta, cab, datos=None, **mas):
    cuerpo = None if datos is None else datos if isinstance(datos, bytes) else json.dumps(datos).encode()
    return json_de(f"{WEB}/wp-json/wp/v2/{ruta}", cabeceras={**cab, "Content-Type": "application/json", **mas},
                   datos=cuerpo, metodo="POST" if cuerpo is not None else None)


def por_slug(tipo, slug, cab, campos="id,slug"):
    estados = "&status=publish,draft,pending,private,future,trash" if tipo != "tags" else ""
    r = pedir(f"{tipo}?slug={slug}{estados}&context=edit&_fields={campos}", cab)
    return r[0] if r else None


def subir_fotos(r, carpeta, cab):
    """({nombre: dirección}, id de la portada). La foto ya subida se reutiliza."""
    n, fotos, destacada = nombre(r["slug"]), {}, 0
    for foto, alt in [(f"{n}-freidora-de-aire", r["titulo"])] + [(f"{n}-paso-{i}", p[2]) for i, p in enumerate(r["pasos"], 1)]:
        ya = pedir(f"media?slug={foto}&_fields=id,source_url", cab)
        if ya:
            m = ya[0]
        else:
            m = pedir("media", cab, (carpeta / f"{foto}.jpg").read_bytes(),
                      **{"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{foto}.jpg"'})
            pedir(f"media/{m['id']}", cab, {"alt_text": alt, "title": f"IA: {alt}"})
        fotos[foto] = m["source_url"]
        destacada = destacada or m["id"]
    return fotos, destacada


def renovar_pagina(clave, cab):
    """Las páginas de vegetarianas y veganas ya existían: solo se cambian su menú y su lista de novedades por los del plugin."""
    p = por_slug("pages", PAGINA[clave][0], cab, "id,slug,content")
    antes = p["content"]["raw"]
    if "[raf_dieta" in antes:
        return
    RESPALDO.mkdir(exist_ok=True)
    (RESPALDO / f"pagina-{p['id']}.html").write_text(antes, encoding="utf-8")
    nuevas = f'<h2>⭐ Recetas nuevas</h2>\n[raf_dieta tipo="{clave}" lista="nuevas"]\n'
    if clave == "vegetariana":
        nuevas += '<h2>🌱 También vegetarianas: las veganas</h2>\n[raf_dieta tipo="vegana" lista="nuevas"]\n'
    despues, a = re.subn(r'<div class="rv-switch">.*?</div>', f'[raf_dieta tipo="{clave}" lista="menu"]', antes, count=1, flags=re.S)
    despues, b = re.subn(r"<h2>⭐ Receta nueva</h2>\s*<ul class=\"rv-grid\">.*?</ul>", lambda m: nuevas, despues, count=1, flags=re.S)
    if a != 1 or b != 1:
        raise ValueError(f"la página {PAGINA[clave][0]} ha cambiado y no se toca")
    pedir(f"pages/{p['id']}", cab, {"content": despues})
    print(f"Página renovada: {PAGINA[clave][0]}")


def main():
    carpeta, recetas = Path(sys.argv[1]), A + B
    slugs = {r["slug"] for r in recetas}
    propias = slugs | {p[0] for p in PAGINA.values()} | set(YA_PUBLICADAS)
    if "--html" in sys.argv:
        salida = Path(sys.argv[sys.argv.index("--html") + 1])
        salida.mkdir(parents=True, exist_ok=True)
        existentes = propias | set(json.loads((carpeta / "slugs.json").read_text()))
        mal = 0
        for r in recetas:
            n = nombre(r["slug"])
            html = montar(r, {f: f"{f}.jpg" for f in [f"{n}-freidora-de-aire"] + [f"{n}-paso-{i}" for i in range(1, len(r["pasos"]) + 1)]})
            (salida / f"{r['slug']}.html").write_text(html, encoding="utf-8")
            for f in comprobar(html, existentes):
                mal += 1
                print(f"{r['slug']}: {f}")
        print(f"{len(recetas)} recetas, {mal} fallos")
        return
    cab = auth()
    # los enlaces internos se comprueban contra lo publicado
    citadas = sorted({s for r in recetas for s in re.findall(r"\[([a-z0-9-]+)\|", json.dumps(r, ensure_ascii=False))} - propias)
    existentes = propias | {"tiempos-y-temperatura-de-freidora-de-aire-tabla-2026"}
    for i in range(0, len(citadas), 20):
        existentes |= {p["slug"] for p in pedir(f"posts?per_page=100&slug={','.join(citadas[i:i + 20])}&_fields=slug", cab)}
    etiquetas = {}
    for d in PAGINA:
        t = por_slug("tags", f"dieta-{d}", cab) or pedir("tags", cab, {"name": f"Dieta: {PAGINA[d][1]}", "slug": f"dieta-{d}"})
        etiquetas[d] = t["id"]
    for slug, datos in PAGINAS:
        if not por_slug("pages", slug, cab):
            clave = next(d for d in PAGINA if PAGINA[d][0] == slug)
            p = pedir("pages", cab, {**datos, "excerpt": DESCRIPCION[clave]})
            print(f"Página: {p['link']}")
    fallos = nuevas = 0
    for r in recetas:
        try:
            if por_slug("posts", r["slug"], cab):
                print(f"Ya estaba: {r['slug']}")
                continue
            fotos, destacada = subir_fotos(r, carpeta, cab)
            html = montar(r, fotos)
            errores = comprobar(html, existentes)
            if errores:
                raise ValueError("; ".join(errores))
            p = pedir("posts", cab, {"title": r["titulo"], "slug": r["slug"], "status": "publish", "content": html, "excerpt": r["extracto"],
                                     "categories": [r["cat"]], "tags": [etiquetas[d] for d in r["dietas"]], "featured_media": destacada,
                                     "meta": {"_jetpack_dont_email_post_to_subs": True, "jetpack_publicize_feature_enabled": False}})
            nuevas += 1
            print(f"Publicada: {p['link']} ({p['id']})", flush=True)
            time.sleep(1)
        except (ValueError, OSError) as e:
            fallos += 1
            detalle = e.read().decode(errors="replace")[:300] if isinstance(e, urllib.error.HTTPError) else ""
            print(f"::error::{r['slug']}: {e} {detalle}", flush=True)
    for slug, dietas in YA_PUBLICADAS.items():
        p = por_slug("posts", slug, cab, "id,tags")
        pedir(f"posts/{p['id']}", cab, {"tags": sorted(set(p["tags"]) | {etiquetas[d] for d in dietas})})
    for clave in ("vegetariana", "vegana"):
        try:
            renovar_pagina(clave, cab)
        except ValueError as e:
            fallos += 1
            print(f"::error::{e}")
    print(f"::notice::{nuevas} recetas publicadas, {fallos} con fallos")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
