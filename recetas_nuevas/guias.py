"""Guías de la sección de olla lenta y Ninja Creami. Las publica publicar.py junto a las recetas, con su portada hecha con IA.

[slug|texto] es un enlace interno; {RECETAS} se cambia por las tarjetas de las recetas de ese aparato. Sin precios: cambian cada día.
Datos de los aparatos: fichas de Amazon.es y tiendas, 25/12/2026. No se ha probado ninguno.
"""
from articulos_auto import TAG

B, R = "background:#fff!important", "background:#fbf1f0!important"


def tabla(cabeza, filas):
    th = "".join(f'<th style="background:#7c1d14!important;color:#fff!important">{c}</th>' for c in cabeza)
    tr = "".join("<tr>" + "".join(f'<td style="{R if i % 2 else B}">{c}</td>' for c in f) + "</tr>" for i, f in enumerate(filas))
    return f'<div class="raf-table-wrap"><table class="af-specs-table"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def seccion(titulo, *trozos, ancla=""):
    return f'<section class="raf-section"{ancla and f" id={chr(34)}{ancla}{chr(34)}"}><h2>{titulo}</h2>{"".join(trozos)}</section>\n'


def p(*textos):
    return "".join(f"<p>{t}</p>" for t in textos)


def lista(*puntos):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in puntos) + "</ul>"


def modelo(nombre, asin, corto, texto):
    return (f'<h3>{nombre}</h3><p>{texto}</p><p class="raf-btn-wrap"><a class="raf-main-cta" href="https://www.amazon.es/dp/{asin}?tag={TAG}" '
            f'rel="nofollow sponsored noopener" target="_blank">Ver la {corto} en Amazon</a></p>')


def fuentes(*enlaces):
    lista_ = ", ".join(f'<a href="{u}" target="_blank" rel="nofollow noopener">{t}</a>' for t, u in enlaces)
    return seccion("Fuentes", p(f"Consultadas el 25/12/2026: {lista_}. No hemos probado estos aparatos ni tenemos relación con las marcas."))


