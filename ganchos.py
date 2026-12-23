"""Ganchos de los reels automáticos (23/12/2026, Vic: usar ya la skill «ganchos-reels»).

Mismo archivo en tesla-telegram, recetas-telegram, chollovoltio y chollobrico: un cambio va en los cuatro.

Cada vídeo lleva dos ganchos: el hablado (se entiende en 2 segundos) y el de pantalla (6 palabras como máximo, para quien
lo ve sin sonido). Gemini propone tres con fórmulas distintas en la misma petición del guion, así que no gasta más cuota.
Aquí se descarta lo que no se puede decir, se evita repetir la fórmula de los últimos vídeos y se elige el mejor. Sin
Gemini hay una reserva por tipo de producto. La fórmula usada queda en reels/cola.json («gancho») para comparar vistas.
"""
import re
import zlib

FORMULAS = {
    "si te pasa": "«Si {situación concreta}, mira esto.»",
    "deja de": "«Deja de {costumbre}. Haz {alternativa}.»",
    "nadie te dice": "«Nadie te dice que {límite o compatibilidad que sale en la ficha}.»",
    "no necesitas": "«No necesitas {lo caro o complicado}. Te basta con {opción}.»",
    "pregunta": "«¿{la duda o el fastidio, como lo escribiría la gente en Google}?»",
    "llamada": "«Si tienes {modelo o aparato exacto de la ficha}, esto es para ti.»",
    "la pega": "«No lo compres si {caso en el que no sirve, según la ficha}.»",
}
MAX_PANTALLA = 6  # palabras
SIN_REPETIR = 2  # la fórmula no puede ser la de los 2 últimos vídeos
PROHIBIDO = re.compile(
    r"\b(yo lo uso|lo uso|he probado|hemos probado|lo probé|mi favorit[oa]|chollos?|chollazo|gratis|solo hoy|últim[ao]s? (?:unidades|horas|día)|"
    r"corre|date prisa|se agota|agotad[oa]|antes de que|en este vídeo|hola|bienvenid[oa]s?|garantizad[oa]|el mejor|la mejor|"
    r"clientes|opiniones|estrellas|euros?|oferta|rebajad[oa])\b|€|%", re.I)

