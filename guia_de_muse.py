#!/usr/bin/env python3
"""Pasa una guía de compra escrita por los agentes de Muse al diseño del blog, en articulos_manual/ (29/12/2026, Vic).

Uso: python3 guia_de_muse.py <guia.json> <ajustes.json>
<guia.json> es lo que entrega Muse: titulo, extracto, respuesta, bloques (titulo, parrafos, tabla), preguntas, fuentes y, si hay, productos.
<ajustes.json> es lo que pone quien la revisa: foto y foto_url (portada), publicar (AAAA-MM-DD), etiqueta, subtitulo,
datos (tres [icono, nombre, valor]), consulta (fecha de las fuentes), productos ({"n.º de bloque": [{asin, nombre, texto}]})
y cambios ([texto viejo, texto nuevo]; cada uno tiene que estar en la guía).
Los párrafos de Muse pueden llevar enlaces <a>; el resto se escapa. No publica: eso lo hace articulos_manual.py en su día.
"""
import html
import json
import re
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent / "articulos_manual"
TAG = "freidoras002-21"


def e(t):
    return html.escape(t, quote=False)


def con_enlaces(t):
    """Escapa el texto y deja solo los enlaces."""
    trozos = re.split(r'(<a href="https://[^"<>]+"[^<>]*>|</a>)', t)
    fuera = [re.sub(r'^<a href="(https://(?!recetasdeairfryer\.com)[^"]+)"[^>]*>$',
                    r'<a href="\1" rel="nofollow noopener" target="_blank">', x) if i % 2 else e(x) for i, x in enumerate(trozos)]
    return "".join(fuera)


def tabla(t):
    cab = "".join(f'<th style="background:#7c1d14!important;color:#fff!important">{e(x)}</th>' for x in t["columnas"])
    filas = "".join("<tr>" + "".join(f'<td style="background:{("#fff", "#fbf1f0")[i % 2]}!important">{con_enlaces(x)}</td>' for x in f) + "</tr>"
                    for i, f in enumerate(t["filas"]))
    return f'<div class="raf-table-wrap"><table class="af-specs-table"><thead><tr>{cab}</tr></thead><tbody>{filas}</tbody></table></div>'


def producto(p):
    return (f"<h3>{e(p['nombre'])}</h3><p>{e(p['texto'])}</p>"
            f'<p class="raf-btn-wrap"><a class="raf-amazon-btn" data-asin="{p["asin"]}" href="https://www.amazon.es/dp/{p["asin"]}?tag={TAG}" '
            'target="_blank" rel="nofollow sponsored noopener">Ver en Amazon</a></p>')


def montar(g, a):
    secciones = "\n".join(
        f'<section class="raf-section" id="sec-{i}"><h2>{e(b["titulo"])}</h2>' + "".join(f"<p>{con_enlaces(x)}</p>" for x in b["parrafos"])
        + (tabla(b["tabla"]) if b.get("tabla") else "") + "".join(map(producto, {**g.get("productos", {}), **a.get("productos", {})}.get(str(i), []))) + "</section>"
        for i, b in enumerate(g["bloques"], 1))
    datos = "".join(f'<div class="raf-info-item"><span class="raf-info-icon">{i}</span><div><small>{e(n)}</small><strong>{e(v)}</strong></div></div>'
                    for i, n, v in a["datos"])
    faq = "".join(f'<details class="af-faq-item"><summary>{e(q["pregunta"])}</summary><p>{e(q["respuesta"])}</p></details>' for q in g["preguntas"])
    fuentes = ", ".join(f'<a href="{html.escape(f["url"])}" target="_blank" rel="nofollow noopener">{e(f["texto"])}</a>' for f in g["fuentes"])
    esquema = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["pregunta"], "acceptedAnswer": {"@type": "Answer", "text": q["respuesta"]}} for q in g["preguntas"]]},
        ensure_ascii=False).replace("</", "<\\/")
    # «sin_fuentes»: guías hechas solo con recetas nuestras, sin fabricantes que citar
    consultadas = "" if a.get("sin_fuentes") else (
        f'<section class="raf-section"><h2>Fuentes</h2><p>Consultadas el {a["consulta"]}: {fuentes}, y las fichas de Amazon.es de los '
        'productos enlazados. No hemos probado estos aparatos ni tenemos relación con las marcas.</p></section>\n')
    return (
        '<!-- wp:html -->\n<article class="af-recipe raf-modern-recipe"><section class="raf-hero-modern"><div class="raf-hero-image">'
        f'<img src="{a["foto_url"]}" alt="{html.escape(g["titulo"])}"><div class="raf-hero-overlay"></div><div class="raf-hero-content">'
        f'<span class="raf-verified">{e(a["etiqueta"])}</span><h1 class="af-hero-title">{e(g["titulo"])}</h1>'
        f'<p class="raf-hero-subtitle">{e(a["subtitulo"])}</p></div></div><div class="raf-hero-info">{datos}</div>'
        '<a href="#sec-1" class="raf-main-cta">Ver la guía ↓</a></section>\n<div class="raf-layout"><main class="raf-main-content">'
        f'<div class="raf-tip-modern"><div class="raf-tip-icon">💡</div><div><h3>Respuesta rápida</h3><p>{e(g["respuesta"])}</p></div></div>\n'
        f'{secciones}\n{consultadas}'
        f'<section class="af-faq raf-faq-modern"><h2>Preguntas frecuentes</h2>{faq}</section></main></div>\n'
        f'<script type="application/ld+json">{esquema}</script></article>\n<!-- /wp:html -->\n')


def main():
    crudo = Path(sys.argv[1]).read_text(encoding="utf-8")
    a = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    for viejo, nuevo in a.get("cambios", []):
        viejo, nuevo = (json.dumps(x, ensure_ascii=False)[1:-1] for x in (viejo, nuevo))
        if viejo not in crudo:
            sys.exit(f"No está en la guía: {viejo[:80]}")
        crudo = crudo.replace(viejo, nuevo)
    g = json.loads(crudo)
    ficha = {"slug": g["slug"], "titulo": g["titulo"], "extracto": g["extracto"], "categorias": g["categorias"],
             "foto": a["foto"], "publicar": a["publicar"]}
    (CARPETA / f"{g['slug']}.html").write_text(montar(g, a), encoding="utf-8")
    (CARPETA / f"{g['slug']}.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(g["slug"], "listo")


if __name__ == "__main__":
    main()