GUIAS = [
{"slug": "olla-lenta-tiempos-y-recetas", "aparato": "olla", "etiqueta": "GUÍA Y TABLA",
 "titulo": "Olla lenta: tabla de tiempos y recetas para tu Crockpot", "sub": "Cuántas horas en alta y en baja, y los fallos que la estropean",
 "extracto": "Tabla de tiempos de la olla lenta o Crockpot en alta y en baja: carnes, legumbres y pollo, cuánta agua poner, qué no se debe meter y 24 recetas.",
 "datos": [("🐢", "En baja", "6 a 9 horas"), ("⚡", "En alta", "Más o menos la mitad"), ("💧", "Líquido", "Mucho menos que en cazuela")],
 "cta": "Ver la tabla ↓",
 "rapida": "Las carnes duras van de 6 a 9 horas en baja. En alta, cuenta con la mitad. Pon poco líquido, porque no se evapora, no abras la tapa y hierve antes las alubias secas.",
 "foto": "A black oval slow cooker with glass lid on a kitchen counter, steaming beef stew visible inside, carrots, onions and herbs beside.",
 "cuerpo": p("Una <strong>olla lenta</strong>, o Crockpot por la marca más conocida, es una cazuela de cerámica con una resistencia suave alrededor. Calienta poco y durante muchas horas. No fríe, no tuesta y no reduce salsas: ablanda. Con esa idea se entiende qué recetas le van bien.")
 + seccion("Tabla de tiempos de la olla lenta", tabla(["Alimento", "En baja", "En alta", "Receta"], [
     ["Carrilleras de cerdo, 1 kg", "7 h", "4 h*", "[carrilleras-en-olla-lenta|Al vino tinto]"],
     ["Rabo de toro, 1,5 kg", "8 h", "5 h*", "[rabo-de-toro-en-olla-lenta|A la cordobesa]"],
     ["Aguja o paletilla de cerdo, 1,5 kg", "9 h", "5-6 h*", "[pulled-pork-en-olla-lenta|Pulled pork]"],
     ["Costillar de cerdo", "8 h", "4 h", "[costillas-en-olla-lenta|A la barbacoa]"],
     ["Ternera para estofar, 800 g", "6 h", "4 h", "[estofado-de-ternera-en-olla-lenta|Con patatas]"],
     ["Muslos de pollo con patatas", "6 h", "4 h", "[pollo-con-patatas-en-olla-lenta|Con limón]"],
     ["Lentejas remojadas", "7 h", "3 h y media*", "[lentejas-en-olla-lenta|Con chorizo]"],
     ["Fabes, ya hervidas 10 min", "7 h", "4 h*", "[fabada-en-olla-lenta|Fabada]"],
     ["Garbanzos remojados", "Mejor no", "8 h", "[cocido-madrileno-en-olla-lenta|Cocido]"],
     ["Alubias blancas, ya hervidas 10 min", "8 h", "4 h", "[alubias-blancas-en-olla-lenta|Con chorizo]"],
     ["Garbanzos remojados, con verduras", "Mejor no", "8 h", "[garbanzos-en-olla-lenta|Con espinacas]"],
     ["Osobuco de 3 cm", "7 h", "4 h*", "[osobuco-en-olla-lenta|Con verduras]"],
     ["Redondo de ternera, 1,2 kg", "6 h", "Mejor no", "[redondo-de-ternera-en-olla-lenta|En salsa]"],
     ["Albóndigas", "6 h*", "3 h", "[albondigas-en-olla-lenta|En tomate]"],
     ["Lomo de cerdo entero", "3 a 5 h", "Mejor no", "[lomo-de-cerdo-en-olla-lenta|A la naranja]"],
     ["Brisket o pecho de ternera, 1,5 kg", "8 a 10 h", "Mejor no", "[brisket-en-olla-lenta|Con barbacoa]"],
     ["Pollo entero", "5 a 6 h", "3 a 4 h", "[pollo-entero-en-olla-lenta|Sin agua]"],
     ["Ternera o cordero para desmenuzar", "8 h", "4 a 5 h*", "[barbacoa-en-olla-lenta|Barbacoa mexicana]"],
     ["Salsa boloñesa", "8 h", "4 h", "[bolonesa-en-olla-lenta|Boloñesa]"],
     ["Caldo de huesos", "12 a 18 h", "Mejor no", "[caldo-de-huesos-en-olla-lenta|Caldo]"],
     ["Pulpo de 1,3 kg, congelado antes", "Mejor no", "3 h", "[pulpo-en-olla-lenta|Sin agua]"],
     ["Pisto", "Mejor no", "3 h", "[pisto-en-olla-lenta|Pisto]"],
     ["Alcachofas en aceite", "Mejor no", "2 h", "[alcachofas-confitadas-en-olla-lenta|Confitadas]"],
     ["Arroz con leche", "Mejor no", "3 a 4 h", "[arroz-con-leche-en-olla-lenta|Con canela]"]]),
     p("Los tiempos con asterisco son una equivalencia orientativa, sin receta publicada que los confirme: empieza a mirar media hora antes. El resto sale de recetas de olla lenta publicadas. Cada olla calienta distinto; la primera vez, apunta lo que tarda la tuya."), ancla="af-pasos")
 + seccion("¿Alta o baja?", p("Las dos acaban con la comida muy caliente. Lo que cambia es lo que tardan en llegar. <strong>Baja</strong> es para carnes con colágeno y para dejarla sola todo el día. <strong>Alta</strong> es para garbanzos, para el pollo y para cuando vas justo de tiempo."),
     p("La tercera posición, <strong>mantener caliente</strong> (WARM), no cocina. Sirve para que el guiso espere a que llegues."))
 + seccion("Cinco cosas que la estropean", lista(
     "<strong>Demasiado líquido.</strong> El vapor vuelve a caer dentro. Pon un tercio menos que en cazuela.",
     "<strong>Abrir la tapa.</strong> Cada vez alargas la cocción alrededor de media hora.",
     "<strong>Carne magra.</strong> Lomo, solomillo y pechuga se secan. Busca morcillo, aguja, carrillera, muslo.",
     "<strong>La verdura dura arriba.</strong> Patata y zanahoria van en el fondo, pegadas al calor.",
     "<strong>Llenarla hasta arriba.</strong> Entre la mitad y dos tercios es donde trabaja bien."))
 + seccion("Lo que no debes meter tal cual", lista(
     "<strong>Alubias secas crudas</strong>, sobre todo las rojas. Tienen una sustancia que solo se elimina hirviendo, y la olla lenta puede no llegar. Remójalas, hiérvelas 10 minutos a borbotones y tira esa agua. Las de bote ya están cocidas.",
     "<strong>Carne o pollo congelados.</strong> Pasan demasiadas horas templados. Descongélalos antes en la nevera.",
     "<strong>Sobras frías para recalentar.</strong> Caliéntalas en cazuela o microondas; la olla lenta tarda demasiado."))
 + seccion("Recetas de olla lenta", "{RECETAS}")
 + seccion("¿Olla lenta o freidora de aire?", p("Se llevan bien, porque hacen lo contrario. La olla ablanda y la freidora tuesta. Las [costillas-en-olla-lenta|costillas] y el [pulled-pork-en-olla-lenta|pulled pork] ganan mucho con cinco minutos de freidora al final. Si buscas un solo aparato para las dos cosas, mira las [mejores-ollas-multifuncion-con-freidora-de-aire|ollas multifunción con freidora de aire]. Y si aún no tienes olla, aquí está [mejor-olla-lenta|cuál comprar según los que sois]."))
 + fuentes(("recetas de olla lenta de Directo al Paladar", "https://www.directoalpaladar.com/recetario/14-mejores-recetas-crock-pot-nuestros-expertos"),
           ("cocido en Crockpot, Crockpotting", "https://www.crockpotting.es/p/cocido-madrileno"),
           ("seguridad en ollas lentas, USDA", "https://webarchive.library.unt.edu/web/20090123104017/http:/www.fsis.usda.gov/PDF/Spanish_Slow_Cookers.pdf"),
           ("alubias y olla lenta, Universidad de Illinois", "https://extension.illinois.edu/blogs/live-well-eat-well/2024-02-29-kidney-beans-and-slow-cookers")),
 "faq": [("¿Se puede dejar la olla lenta encendida sin estar en casa?", "Está pensada para eso. Ponla sobre una superficie firme, lejos de la pared y del borde, y no la llenes de más. Sigue siempre lo que diga tu manual."),
         ("¿Cuánta luz gasta?", "Poca. Una de 4,7 litros anuncia unos 220 W: en 8 horas serían como mucho unos 1,8 kWh, y suele ser menos porque no trabaja siempre a tope."),
         ("¿Crockpot y olla lenta es lo mismo?", "Sí. Crockpot es una marca que se ha quedado como nombre del aparato."),
         ("¿Puedo adaptar una receta de cazuela?", "Sí. Un guiso de una hora y media o dos suele quedar en 6 a 8 horas en baja. Quita un tercio del líquido y pon la verdura abajo.")]},

{"slug": "mejor-olla-lenta", "aparato": "olla", "etiqueta": "GUÍA DE COMPRA",
 "titulo": "Mejor olla lenta: 6 modelos según los que sois en casa", "sub": "De 2 a 7,5 litros, y cuándo compensa pagar la programable",
 "extracto": "Qué olla lenta comprar según los que sois: 6 modelos de Crockpot, Swan, Jata y Russell Hobbs de 2 a 7,5 litros, comparados con los datos de su ficha.",
 "datos": [("👤", "Para 1 o 2", "2 a 3,5 litros"), ("👨‍👩‍👧", "Para 4", "4,7 litros"), ("🎉", "Para 8 o más", "6,5 a 7,5 litros")],
 "cta": "Ver los modelos ↓",
 "rapida": "Para cuatro, la Crockpot de 4,7 litros programable (SCCPRC507B): al acabar pasa sola a mantener caliente. Para dos, una de 3,5. Si odias manchar la sartén, la Sizzle & Stew, que se puede poner al fuego.",
 "foto": "Three low oval slow cookers with clear glass lids, small, medium and large, black, cream and silver, on a bright kitchen counter, no brand logos.",
 "cuerpo": p("En una <strong>olla lenta</strong> hay menos que comparar de lo que parece: todas tienen baja, alta y mantener caliente. Lo que cambia de verdad es el tamaño, si lleva reloj y si la cubeta se puede poner al fuego.")
 + seccion("Los 6 modelos, comparados", tabla(["Modelo", "Litros", "Con reloj", "Lo que la distingue", "Para"], [
     ["Russell Hobbs Compact Home", "2", "No", "La más pequeña, 145 W", "1 o 2"],
     ["Jata JEOL2135", "3,5", "No", "Cubeta ovalada de terracota, apta para horno", "2 o 3"],
     ["Swan Retro 3,5 L", "3,5", "No", "Cerámica antiadherente, 200 W", "2 o 3"],
     ["Crockpot SCCPRC507B", "4,7", "Sí, 30 min a 20 h", "La más equilibrada", "4 o 5"],
     ["Crock-Pot Sizzle & Stew", "6,5", "Sí, 30 min a 20 h", "La cubeta va a gas, vitro e inducción", "6 a 8"],
     ["Crockpot CSC063X", "7,5", "Sí, 30 min a 20 h", "La más grande", "8 a 10"]]),
     p("Datos de las fichas de Amazon.es. Las personas son las que anuncia la marca; si quieres que sobre para otro día, sube un tamaño."), ancla="af-pasos")
 + seccion("Cuál elegir",
     modelo("Crockpot SCCPRC507B: para una familia de cuatro", "B007XEJ4G2", "Crockpot de 4,7 litros", "Pones las horas y, al acabar, pasa sola a mantener caliente. La cubeta y la tapa van al lavavajillas y la cubeta también al horno. Es la que recomendamos si dudas."),
     modelo("Crock-Pot Sizzle & Stew: para no manchar sartén", "B0C77PMQG4", "Sizzle & Stew de 6,5 litros", "Su cubeta se puede poner en gas, vitrocerámica o inducción. Doras la carne en ella y la pasas a la base. Con las de cerámica necesitas una sartén aparte."),
     modelo("Crockpot CSC063X: para muchos o para congelar", "B082BG5229", "Crockpot de 7,5 litros", "Cabe un cocido completo. A cambio ocupa bastante y con poca comida cocina peor, porque necesita ir medio llena."),
     modelo("Swan Retro de 3,5 litros: para dos", "B0BN94D5GD", "Swan de 3,5 litros", "Cerámica antiadherente y botón sencillo. No tiene temporizador: hay que estar para apagarla o ponerle un enchufe programable, si el manual lo permite."),
     modelo("Jata JEOL2135: para piezas enteras en pequeño", "B09JPJ3L76", "Jata JEOL2135", "La forma ovalada deja meter un costillar corto o un pollo pequeño. También es manual, sin temporizador."),
     modelo("Russell Hobbs Compact Home: para uno", "B07NFHNGYL", "Russell Hobbs de 2 litros", "Dos raciones de lentejas y ocupa como un cazo. Para carnes con hueso se queda corta."))
 + seccion("¿Manual o programable?", p("Si la vas a usar mientras trabajas, programable. Con una manual, 7 horas de receta y 10 fuera de casa acaban en 10 horas de cocción. Las carrilleras lo aguantan; un pollo con patatas, no."))
 + seccion("Qué tamaño necesitas", lista("<strong>2 a 3,5 litros:</strong> dos personas, o tres sin sobras.", "<strong>4,7 litros:</strong> cuatro personas. El tamaño más cómodo.", "<strong>6,5 litros o más:</strong> seis en adelante, cocido, o cocinar para congelar."), p("Todas trabajan mejor entre la mitad y dos tercios de su capacidad. Comprarla enorme por si acaso suele ser un error."))
 + seccion("Antes de estrenarla", p("Empieza por la [olla-lenta-tiempos-y-recetas|tabla de tiempos], que explica cuánta agua poner. Para la primera receta, las [lentejas-en-olla-lenta|lentejas] o el [estofado-de-ternera-en-olla-lenta|estofado de ternera] son difíciles de estropear. Si quieres guisar y freír con un solo aparato, están las [mejores-ollas-multifuncion-con-freidora-de-aire|ollas multifunción con freidora de aire]."))
 + fuentes(("ficha de la Crockpot SCCPRC507B, 220 W", "https://www.powerplanetonline.com/es/olla-coccion-lenta-crock-pot-sccprc507b-negro"),
           ("consejos de uso, USDA", "https://webarchive.library.unt.edu/web/20090123104017/http:/www.fsis.usda.gov/PDF/Spanish_Slow_Cookers.pdf")),
 "faq": [("¿Merece la pena una olla lenta si ya tengo olla rápida?", "Hacen platos parecidos de forma opuesta. La rápida gana en tiempo. La lenta, en no estar delante y en carnes que no se deshilachan."),
         ("¿Se puede meter la cubeta de cerámica en la vitro?", "No, salvo que su ficha lo diga. La de Sizzle & Stew sí se puede; las de cerámica normales se rompen."),
         ("¿Sirve cualquier olla lenta para el horno?", "La cubeta de varias Crockpot y la de la Jata, sí, según su ficha. La tapa de cristal, mejor fuera."),
         ("¿Es buena marca Crockpot?", "Es la marca que da nombre al aparato y la que tiene más tamaños programables entre los que hemos comparado. Swan, Jata y Russell Hobbs cocinan igual, con menos opciones.")]},

{"slug": "ninja-creami-como-funciona-y-recetas", "aparato": "creami", "etiqueta": "GUÍA Y RECETAS",
 "titulo": "Ninja Creami: cómo funciona, recetas y si sale en polvo", "sub": "Qué programa usar, cuánto congelar y cómo arreglar un helado seco",
 "extracto": "Cómo se usa la Ninja Creami: 24 horas de congelador, qué programa va con cada base, por qué el helado sale en polvo, cómo arreglarlo y 6 recetas.",
 "datos": [("❄️", "Congelar", "24 horas"), ("⏱️", "Procesar", "Unos minutos"), ("🔁", "Si sale en polvo", "Re-Spin")],
 "cta": "Ver los pasos ↓",
 "rapida": "Llenas la tarrina, la congelas 24 horas en plano y la máquina ralla ese bloque hasta hacerlo cremoso. Si sale en polvo, pulsa Re-Spin. Si sigue seco, una cucharada de leche y otra vez.",
 "foto": "Three clear plastic pint tubs of vanilla, strawberry and chocolate ice cream in a row on a bright kitchen counter, a metal ice cream scoop beside.",
 "cuerpo": p("La <strong>Ninja Creami</strong> no es una heladera corriente. No enfría nada. Congelas tú la mezcla en su tarrina y ella la raspa a mucha velocidad con una cuchilla que baja. Por eso puede sacar textura de helado de un simple batido, y por eso hay que pensar en el postre el día antes.")
 + seccion("Cómo se usa, paso a paso", "<ol>" + "".join(f"<li>{x}</li>" for x in (
     "<strong>Mezcla la base</strong> y viértela en la tarrina sin pasar la línea MAX FILL.",
     "<strong>Congela 24 horas</strong>, con la tarrina recta. Si la superficie queda inclinada o con un pico, derrítela y vuelve a congelar.",
     "<strong>Quita la tapa</strong>, pon la tarrina en su vaso y encájala en la máquina.",
     "<strong>Elige el programa</strong> según la base, no según el sabor.",
     "<strong>Mira la textura.</strong> Si está en polvo, Re-Spin.",
     "<strong>Añade los extras al final</strong>, en un hueco de unos 4 cm en el centro, con su programa.")) + "</ol>", ancla="af-pasos")
 + seccion("Qué programa va con cada base", tabla(["Programa", "Para qué", "Ejemplo"], [
     ["Ice Cream", "Bases con nata y azúcar", "[helado-de-vainilla-ninja-creami|Vainilla], [helado-de-chocolate-ninja-creami|chocolate]"],
     ["Lite Ice Cream", "Poca grasa o poco azúcar", "[helado-proteico-ninja-creami|Helado proteico]"],
     ["Gelato", "Cremas cocidas con huevo", "Estilo italiano"],
     ["Sorbet", "Fruta y agua, sin leche", "[sorbete-de-limon-ninja-creami|Limón]"],
     ["Smoothie Bowl", "Fruta con yogur, para comer con cuchara", "Frutos rojos y yogur"],
     ["Milkshake", "Helado ya hecho con leche", "Batido espeso"],
     ["Mix-In (extras)", "Repartir trozos sin molerlos", "Galleta, pistacho, chocolate"]]),
     p("Los nombres cambian algo entre modelos. En la original aparece también como Light Ice Cream."))
 + seccion("Mi helado sale en polvo: qué hago", p("Es la duda más repetida y casi nunca es una avería. Pasa cuando la base está muy fría o lleva poca grasa y poco azúcar."), lista(
     "Pulsa <strong>Re-Spin</strong> sin añadir nada.",
     "Si sigue seco, haz un hueco, echa <strong>una cucharada de leche</strong> y repite.",
     "La próxima vez, deja la tarrina 5 o 10 minutos fuera antes de procesar.",
     "No uses Re-Spin con los extras ya puestos: los tritura."))
 + seccion("Por qué los helados sin azúcar salen duros", p("El azúcar no solo endulza: evita que el agua se congele en bloque. La grasa hace algo parecido. Si quitas las dos cosas, queda hielo. Un poco de queso crema, yogur griego o una punta de goma xantana ayudan, pero no hacen milagros."))
 + seccion("Recetas para Ninja Creami", "{RECETAS}", p("Las cantidades son para la tarrina original, de unos 470 ml. Para la Deluxe, de unos 700 ml, multiplica por 1,5. En las dos manda la línea MAX FILL."))
 + seccion("¿Todavía no la tienes?", p("Antes de comprarla, lee [ninja-creami-opiniones|las pegas que más se repiten y qué modelo elegir]: el ruido y las 24 horas de espera no son para todo el mundo."))
 + fuentes(("recetario de la Ninja Creami NC300EU, en español", "https://cdn.shopify.com/s/files/1/0191/9978/files/GUIA_DE_RECETAS_HELADERA_NINJA_NC300EU.pdf"),
           ("prueba de la Deluxe, Tech Advisor", "https://www.techadvisor.com/article/2860198/ninja-creami-deluxe-ice-cream-maker-review.html")),
 "faq": [("¿Se puede usar sin congelar 24 horas?", "No para helado. Puedes hacer un batido con helado ya comprado y leche, que no necesita espera."),
         ("¿Puedo meter fruta congelada suelta?", "No. Machácala o tritúrala, congélala en bloque dentro de la tarrina y entonces procésala. Suelta puede dañar la máquina."),
         ("¿Cuánto aguanta el helado hecho?", "Dos semanas en el congelador con buen sabor, según el recetario de Ninja. Si se endurece, se vuelve a procesar."),
         ("¿Va al lavavajillas?", "Las tarrinas, las tapas y la pala, sí, según la marca. La tapa del vaso tiene huecos: acláralos a mano enseguida.")]},

{"slug": "ninja-creami-opiniones", "aparato": "creami", "etiqueta": "OPINIONES",
 "titulo": "Ninja Creami: opiniones, pegas y qué modelo comprar", "sub": "Lo que gusta, lo que cansa y para quién no es",
 "extracto": "Opiniones de la Ninja Creami: ruido, 24 horas de espera, limpieza y textura, y qué cambia entre la original, la Deluxe y la Swirl antes de comprarla.",
 "datos": [("👍", "Lo mejor", "La textura"), ("👎", "Lo peor", "Ruido y espera"), ("🍦", "Modelos", "Original, Deluxe y Swirl")],
 "cta": "Ver los modelos ↓",
 "rapida": "Compensa si vas a hacer helado cada semana, sobre todo proteico o sin lactosa. No compensa si quieres helado hoy, si te molesta el ruido o si solo la usarás en agosto. Para empezar, la original.",
 "foto": "A white bowl with two scoops of creamy vanilla ice cream and a spoon, beside a clear plastic pint tub of ice cream, bright kitchen counter.",
 "cuerpo": p("La <strong>Ninja Creami</strong> tiene muy buenas opiniones y también quejas que se repiten mucho. Hemos leído pruebas de medios y resúmenes de compradores, sobre todo en inglés, para contarte las dos partes. No la hemos probado.")
 + seccion("Lo que más gusta", lista("<strong>La textura</strong>, cuando la base está equilibrada. Es el motivo por el que se recomienda.", "<strong>Controlas lo que lleva:</strong> helados sin lactosa, con proteína o con menos azúcar.", "<strong>Es fácil:</strong> mezclar, congelar y pulsar un botón."))
 + seccion("Las quejas que se repiten", lista(
     "<strong>Hace mucho ruido.</strong> Se compara con una batidora de vaso, durante unos 2 a 5 minutos. No hemos encontrado una medición fiable en decibelios.",
     "<strong>Hay que esperar 24 horas.</strong> Para tener dos sabores a la vez necesitas más tarrinas y sitio en el congelador.",
     "<strong>A menudo sale seco a la primera.</strong> Se arregla con Re-Spin, pero hay que contar con ello.",
     "<strong>La limpieza de la tapa.</strong> Tiene huecos donde se queda mezcla. Hay que desmontar la pala y aclararla en el momento."), p("Si ya la tienes y te sale en polvo, aquí está [ninja-creami-como-funciona-y-recetas|cómo arreglarlo]."))
 + seccion("Original, Deluxe o Swirl", tabla(["Modelo", "Tarrina", "Modos", "Lo que añade"], [
     ["Original (NC300 y NC302)", "Unos 470 ml en la NC300", "7", "Lo básico: helado, gelato, sorbete, batidos y extras"],
     ["Deluxe (NC501 y NC502)", "Unos 700 ml", "10", "Yogur helado, granizados y dos sabores en una tarrina"],
     ["Scoop &amp; Swirl (NC701)", "480 ml", "13", "Sirve helado suave, como el de máquina"]]),
     p("Las tarrinas no se intercambian entre familias. La ficha de la NC302 anuncia 1,4 litros entre sus dos tarrinas: mira la capacidad de las tuyas antes de comprar repuestos."), ancla="af-pasos")
 + seccion("Qué modelo comprar",
     modelo("Ninja CREAMi original: para empezar", "B0G26N7D9N", "Ninja CREAMi", "Siete programas y dos tarrinas. Hace todas nuestras [ninja-creami-como-funciona-y-recetas|recetas]. Es la que tiene más sentido para una o dos personas."),
     modelo("Ninja CREAMi Scoop &amp; Swirl: si quieres helado suave", "B0FBM9HW7X", "Scoop &amp; Swirl", "Añade un dispensador para servirlo en cucurucho. Es más grande, tiene más piezas que lavar y cuesta bastante más."),
     p("La <strong>Deluxe</strong> es la que interesa a familias, por la tarrina grande. El día que lo miramos no salía vendida en Amazon.es entre los resultados; comprueba el modelo exacto, NC501 o NC502, si la ves en otra tienda."))
 + seccion("Para quién no es", lista("Quien quiere helado sin planearlo el día antes.", "Pisos con paredes finas y horarios de noche.", "Quien ya tiene el congelador lleno.", "Quien busca una heladera grande: aquí salen dos o tres raciones por tarrina."))
 + seccion("Accesorio que sí compensa", p("Más tarrinas. Con las dos que trae se acaba el margen enseguida. Este juego de cuatro es de otra marca y, según su ficha, vale para la NC300 y la NC301, no para la Deluxe ni la Swirl:"),
     f'<p class="raf-btn-wrap"><a class="raf-main-cta" href="https://www.amazon.es/dp/B0H5VZTR9D?tag={TAG}" rel="nofollow sponsored noopener" target="_blank">Ver las 4 tarrinas en Amazon</a></p>')
 + fuentes(("prueba de la Deluxe, Tech Advisor", "https://www.techadvisor.com/article/2860198/ninja-creami-deluxe-ice-cream-maker-review.html"),
           ("prueba de la Deluxe, Yahoo", "https://www.yahoo.com/lifestyle/reviewed-ninja-creami-deluxe-see-145302283.html"),
           ("quejas habituales, Tasting Table", "https://www.tastingtable.com/2270450/common-customer-complaints-ninja-creami/")),
 "faq": [("¿Merece la pena la Ninja Creami?", "Si haces helado a menudo o buscas versiones con proteína o sin lactosa, sí. Para cuatro tarrinas al año, no."),
         ("¿Qué diferencia hay entre la original y la Deluxe?", "La Deluxe tiene tarrina un 50 % mayor y 10 programas en vez de 7. La textura del helado es la misma idea."),
         ("¿Hace mucho ruido?", "Sí. Quien la prueba la compara con una batidora de vaso. Dura pocos minutos."),
         ("¿Sirve para hacer granizado?", "La Deluxe tiene programa para granizados. En la original, lo más parecido es el sorbete.")]},
]

from guias_aparatos import GUIAS_APARATOS  # noqa: E402  (usa las funciones de arriba)

GUIAS += GUIAS_APARATOS