# Reserva sin IA: (patrón en el título, [(fórmula, hablado, pantalla), ...]). Con dos a la misma altura, manda la primera fila.
# Son situaciones de quien mira, nunca datos del producto.
_TIPOS = {
    "coche": [
        (r"protector(?:es)?\b.{0,12}\bpantalla|vidrio templado|cristal templado", [
            ("pregunta", "¿La pantalla del coche siempre llena de huellas?", "¿PANTALLA LLENA DE HUELLAS?"),
            ("si te pasa", "Si te da miedo rayar la pantalla del coche, mira esto.", "QUE NO SE RAYE LA PANTALLA")]),
        (r"wallbox", [
            ("pregunta", "¿Todavía cargas el coche en un enchufe normal?", "¿AÚN CARGAS EN UN ENCHUFE?"),
            ("si te pasa", "Si cargar en casa se te hace eterno, mira esto.", "¿CARGAR EN CASA ES ETERNO?")]),
        (r"schuko|cargador (?:ev|coche el[eé]ctrico|port[aá]til)|cargador.*tipo 2", [
            ("pregunta", "¿Dónde cargas cuando no hay cargador cerca?", "¿Y SI NO HAY CARGADOR?"),
            ("si te pasa", "Si viajas en eléctrico, piensa en esto antes de salir.", "ANTES DE VIAJAR EN ELÉCTRICO")]),
        (r"soporte.*(?:m[oó]vil|tel[eé]fono|smartphone)|portam[oó]vil", [
            ("pregunta", "¿Dónde pones el móvil cuando conduces?", "¿DÓNDE PONES EL MÓVIL?")]),
        (r"bolsa.*cable", [("pregunta", "¿El cable de carga hecho un nudo en el maletero?", "¿EL CABLE HECHO UN NUDO?")]),
        (r"(?:soporte|gancho|organizador).*cable", [("pregunta", "¿El cable de carga siempre por el suelo?", "¿EL CABLE POR EL SUELO?")]),
        (r"cable.*tipo ?2|tipo ?2.*cable", [
            ("pregunta", "¿Llevas tu propio cable de carga en el coche?", "¿LLEVAS TU PROPIO CABLE?"),
            ("si te pasa", "Si llegas a un poste sin cable, te acordarás de esto.", "POSTE SIN CABLE. ¿Y AHORA?")]),
        (r"parasol|cortina|quitasol", [
            ("pregunta", "¿Tu coche es un horno cuando aparcas al sol?", "¿TU COCHE ES UN HORNO?"),
            ("si te pasa", "Si el volante quema al entrar, mira esto.", "¿TE QUEMA EL VOLANTE?")]),
        (r"alfombrillas? (?:de )?carga|cargador inal[aá]mbrico|carga inal[aá]mbrica", [
            ("si te pasa", "Si el móvil se te mueve en cada curva, mira esto.", "¿EL MÓVIL BAILA EN CURVAS?"),
            ("pregunta", "¿Dónde dejas el móvil cuando conduces?", "¿DÓNDE DEJAS EL MÓVIL?")]),
        (r"maletero|frunk", [
            ("pregunta", "¿Se te mancha el maletero cada vez que cargas algo?", "¿MALETERO SIEMPRE MANCHADO?"),
            ("si te pasa", "Si el maletero es un caos, mira esto.", "¿TU MALETERO ES UN CAOS?")]),
        (r"alfombrillas?|alfombras?", [
            ("pregunta", "¿Barro en la moqueta del coche otra vez?", "¿BARRO EN LA MOQUETA?"),
            ("si te pasa", "Si limpiar el suelo del coche es una pesadilla, mira esto.", "¿SUELO DEL COCHE IMPOSIBLE?")]),
        (r"(?:funda|carcasa).*(?:llave|mando|tarjeta)|llavero|tarjetero", [
            ("pregunta", "¿Tu llave del coche está llena de arañazos?", "¿TU LLAVE, LLENA DE ARAÑAZOS?"),
            ("si te pasa", "Si la llave del coche va suelta en el bolsillo, mira esto.", "¿LA LLAVE SUELTA EN EL BOLSILLO?")]),
        (r"volante", [
            ("pregunta", "¿Se te resbala el volante del coche?", "¿SE TE RESBALA EL VOLANTE?"),
            ("si te pasa", "Si el volante está gastado o frío, mira esto.", "¿VOLANTE GASTADO O FRÍO?")]),
        (r"asientos?|respaldo", [
            ("pregunta", "¿Migas, pelos y manchas en los asientos?", "¿MANCHAS EN LOS ASIENTOS?"),
            ("si te pasa", "Si llevas niños o perro en el coche, mira esto.", "¿NIÑOS O PERRO EN EL COCHE?")]),
        (r"organizador|bandeja|caja de almacenamiento|consola|reposabrazos", [
            ("pregunta", "¿Pierdes las cosas dentro del coche?", "¿PIERDES COSAS EN EL COCHE?"),
            ("si te pasa", "Si la consola del coche es un cajón de sastre, mira esto.", "¿TU CONSOLA ES UN CAOS?")]),
        (r"inflador|compresor (?:de )?aire|air compressor", [
            ("pregunta", "¿Cuándo miraste la presión de las ruedas?", "¿CUÁNDO MIRASTE LAS RUEDAS?"),
            ("si te pasa", "Si te salta el aviso de presión lejos de casa, mira esto.", "AVISO DE PRESIÓN. ¿Y AHORA?")]),
        (r"nevera|enfriador", [("pregunta", "¿La bebida llega caliente en cada viaje?", "¿LA BEBIDA LLEGA CALIENTE?")]),
        (r"luz|luces|led\b", [("pregunta", "¿Se ve poco dentro del coche por la noche?", "¿TU COCHE, A OSCURAS?")]),
        (r"\bhub\b|cargador.*usb|usb.*cargador|cargador (?:de )?coche", [
            ("pregunta", "¿Todos quieren cargar el móvil a la vez?", "¿FALTAN ENCHUFES EN EL COCHE?")]),
        (r"papelera|cubo de basura", [("pregunta", "¿Dónde tiras la basura cuando conduces?", "¿Y LA BASURA DEL COCHE?")]),
        (r"amortiguador", [("pregunta", "¿Las puertas del coche suenan a golpe seco?", "¿PUERTAS QUE SUENAN A GOLPE?")]),
        (r"aler[oó]n|spoiler|difusor|emblema|insignia|letras|tapacubos|parrilla|fibra de carbono", [
            ("pregunta", "¿Tu coche es igual que todos los demás?", "¿TU COCHE, IGUAL QUE TODOS?")]),
        (r"arrancador", [("si te pasa", "Si un día el coche no arranca, te acordarás de esto.", "¿Y SI NO ARRANCA?")]),
        (r"aspirador", [("pregunta", "¿Migas y arena por todo el coche?", "¿MIGAS POR TODO EL COCHE?")]),
        (r"escobillas?|limpiaparabrisas", [
            ("pregunta", "¿Tus escobillas dejan rayas cuando llueve?", "¿RAYAS CUANDO LLUEVE?")]),
        (r"umbral|guardabarros|estribera", [
            ("pregunta", "¿Arañazos en la entrada de las puertas?", "¿PUERTAS LLENAS DE ROCES?")]),
        (r"baliza|v16", [("pregunta", "¿Llevas ya la baliza V16 en el coche?", "¿LLEVAS LA BALIZA V16?")]),
        (r"dashcam|c[aá]mara (?:de |para )?coche", [("pregunta", "¿Tienes pruebas si te dan un golpe?", "¿PRUEBAS SI TE DAN UN GOLPE?")]),
        (r"pedal(?:es)?", [("pregunta", "¿Se te resbala el pie en los pedales?", "¿SE TE RESBALA EL PIE?")]),
    ],
    "brico": [
        (r"motosierra|podadora", [
            ("pregunta", "¿Ramas por cortar y nada con qué hacerlo?", "¿RAMAS POR CORTAR?"),
            ("si te pasa", "Si podar a mano te deja los brazos molidos, mira esto.", "¿PODAR A MANO TE AGOTA?")]),
        (r"amoladora|radial", [
            ("pregunta", "¿Te toca cortar metal o azulejo en casa?", "¿CORTAR METAL O AZULEJO?"),
            ("si te pasa", "Si el cable de la radial siempre estorba, mira esto.", "¿EL CABLE SIEMPRE ESTORBA?")]),
        (r"(?:llave|(?:des)?tornillador|pistola) de (?:impacto|pulsos)", [
            ("pregunta", "¿Un tornillo que no hay quien lo mueva?", "¿TORNILLO IMPOSIBLE?")]),
        (r"martillo perforador|sds", [("pregunta", "¿Se te resiste el hormigón?", "¿SE TE RESISTE EL HORMIGÓN?")]),
        (r"brocas?", [
            ("pregunta", "¿Te falta siempre la broca que necesitas?", "¿TE FALTA SIEMPRE ESA BROCA?"),
            ("si te pasa", "Si tus brocas ya no muerden, mira esto.", "¿TUS BROCAS YA NO CORTAN?")]),
        (r"taladro|atornillador", [
            ("pregunta", "¿Colgar una balda se te hace un mundo?", "¿COLGAR UNA BALDA CUESTA?"),
            ("si te pasa", "Si montas los muebles a mano, mira esto.", "¿MONTAS MUEBLES A MANO?")]),
        (r"\bsierra|serrucho|caladora|ingletadora|ingletar", [
            ("pregunta", "¿Tus cortes en madera salen torcidos?", "¿TE SALEN TORCIDOS LOS CORTES?")]),
        (r"lijadora|lijar", [
            ("si te pasa", "Si lijar a mano te lleva toda la tarde, mira esto.", "¿TODA LA TARDE LIJANDO?")]),
        (r"cortac[eé]sped|desbrozadora|cortasetos", [
            ("pregunta", "¿El jardín te come los fines de semana?", "¿EL JARDÍN TE QUITA TIEMPO?")]),
        (r"soplador", [("pregunta", "¿Hojas por todas partes otra vez?", "¿HOJAS POR TODAS PARTES?")]),
        (r"aspirador", [("si te pasa", "Si cada obra acaba llena de polvo, mira esto.", "¿POLVO DESPUÉS DE CADA OBRA?")]),
        (r"nivel l[aá]ser|\bnivel\b", [("pregunta", "¿Tus cuadros siempre quedan torcidos?", "¿CUADROS SIEMPRE TORCIDOS?")]),
        (r"linterna|foco|l[aá]mpara", [("pregunta", "¿Trabajas a oscuras debajo del fregadero?", "¿TRABAJAS A OSCURAS?")]),
        (r"caja de herramientas|malet[ií]n|tool box|organizador", [
            ("pregunta", "¿Cuánto tardas en encontrar una herramienta?", "¿DÓNDE ESTÁ ESA HERRAMIENTA?")]),
        (r"tacos?\b|tornillos?", [("pregunta", "¿El taco gira y no agarra?", "¿EL TACO GIRA Y NO AGARRA?")]),
        (r"alicates?|destornilladores|llaves? (?:combinadas?|ajustables?)", [
            ("pregunta", "¿Te falta la herramienta justo cuando hace falta?", "¿TE FALTA JUSTO ESA?")]),
        (r"hidrolimpiadora", [("pregunta", "¿La terraza no hay quien la limpie?", "¿TERRAZA IMPOSIBLE DE LIMPIAR?")]),
        (r"multiherramienta|multifunci[oó]n|rotativa|multitool", [
            ("pregunta", "¿Ese rincón donde no entra ninguna máquina?", "¿RINCONES DONDE NADA ENTRA?")]),
        (r"(?<!\ba )(?<!con )(?<!sin )(?<!por )\b(?:cargador|bater[ií]as?)\b", [
            ("pregunta", "¿La batería se acaba a mitad de faena?", "¿SIN BATERÍA A MITAD?")]),
    ],
    "recetas": [
        (r"papel", [("pregunta", "¿Harto de frotar la cesta de la freidora?", "¿HARTO DE FROTAR LA CESTA?")]),
        (r"moldes?|silicona", [
            ("pregunta", "¿Se te pega todo en la cesta?", "¿SE TE PEGA TODO?"),
            ("si te pasa", "Si la masa se cuela por la rejilla, mira esto.", "¿LA MASA SE CUELA?")]),
        (r"pulverizador|spray|aceitera|dispensador de aceite", [
            ("pregunta", "¿Echas demasiado aceite sin querer?", "¿DEMASIADO ACEITE SIN QUERER?")]),
        (r"term[oó]metro", [("pregunta", "¿Dorado por fuera y crudo por dentro?", "¿CRUDO POR DENTRO?")]),
        (r"rejilla|accesorios|\bkit\b", [("pregunta", "¿Solo usas la freidora para patatas?", "¿SOLO HACES PATATAS?")]),
        (r"(?:(?:freidora|air ?fryer).*)?(?:doble (?:cesta|c[aá]mara|caj[oó]n|compartimento)|compartimento doble|dual (?:zone|easy)|dos cestas|2 zonas|twinfry)", [
            ("pregunta", "¿Cocinas primero una cosa y luego la otra?", "¿DOS PLATOS Y UNA CESTA?"),
            ("si te pasa", "Si la guarnición siempre llega fría, mira esto.", "¿LA GUARNICIÓN LLEGA FRÍA?")]),
        (r"horno", [("pregunta", "¿Encender el horno grande para dos raciones?", "¿EL HORNO PARA DOS RACIONES?")]),
        (r"freidora|air ?fryer", [
            ("pregunta", "¿Encender el horno para cuatro croquetas?", "¿EL HORNO PARA CUATRO CROQUETAS?"),
            ("si te pasa", "Si cenas tarde porque el horno tarda, mira esto.", "¿CENAS TARDE POR EL HORNO?")]),
    ],
}
_SITIOS = {"tesla": "coche", "voltio": "coche", "brico": "brico", "recetas": "recetas"}
_usadas = []  # fórmulas de los vídeos montados en esta ejecución (aún no están en la cola)


