"""Primera línea de los mensajes de Telegram (23/12/2026, Vic: usar ya la skill «mensajes-telegram»).

Mismo archivo en tesla-telegram, recetas-telegram, chollovoltio y chollobrico: un cambio va en los cuatro.
La primera línea es lo que se ve en la notificación: producto corto y rebaja real, en menos de 80 caracteres.
"""
import re

TOPE = 48
_COLA = re.compile(r"(?:\s+(?:de \d+|de|para|con|y|e|o|en|del|la|el|los|las|al|a|sin|por|un|una|su|tu|compatible|compatible con|tesla|tesla model|model)|[\s,;:.…&+/|–-]+)+$", re.I)
_DESTINO = re.compile(  # «… para Tesla Model Y 2025-2026»: el modelo ya va en la segunda línea
    r",?\s+(?:compatible (?:con|with)|(?:apt[oa]|diseñad[oa]) para|para)\s+(?:el |la |tu |coche |nuevo |new )*"
    r"(?:tesla|model [3yY]|kia|byd|leapmotor|renault|toyota|changan|deepal|citro[eë]n|skoda|škoda|xpeng|mercedes|volvo|cupra|geely|"
    r"volkswagen|vw|hyundai|mg|bmw|audi|ford|peugeot|opel|dacia|mini|fiat|jeep|nissan|smart|omoda|jaecoo)\b.*$", re.I)


# Palabras que dicen qué es el producto; si el nombre recortado no trae ninguna, se busca la primera del título.
_QUE_ES = re.compile(
    r"\b(?:alfombr\w+|esterill?as?|tapetes?|parasol\w*|fundas?|protector\w*|organizador\w*|compartimentos?|cajas?|bandejas?|soportes?|cargador\w*|"
    r"cables?|hub|consola|portavasos|reposabrazos|escobillas?|aler[oó]n|difusor|llavero|tarjetero|guardabarros|ganchos?|espejo|filtros?|"
    r"adaptador\w*|luz|luces|l[aá]mpara|linterna|foco|tira|inflador|compresor|aspirador\w*|arrancador|baliza|c[aá]mara|dashcam|nevera|"
    r"papelera|cubre\w*|cubiertas?|carcasa|marco|pedales|pegatinas?|adhesiv\w+|umbral\w*|l[aá]mina|cristal|kit|juego|set|bolsa|"
    r"\w*taladro|atornillador|destornillador\w*|\w*amoladora|\w*sierra|lijadora|martillo|soplador|corta\w+|podadora|desbrozadora|"
    r"multiherramienta|herramienta|llaves?|alicates?|brocas?|tacos?|tornillos?|nivel|clavadora|router|fresadora|cepillo|pistola|"
    r"hidrolimpiadora|limpiadora|robot|bomba|combo|malet[ií]n|(?<!con )(?<!sin )bater[ií]as?|freidora\w*|hornos?|moldes?|papel|term[oó]metro|"
    r"pulverizador|rejillas?|b[aá]scula|tostador\w*|sart[eé]n|cafetera|batidora|sandwichera|olla|wallbox)\b", re.I)


def _recortar(nombre, tope):
    if len(nombre) > tope:
        nombre = re.sub(r"\s\d+$", "", nombre[: tope + 1].rsplit(" ", 1)[0])  # «… 6» era «… 6 litros»
    return _COLA.sub("", nombre)


def corto(titulo, tope=TOPE):
    """Nombre legible: sin corchetes, sin el modelo de coche y sin la retahíla de características."""
    t = re.sub(r"\[[^\]]*\]|【[^】]*】|[®™©]", " ", titulo)
    t = re.sub(r"^\s*\([^)]*\)", " ", t)
    partes = [re.sub(r"\s+", " ", x).strip(" ,;.-–") for x in re.split(r"\s[-–|:]\s|\s?\|\s?|,(?!\d)|[(;]|:\s", t)]
    partes = [x for x in partes if x]
    if not partes:
        return titulo.strip()[:tope]
    nombre = partes[0]
    if len(partes) > 1 and len(nombre.split()) <= 2 and not _QUE_ES.search(nombre):  # «Mellerware» solo no dice qué es
        nombre += " " + partes[1]
    nombre = _recortar(_DESTINO.sub("", " " + nombre).strip(), tope)
    if not _QUE_ES.search(nombre):  # «GAFAT Compatible con Kia EV3 … Parasol delantero»: marca y tipo de producto
        for parte in partes:
            m = _QUE_ES.search(parte)
            if m:
                sola = len(partes[0].split()) <= 3 and not _DESTINO.search(" " + partes[0])  # «Makita DHR202ZKX6»: el modelo se queda
                marca = partes[0] if sola and parte is not partes[0] else partes[0].split()[0]
                resto = _DESTINO.sub("", parte[m.start():])
                nombre = _recortar(resto if marca.lower() in ("para", "compatible", "apto", "apta") else f"{marca} {resto}", tope)
                break
    return nombre or partes[0][:tope]


def titular(titulo, pct=0, pvpr=False):
    """«Producto, un 20 % menos». `pvpr`: la referencia es el precio recomendado, y se dice."""
    nombre = corto(titulo)
    return f"{nombre}, {pct} % bajo el PVPR" if pct and pvpr else f"{nombre}, un {pct} % menos" if pct else nombre
