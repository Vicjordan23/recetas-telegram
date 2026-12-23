#!/usr/bin/env python3
"""Completa la lista de ingredientes visible de cuatro recetas (vic, 23/12/2026: «completalas»).

Solo enseñaban el primer grupo (caramelo, relleno…). Lo que faltaba estaba en los datos Recipe de la propia página y en
sus pasos: no hay cantidades inventadas. Añade los grupos al final del recuadro y no toca nada más; repetirlo no duplica.

Uso: python3 completar_ingredientes.py [--prueba]   (--prueba: lee lo publicado y dice qué haría, sin claves)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from articulos_auto import WEB, auth, json_de  # noqa: E402
from publicar import pedir  # noqa: E402

GRUPOS = {
    3671: [("Para el flan:", ["🥛 300 ml de leche entera", "🥚 3 huevos", "🍚 70 g de azúcar", "🥜 50 g de pistachos pelados, triturados en pasta",
                              "🌿 ½ cucharadita de esencia de vainilla"]),
           ("Para decorar:", ["🥜 Pistachos picados"])],
    3663: [("Para los rollitos:", ["🥟 10-12 obleas de rollito", "💧 Agua para sellar los bordes", "🫒 Aceite de oliva en spray"]),
           ("Para servir:", ["🍚 Azúcar glas", "🍫 Salsa de chocolate blanco", "🌿 Hojas de menta fresca"])],
    3686: [("Para la masa:", ["🥐 1 lata de masa de canutillos (o discos de hojaldre)"]),
           ("Para el rebozado:", ["🧈 40 g de mantequilla derretida", "🍚 60 g de azúcar", "🌰 1 cucharadita de canela molida"]),
           ("Para servir:", ["🍨 Helado de vainilla y salsa de caramelo"])],
    3708: [("Para las tortitas:", ["🌽 6 tortillas de maíz", "🫒 1 cucharada de aceite de oliva", "🧂 Sal al gusto"]),
           ("Para la salsa de queso:", ["🧀 100 g de queso crema", "🥛 2 cucharadas de leche", "🌿 1 cucharada de cebollino picado"])],
}
RECUADRO = re.compile(r'(<div class="raf-ingredient-card">(?:(?!</div>).)*</ul>)(\s*</div>)', re.S)


def completar(html, grupos):
    if grupos[0][0] in html:
        return None
    if len(RECUADRO.findall(html)) != 1:
        raise ValueError("no hay un único recuadro de ingredientes")
    nuevo = "".join(f"\n<h4>{titulo}</h4>\n<ul>\n" + "".join(f"<li>{x}</li>\n" for x in lista) + "</ul>" for titulo, lista in grupos)
    return RECUADRO.sub(lambda m: m[1] + nuevo + m[2], html)


def main():
    prueba = "--prueba" in sys.argv
    cab = {} if prueba else auth()
    fallos = 0
    for ident, grupos in GRUPOS.items():
        try:
            if prueba:
                html = json_de(f"{WEB}/wp-json/wp/v2/posts/{ident}?_fields=content")["content"]["rendered"]
            else:
                html = pedir(f"posts/{ident}?context=edit&_fields=content", cab)["content"]["raw"]
            nuevo = completar(html, grupos)
            if nuevo is None:
                print(f"Ya estaba: {ident}")
            elif prueba:
                print(RECUADRO.search(nuevo)[0])
            else:
                print("Completada:", pedir(f"posts/{ident}?_fields=link", cab, {"content": nuevo})["link"], flush=True)
        except (ValueError, OSError) as e:
            fallos += 1
            print(f"::error::{ident}: {e}")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