def recientes(cola):
    """Fórmulas de los últimos vídeos de producto, para no repetirlas."""
    de_la_cola = [e["gancho"]["formula"] for e in cola if isinstance(e.get("gancho"), dict)]
    return (de_la_cola + _usadas)[-SIN_REPETIR:]


def apuntar(gancho):
    """Lo que se guarda en la cola: qué se dijo, qué se leyó y con qué fórmula."""
    _usadas.append(gancho["formula"])
    return {k: gancho[k] for k in ("formula", "hablado", "pantalla")}


def pedido(evitar=()):
    """Parte del encargo a Gemini que pide los ganchos. El JSON de respuesta lleva «ganchos»."""
    lista = "; ".join(f"{k}: {v}" for k, v in FORMULAS.items() if k not in evitar)
    return ('"ganchos": lista de 3 ganchos, cada uno con una fórmula distinta, con la forma '
            '{"formula":"nombre de la fórmula","hablado":"de 4 a 12 palabras, natural al decirlo, se entiende en 2 segundos",'
            f'"pantalla":"lo mismo en {MAX_PANTALLA} palabras como máximo, se entiende sin sonido","nota":0}}. '
            f"Fórmulas: {lista}. La nota va de 0 a 10: 2 puntos si nombra un problema cotidiano o un modelo concreto; 2 si se "
            "entiende sin contexto; 2 si no serviría para otro producto; 2 si deja una pregunta que el vídeo responde; 2 si suena "
            "natural. El gancho cuenta un fastidio que vive quien lo ve y que se arregla con el uso principal del producto («¿Tu coche "
            "es un horno cuando aparcas al sol?», «Si la guarnición siempre llega fría, mira esto.»); nada de medidas, potencias ni "
            "características, y sin saludo, precio, rebaja, marca, prisas ni opiniones")


