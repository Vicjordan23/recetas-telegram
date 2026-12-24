#!/usr/bin/env python3
"""Publica en recetasdeairfryer.com las recetas de recetas.py con las fotos hechas por «Fotos de recetas nuevas con IA».

Campos de cada receta: slug, cat (categoría de WordPress), cocina, titulo, sub, extracto, etiqueta (sello), prep/coc (minutos, texto), rac,
dif, claves (3), acc (códigos de PRODUCTOS/MOTIVOS de mejoras_recetas.py), rapida, intro, dato (temperatura, tiempo, clave), ing,
pasos (título, texto, texto alternativo, indicaciones de la foto), error, fallos, ojo, var, conservar, acompanar, faq y foto (indicaciones
de la portada). [slug|texto] es un enlace a otra receta.

No duplica: la foto o la entrada que ya existe se deja como está, para no pisar lo que se cambie después en WordPress.
No manda correo a los suscriptores ni publica en redes.

Uso: python3 publicar.py FOTOS [--html CARPETA]    (--html: solo escribe las recetas en archivos, sin conectarse a nada)
"""
import errno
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
from portadas import ampliar  # noqa: E402
from recetas import RECETAS  # noqa: E402

CATEGORIA = {220: "Desayuno y merienda", 221: "Postre", 222: "Plato principal", 223: "Plato principal", 224: "Plato principal",
             225: "Aperitivo", 226: "Pan"}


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
    datos = {"@context": "https://schema.org", "@type": "Recipe", "name": r["titulo"], "description": r["extracto"], "image": [portada],
             "author": {"@type": "Organization", "name": "Recetas de Airfryer", "url": f"{WEB}/"},
             "recipeCategory": CATEGORIA[r["cat"]], "recipeCuisine": r["cocina"],
             "prepTime": f"PT{r['prep'][0]}M", "cookTime": f"PT{r['coc'][0]}M", "recipeYield": r["rac"],
             "recipeIngredient": [plano(x) for x in r["ing"]],
             "recipeInstructions": [{"@type": "HowToStep", "name": t, "text": plano(x), "image": fotos[f"{n}-paso-{i}"]}
                                    for i, (t, x, _, _) in enumerate(r["pasos"], 1)]}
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
<div class="raf-important-modern"><div class="raf-important-icon">!</div><div><h3>Error frecuente</h3><p>{enlaces(r['error'])}</p></div></div>
<section class="raf-section"><h2>🩺 Si algo sale mal</h2><div class="af-specs"><table><tbody>
<tr><th scope="col"><strong>Fallo</strong></th><th scope="col"><strong>Causa y arreglo</strong></th></tr>
{''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' + chr(10) for a, b in r['fallos'])}</tbody></table></div></section>
<section class="raf-section"><h2>⚠️ Seguridad y alergias</h2>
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
<section class="raf-final-text"><p>Los tiempos son orientativos: cambian con el modelo y con lo llena que vaya la cesta.</p></section>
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


def pedir(ruta, cab, datos=None, **mas):
    cuerpo = None if datos is None else datos if isinstance(datos, bytes) else json.dumps(datos).encode()
    for intento in range(1, 6):
        time.sleep(2)  # WordPress.com corta (429) si las peticiones van muy seguidas
        try:
            return json_de(f"{WEB}/wp-json/wp/v2/{ruta}", cabeceras={**cab, "Content-Type": "application/json", **mas},
                           datos=cuerpo, metodo="POST" if cuerpo is not None else None)
        except urllib.error.HTTPError as e:
            if e.code != 429 or intento == 5:
                raise
            espera = e.headers.get("Retry-After") or ""
            espera = min(int(espera), 300) if espera.isdigit() else 60 * intento
            print(f"Demasiadas peticiones: espero {espera} s", flush=True)
            time.sleep(espera)
        except urllib.error.URLError as e:  # corte de red; un POST solo se repite si no llegó a salir, para no subir nada dos veces
            if intento == 5 or (cuerpo is not None and getattr(e.reason, "errno", None) not in (errno.ENETUNREACH, errno.ECONNREFUSED)):
                raise
            print(f"Sin red ({e.reason}): espero {30 * intento} s", flush=True)
            time.sleep(30 * intento)


def por_slug(tipo, slug, cab, campos="id,slug"):
    r = pedir(f"{tipo}?slug={slug}&status=publish,draft,pending,private,future,trash&context=edit&_fields={campos}", cab)
    return r[0] if r else None


def subir_fotos(r, carpeta, cab):
    """({nombre: dirección}, id de la portada). La foto ya subida se reutiliza."""
    n, fotos, destacada = nombre(r["slug"]), {}, 0
    for foto, alt in [(f"{n}-freidora-de-aire", r["titulo"])] + [(f"{n}-paso-{i}", p[2]) for i, p in enumerate(r["pasos"], 1)]:
        ya = pedir(f"media?slug={foto}&_fields=id,source_url,alt_text", cab)
        if ya:
            m = ya[0]
            if not m["alt_text"]:  # se subió, pero el corte llegó antes de ponerle el texto
                pedir(f"media/{m['id']}", cab, {"alt_text": alt, "title": f"IA: {alt}"})
        else:
            jpg = (carpeta / f"{foto}.jpg").read_bytes()
            m = pedir("media", cab, ampliar(jpg) if foto.endswith("-freidora-de-aire") else jpg,
                      **{"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{foto}.jpg"'})
            pedir(f"media/{m['id']}", cab, {"alt_text": alt, "title": f"IA: {alt}"})
        fotos[foto] = m["source_url"]
        destacada = destacada or m["id"]
    return fotos, destacada


def main():
    carpeta, propias = Path(sys.argv[1]), {r["slug"] for r in RECETAS}
    if "--html" in sys.argv:
        salida = Path(sys.argv[sys.argv.index("--html") + 1])
        salida.mkdir(parents=True, exist_ok=True)
        existentes = propias | set(json.loads((carpeta / "slugs.json").read_text()))
        mal = 0
        for r in RECETAS:
            n = nombre(r["slug"])
            html = montar(r, {f: f"{f}.jpg" for f in [f"{n}-freidora-de-aire"] + [f"{n}-paso-{i}" for i in range(1, len(r["pasos"]) + 1)]})
            (salida / f"{r['slug']}.html").write_text(html, encoding="utf-8")
            for f in comprobar(html, existentes):
                mal += 1
                print(f"{r['slug']}: {f}")
        print(f"{len(RECETAS)} recetas, {mal} fallos")
        return
    cab = auth()
    # los enlaces internos se comprueban contra lo publicado
    citadas = sorted({s for r in RECETAS for s in re.findall(r"\[([a-z0-9-]+)\|", json.dumps(r, ensure_ascii=False))} - propias)
    existentes = propias | {"tiempos-y-temperatura-de-freidora-de-aire-tabla-2026"}
    for i in range(0, len(citadas), 20):
        existentes |= {p["slug"] for p in pedir(f"posts?per_page=100&slug={','.join(citadas[i:i + 20])}&_fields=slug", cab)}
    fallos = nuevas = 0
    for r in RECETAS:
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
                                     "categories": [r["cat"]], "featured_media": destacada,
                                     "meta": {"_jetpack_dont_email_post_to_subs": True, "jetpack_publicize_feature_enabled": False}})
            nuevas += 1
            print(f"Publicada: {p['link']} ({p['id']})", flush=True)
            time.sleep(1)
        except (ValueError, OSError) as e:
            fallos += 1
            detalle = e.read().decode(errors="replace")[:300] if isinstance(e, urllib.error.HTTPError) else ""
            print(f"::error::{r['slug']}: {e} {detalle}", flush=True)
    print(f"::notice::{nuevas} recetas publicadas, {fallos} con fallos")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
