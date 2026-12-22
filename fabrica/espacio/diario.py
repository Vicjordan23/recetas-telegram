"""El reel del espacio de hoy, listo para la cola de reels de cada web.

Uso: python diario.py <chollesla|recetas|voltio|brico> <carpeta> [AAAA-MM-DD]
Deja en la carpeta espacio.mp4 y espacio.json (textos de cada red y título de YouTube). El generador de reels de cada
repositorio lo recoge y lo pone en lugar del primer reel de producto del día: el total diario no cambia. Si algo falla
aquí no queda espacio.json y ese día salen los reels de producto de siempre."""
import datetime
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import crear

EMPIEZA = datetime.date(2026, 12, 23)
PLAZA = {"mayor": "la Plaza Mayor", "sol": "la Puerta del Sol", "santaana": "la plaza de Santa Ana"}
CREDITOS = "Vídeo de animación hecho por ordenador, con voz de IA. Imágenes: NASA, Copernicus/EOX, PNOA CC-BY 4.0 scne.es y Catastro."
REDES = {
    "chollesla": {"nombre": "Chollesla", "que": "accesorios para tu Tesla con los chollos de Amazon", "canal": True,
                  "etiquetas": "#Tesla #AccesoriosTesla #ModelY #Model3 #Madrid"},
    "recetas": {"nombre": "Recetas de Airfryer", "que": "recetas fáciles y freidoras de aire comparadas", "canal": True,
                "etiquetas": "#Airfryer #FreidoraDeAire #RecetasFaciles #Cena #Madrid"},
    "voltio": {"nombre": "Chollo Voltio", "que": "accesorios para tu coche eléctrico con los chollos de Amazon", "canal": False,
               "etiquetas": "#CocheElectrico #Chollos #AccesoriosCoche #Madrid"},
    "brico": {"nombre": "Chollobrico", "que": "herramientas y bricolaje con los chollos de Amazon", "canal": False,
              "etiquetas": "#Bricolaje #Herramientas #Chollos #Madrid"},
}


def punto(texto):
    return texto if texto[-1] in "?!…." else texto + "."


def frase(rotulo):
    """«¿TIENES AIRFRYER?» -> «¿Tienes airfryer?»"""
    t = rotulo.lower()
    i = next(k for k, c in enumerate(t) if c.isalnum())
    return (t[:i] + t[i].upper() + t[i + 1:]).replace("tesla", "Tesla")


def textos(clave, marca, guion, escena):
    """Lo que se escribe en cada red. El canal de Telegram solo recibe reels en Chollesla y Recetas, como hasta ahora."""
    r, web = REDES[clave], marca["web"]
    enlace = lambda red: "https://%s/?utm_source=%s&utm_medium=social&utm_campaign=espacio-%s" % (web, red, escena["lugar"])
    gancho = "🚀 %s\nDel espacio a %s en 6 segundos… y directos a la puerta de %s." % (frase(guion["rotulo"][0]), PLAZA[escena["lugar"]], r["nombre"])
    nota = "(La tienda es de dibujos animados; la de verdad está en la web.)"
    pie = "%s\n%s" % (CREDITOS, r["etiquetas"])
    sale = {"facebook": "%s\n\n👉 %s: %s\n📢 Telegram: https://%s\n\n%s\n%s" % (gancho, r["que"][0].upper() + r["que"][1:], enlace("facebook"), marca["telegram"], nota, pie)}
    for red in ("instagram", "tiktok"):
        sale[red] = "%s\n\n👉 %s: %s (enlace en la bio)\n📢 Telegram: %s\n\n%s\n%s" % (gancho, r["que"][0].upper() + r["que"][1:], web, marca["telegram"], nota, pie)
    if r["canal"]:
        sale["telegram"] = {"texto": "%s\n\n%s\n%s" % (gancho, nota, CREDITOS), "botones": [["🌐 Entrar en " + web, enlace("telegram")]]}
    return sale


def main():
    clave, carpeta = sys.argv[1], Path(sys.argv[2])
    hoy = datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
    if hoy < EMPIEZA:
        return print("El reel del espacio empieza el", EMPIEZA)
    carpeta.mkdir(parents=True, exist_ok=True)
    marca = json.loads((crear.AQUI / "marcas.json").read_text(encoding="utf-8"))[clave]
    guion, escena = crear.crear(clave, hoy, carpeta / "espacio.mp4")
    (carpeta / "espacio.json").write_text(json.dumps({
        "fecha": str(hoy), "titulo": "%s Del espacio a %s #Shorts" % (punto(frase(guion["rotulo"][0])), PLAZA[escena["lugar"]]),
        "textos": textos(clave, marca, guion, escena)}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