# Una medida no engancha y el modelo la interpreta mal («planchas de 325 mm» era el largo del serrucho)
_MEDIDA = re.compile(r"\d\s*(?:mm|cm|m|mil[ií]metros|cent[ií]metros|metros|kw|w|vatios|v|voltios|ah|mah|nm|l|litros|kg|g|pulgadas)\b", re.I)


def _limpio(s):
    s = "".join(c for c in str(s).replace("\n", " ") if ord(c) < 0x2190)
    return re.sub(r"\s+", " ", s).strip(" «»\"'")


def _preguntas(s):
    """Pone la apertura «¿» que falte."""
    return "¿" + s[:1].upper() + s[1:] if s.endswith("?") and "¿" not in s else s


def valido(g, fuente):
    """El gancho listo para usar o None. `fuente`: texto de la ficha; ninguna cifra puede salir de otro sitio."""
    try:
        formula = _limpio(g["formula"]).lower()
        hablado, pantalla = _preguntas(_limpio(g["hablado"])), _preguntas(_limpio(g["pantalla"]).rstrip(".")).upper()
        nota = float(g.get("nota") or 0)
    except (KeyError, TypeError, ValueError, AttributeError):
        return None
    if formula not in FORMULAS or PROHIBIDO.search(hablado) or PROHIBIDO.search(pantalla):
        return None
    if _MEDIDA.search(hablado + " | " + pantalla):
        return None
    if not 3 <= len(hablado.split()) <= 14 or not 2 <= len(pantalla.split()) <= MAX_PANTALLA or len(pantalla) > 40:
        return None
    if not set(re.findall(r"\d+", hablado + " " + pantalla)) <= set(re.findall(r"\d+", fuente)):
        return None
    return {"formula": formula, "hablado": hablado if hablado[-1] in ".?!" else hablado + ".", "pantalla": pantalla, "nota": nota}


def elegir(propuestos, fuente, evitar=()):
    """El mejor de los que propone Gemini; una fórmula recién usada solo sale si no queda otra. None si ninguno vale."""
    buenos = [g for g in (valido(x, fuente) for x in (propuestos if isinstance(propuestos, list) else [])) if g]
    return max(buenos, key=lambda g: (g["formula"] not in evitar, g["nota"]), default=None)


def reserva(sitio, titulo, nombre, grupo="", evitar=()):
    """Gancho sin IA por tipo de producto. `grupo`: modelo o sistema concreto, si el producto es de uno."""
    clave = zlib.crc32(titulo.encode("utf-8"))
    # Manda el tipo que se nombra antes en el título: «Taladro con batería y brocas» es un taladro
    casan = [(m.start(), n, o) for n, (patron, o) in enumerate(_TIPOS[_SITIOS[sitio]]) for m in [re.search(patron, titulo[:110], re.I)] if m]
    opciones = min(casan)[2] if casan else None
    if not opciones:
        opciones = [("la pega", f"Antes de comprar {nombre}, mira esto.", "ANTES DE COMPRARLO, MIRA ESTO")]
        if grupo:
            opciones.insert(0, ("pregunta", f"¿Buscas algo para tu {grupo}?",
                                f"{'¿USAS' if sitio == 'brico' else '¿TIENES UN'} {grupo.upper()}?"))
    libres = [o for o in opciones if o[0] not in evitar] or opciones
    formula, hablado, pantalla = libres[clave % len(libres)]
    return {"formula": formula, "hablado": hablado, "pantalla": pantalla, "nota": 0}
