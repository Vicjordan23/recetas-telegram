"""Guías de olla rápida, robot de cocina y panificadora (1/1/2027). Las añade guias.py a GUIAS. No se ha probado ningún aparato."""
from guias import modelo, lista, p, seccion, tabla


def fuentes(*enlaces):
    lista_ = ", ".join(f'<a href="{u}" target="_blank" rel="nofollow noopener">{t}</a>' for t, u in enlaces)
    return seccion("Fuentes", p(f"Consultadas el 1/1/2027: {lista_}. Los datos de los aparatos son los de su ficha de Amazon.es. No los hemos probado ni tenemos relación con las marcas."))


GUIAS_APARATOS = [
{"slug": "olla-rapida-tiempos-y-recetas", "aparato": "rapida", "etiqueta": "GUÍA Y TABLA",
 "titulo": "Olla rápida: tabla de tiempos y 12 recetas", "sub": "Minutos a presión de legumbres, carnes y arroz, y cómo pasarlos a la programable",
 "extracto": "Tabla de tiempos de la olla rápida o exprés: lentejas, garbanzos, carrilleras, estofado, pulpo y arroz, con remojo, agua y paso a la programable.",
 "datos": [("🫘", "Legumbres", "15 a 25 minutos"), ("🥩", "Carnes duras", "25 a 60 minutos"), ("💧", "Llenado", "Dos tercios como mucho")],
 "cta": "Ver la tabla ↓",
 "rapida": "Cuenta los minutos desde que la olla coge presión. Lentejas, 15. Garbanzos remojados, de 20 a 25. Carrilleras de cerdo, 25. Estofado, 25. Rabo de toro, casi una hora. Con legumbres, no pases de la mitad.",
 "foto": "A rustic wooden table with bowls of Spanish lentil stew, chickpeas with spinach and beef stew, steam rising, bread and raw legumes around.",
 "cuerpo": p("La <strong>olla rápida</strong> cocina a más de 100 °C porque el vapor no puede salir. Por eso un guiso de dos horas cabe en media. También por eso hay que conocer tres cosas: cuándo empieza a contar el reloj, cuánto se puede llenar y cómo se abre.")
 + seccion("Tabla de tiempos de la olla rápida", tabla(["Alimento", "Minutos a presión", "Cómo abrirla", "Receta"], [
     ["Lentejas pardinas, sin remojo", "15", "Que baje sola", "[lentejas-en-olla-rapida|Con chorizo]"],
     ["Garbanzos remojados", "20 a 25", "Que baje sola", "[garbanzos-en-olla-rapida|Con espinacas]"],
     ["Garbanzos sin remojar", "Unos 45", "Que baje sola", "[garbanzos-en-olla-rapida|Ver consejos]"],
     ["Fabes remojadas", "15 a 20", "Que baje sola", "[fabada-en-olla-rapida|Fabada]"],
     ["Cocido, en dos tandas", "25 + 25", "Que baje sola", "[cocido-madrileno-en-olla-rapida|Cocido madrileño]"],
     ["Carrilleras de cerdo", "25", "Que baje sola", "[carrilleras-en-olla-rapida|Al vino tinto]"],
     ["Carrilleras de ternera", "45", "Que baje sola", "[carrilleras-en-olla-rapida|Al vino tinto]"],
     ["Ternera para estofar, en dados", "25", "Que baje sola", "[estofado-de-ternera-en-olla-rapida|Con patatas]"],
     ["Osobuco de 3 cm", "30", "Que baje sola", "[osobuco-en-olla-rapida|Con tomate]"],
     ["Rabo de toro", "50 a 60", "Que baje sola", "[rabo-de-toro-en-olla-rapida|Al vino]"],
     ["Codillo fresco, 1 kg", "40", "Que baje sola", "[codillo-en-olla-rapida|Con piel crujiente]"],
     ["Muslos de pollo con patatas", "15", "Que baje sola", "[pollo-en-olla-rapida|Guisado]"],
     ["Pulpo de 1 kg, congelado antes", "10", "Que baje sola", "[pulpo-en-olla-rapida|Sin agua]"],
     ["Arroz blanco", "4 a 5", "5 minutos y válvula", "[arroz-en-olla-rapida|Blanco e integral]"],
     ["Arroz integral", "15 a 18", "Que baje sola", "[arroz-en-olla-rapida|Blanco e integral]"]]),
     p("Son tiempos para la posición alta de una olla rápida de fuego, sacados de recetas publicadas que no siempre coinciden. La edad de la legumbre y el grosor de la carne cambian el resultado. Si falta punto, vuelve a cerrar 5 minutos: es fácil añadir e imposible quitar."), ancla="af-pasos")
 + seccion("¿Y en una olla programable?", p("Las eléctricas suelen trabajar con algo menos de presión que una rápida de fuego en la posición alta, así que piden algo más. Como punto de partida, suma alrededor de un 20 %: 25 minutos pasan a 30. El calentamiento, de 10 a 15 minutos, va aparte y no lo cuenta el reloj."),
     p("A cambio, baja el fuego sola, avisa y mantiene caliente. Para quien se olvida de las cosas en el fuego, esa es la ventaja de verdad."))
 + seccion("Las cinco normas de seguridad", lista(
     "<strong>Dos tercios como máximo</strong>, y la mitad con legumbres, arroz y pasta, que hacen espuma.",
     "<strong>Siempre algo de líquido.</strong> El mínimo lo dice tu manual; suele estar entre 200 y 250 ml.",
     "<strong>No fuerces la tapa.</strong> Si no gira con suavidad, dentro queda presión.",
     "<strong>Mira la válvula y la junta</strong> antes de cerrar. Una junta reseca se cambia, no se engrasa.",
     "<strong>No la uses para freír.</strong> Ni con la tapa puesta ni con aceite en vez de agua."))
 + seccion("Qué olla elegir",
     modelo("Tefal Secure 5 Neo de 6 litros: la sencilla", "B01EB5XTDY", "Tefal Secure 5 Neo", "Dos programas de cocción, uno para verduras y otro para carnes, cinco sistemas de seguridad y válida para inducción. Seis litros dan para cuatro o seis personas."),
     modelo("Tefal Secure 5 Neo de 8 litros: para muchos", "B0FR4X3S9Z", "Tefal de 8 litros", "Lo mismo con más sitio y un cestillo. Compensa si haces cocido o cocinas para congelar."),
     modelo("Aigostar programable de 6 litros: para no vigilar", "B08FT5SJ6T", "programable Aigostar", "Eléctrica, con 18 menús, tres niveles de presión y programación de hasta 24 horas, según su ficha. Ocupa más y necesita enchufe."))
 + seccion("Recetas de olla rápida", "{RECETAS}")
 + seccion("¿Rápida, lenta o freidora?", p("La rápida es para hoy y con prisa. La [olla-lenta-tiempos-y-recetas|olla lenta] hace casi los mismos platos mientras no estás. Ninguna de las dos dora: para la piel del codillo o unas patatas al lado, la freidora de aire. Si quieres presión y aire caliente en un aparato, mira las [mejores-ollas-multifuncion-con-freidora-de-aire|ollas multifunción con freidora]."))
 + fuentes(("lentejas, garbanzos y fabada, Directo al Paladar", "https://www.directoalpaladar.com/"), ("pulpo y arroz, OKDiario", "https://okdiario.com/recetas/"),
           ("jarrete en olla rápida", "https://okdiario.com/recetas/jarrete-ternera-olla-rapida-10067761"), ("recetas, Consumer", "https://www.consumer.es/alimentacion/")),
 "faq": [("¿Cuándo empiezo a contar?", "Cuando el indicador marca la posición elegida. En ese momento baja el fuego, lo justo para que no caiga."),
         ("¿Olla rápida y olla exprés son lo mismo?", "Se usan como sinónimos. La exprés antigua, con pesa que gira, trabaja con menos presión y tarda algo más que la rápida."),
         ("¿Puedo abrirla bajo el grifo?", "Solo si tu manual lo permite, y nunca con legumbres: se rompen. Con las eléctricas, jamás."),
         ("¿Por qué no coge presión?", "Poco líquido, junta mal puesta o válvula sucia. Apaga, espera, abre y revisa.")]},

{"slug": "robot-de-cocina-tiempos-y-recetas", "aparato": "robot", "etiqueta": "GUÍA Y TABLA",
 "titulo": "Recetas para Thermomix, Mambo y otros robots de cocina", "sub": "Tabla de ajustes y cómo pasar una receta de un robot a otro",
 "extracto": "12 recetas para Thermomix, Mambo y otros robots de cocina, con tabla de minutos, temperatura y velocidad y cómo adaptar una receta de un robot a otro.",
 "datos": [("🌡️", "Guisos", "100 °C, velocidad cuchara"), ("🥛", "Salsas", "85 a 100 °C, velocidad 3-4"), ("🔄", "Clave", "Giro inverso o pala")],
 "cta": "Ver la tabla ↓",
 "rapida": "Para guisos, 100 °C, giro inverso y velocidad cuchara. Para bechamel, 90 °C y velocidad 4. Para natillas, 85 °C. Si tu robot no tiene giro inverso, usa la pala de remover. Empieza a probar 5 minutos antes.",
 "foto": "A kitchen counter with a bowl of orange salmorejo, a plate of croquettes, a bowl of hummus and a pumpkin cream soup, fresh vegetables around, no appliances.",
 "cuerpo": p("Casi todas las recetas de <strong>robot de cocina</strong> están escritas para Thermomix. Si tienes un Mambo u otro modelo, no necesitas otro recetario: necesitas saber traducir tres cosas, la temperatura, la velocidad y el giro. Aquí van los ajustes de doce platos y cómo adaptarlos.")
 + seccion("Tabla de ajustes", tabla(["Plato", "Minutos", "Temperatura", "Velocidad", "Receta"], [
     ["Lentejas", "30", "100 °C", "Cuchara, giro inverso", "[lentejas-en-thermomix|Con chorizo]"],
     ["Risotto", "15", "100 °C", "Cuchara, giro inverso", "[risotto-de-setas-en-thermomix|De setas]"],
     ["Pisto", "40 en tres tandas", "120 °C, Varoma y 100 °C", "Cuchara, giro inverso", "[pisto-en-thermomix|En trozos]"],
     ["Albóndigas al vapor", "20", "Varoma", "1", "[albondigas-en-salsa-en-thermomix|En salsa]"],
     ["Crema de calabaza", "20 + 3 triturando", "100 °C", "1 y de 5 a 10", "[crema-de-calabaza-en-thermomix|Sin nata]"],
     ["Bechamel", "7", "90 °C", "4", "[bechamel-en-thermomix|Tres texturas]"],
     ["Masa de croquetas", "10", "100 °C", "4", "[croquetas-de-jamon-en-thermomix|De jamón]"],
     ["Natillas", "8", "85 °C", "3", "[natillas-en-thermomix|Caseras]"],
     ["Arroz con leche", "45 + 5", "90 °C", "1, giro inverso", "[arroz-con-leche-en-thermomix|Cremoso]"],
     ["Salmorejo", "5", "Sin calor", "10", "[salmorejo-en-thermomix|Cordobés]"],
     ["Hummus", "2", "Sin calor", "5 a 10", "[hummus-en-thermomix|Clásico]"],
     ["Masa de pizza", "3 amasando", "37 °C el agua", "Espiga", "[masa-de-pizza-en-thermomix|Para dos]"]]),
     p("Los ajustes parten de recetas publicadas para Thermomix, varias de la propia marca. En otro robot son un punto de partida, no una garantía."), ancla="af-pasos")
 + seccion("Cómo pasar una receta de Thermomix a otro robot", lista(
     "<strong>Giro inverso.</strong> Mueve sin cortar. Si no lo tienes, pon la pala de remover y la velocidad más baja.",
     "<strong>Velocidad cuchara.</strong> Es la más lenta. En otros robots, la 1 con pala.",
     "<strong>Temperatura Varoma.</strong> Es la del vapor fuerte. Usa el modo vapor, o 120 °C para evaporar salsas.",
     "<strong>Función espiga.</strong> Es amasar. Busca el modo masa y respeta el máximo de harina de tu manual.",
     "<strong>Cantidades.</strong> Mira el máximo de tu jarra. Lo que cabe en una puede rebosar en otra, sobre todo con leche."),
     p("La primera vez, quita 5 minutos al tiempo y prueba. Apunta lo que te funcionó: esa nota vale más que cualquier tabla."))
 + seccion("Lo que un robot no hace bien", lista(
     "<strong>Dorar.</strong> Carne y setas, en sartén. En el vaso se cuecen.",
     "<strong>Cantidades pequeñas.</strong> Con un puñado de garbanzos, las cuchillas giran en el aire.",
     "<strong>Crujiente.</strong> Las croquetas las forma el robot a medias; el final es de [croquetas-de-jamon-en-freidora-de-aire|freidora] o sartén."))
 + seccion("Qué robot elegir", p("Thermomix se vende a través de Vorwerk, su fabricante. En Amazon encontrarás sobre todo accesorios. Si buscas algo más barato, estos dos tienen báscula y cocinan con las mismas ideas:"),
     modelo("Cecotec Mambo 11090", "B0BJQQ78BY", "Mambo 11090", "Jarra de 3,3 litros, báscula, vaporera de dos niveles y cestillo, según su ficha. Es compacto y se maneja con pantalla táctil."),
     modelo("Cecotec Mambo Touch", "B0BGSQZW3Q", "Mambo Touch", "La misma jarra de 3,3 litros, con pantalla en color de 5 pulgadas y recetas dentro del aparato."),
     p("Comparamos más opciones en [alternativas-a-thermomix|alternativas a Thermomix]."))
 + seccion("Recetas de robot de cocina", "{RECETAS}")
 + fuentes(("recetas de Thermomix, Vorwerk", "https://www.vorwerk.com/es/es/comunidad/noticias/inspiracion-thermomix/recetas"),
           ("recetas con Thermomix, Directo al Paladar", "https://www.directoalpaladar.com/recetas-con-thermomix"),
           ("risotto de setas, Cocinero en Redes", "https://cocineroenredes.com/recetas/primeros-platos/risotto-de-setas-thermomix/"),
           ("masa de pizza, Directo al Paladar", "https://www.directoalpaladar.com/curso-de-cocina/como-hacer-masa-pizza-thermomix-receta-facil-apenas-esfuerzo")),
 "faq": [("¿Las recetas de Thermomix sirven para Mambo?", "Casi todas, con ajustes. Cambia el giro inverso por la pala, vigila el tiempo y no superes el máximo de la jarra."),
         ("¿Qué es el giro inverso?", "Las cuchillas giran al revés y empujan con el lado que no corta. Así remueve un guiso sin triturarlo."),
         ("¿Hay que poner el cubilete?", "Al triturar, siempre. Al evaporar, no: pon el cestillo encima para que no salpique."),
         ("¿Un robot sustituye a la freidora de aire?", "No. El robot guisa, tritura y amasa; la freidora tuesta. Se complementan.")]},

{"slug": "panificadora-recetas-y-tabla", "aparato": "pan", "etiqueta": "GUÍA Y TABLA",
 "titulo": "Recetas para panificadora: tabla de medidas y 12 panes", "sub": "Gramos, agua y programa de cada pan, y cómo arreglar los fallos",
 "extracto": "12 recetas para panificadora con tabla de harina, agua, levadura y programa: pan blanco, integral, sin gluten, brioche, espelta, pizza y mermelada.",
 "datos": [("🌾", "Pan mediano", "400 g de harina"), ("💧", "Agua", "280 ml en el blanco"), ("⏱️", "Programa básico", "3 a 4 horas")],
 "cta": "Ver la tabla ↓",
 "rapida": "Para un pan mediano: 400 g de harina de fuerza, 280 ml de agua, 7 g de sal y 3 g de levadura seca, en el programa básico. El integral pide 30 ml más de agua. Pesa siempre y mira la masa a los 10 minutos.",
 "foto": "Several square homemade bread loaves, white, whole wheat and rye, sliced on a wooden table with flour, oats and a jar of strawberry jam, no appliances.",
 "cuerpo": p("Una <strong>panificadora</strong> amasa, espera y hornea en la misma cubeta. Lo que no hace es pesar. Los panes que salen mal suelen tener el mismo origen: agua a ojo o harina floja. Con esta tabla y una báscula, lo demás viene solo.")
 + seccion("Tabla de medidas", tabla(["Pan", "Harina", "Líquido", "Levadura seca", "Programa", "Receta"], [
     ["Blanco", "400 g de fuerza", "280 ml", "3 g", "Básico", "[pan-blanco-en-panificadora|Ver]"],
     ["Integral", "400 g integral", "310 ml", "4 g", "Integral", "[pan-integral-en-panificadora|Ver]"],
     ["De molde", "450 g de fuerza", "290 ml, parte leche", "4 g", "Básico, tueste claro", "[pan-de-molde-en-panificadora|Ver]"],
     ["Sin gluten", "410 g de preparado", "330 ml", "7 g", "Sin gluten", "[pan-sin-gluten-en-panificadora|Ver]"],
     ["Espelta", "500 g", "320 ml", "5 g", "Espelta o básico", "[pan-de-espelta-en-panificadora|Ver]"],
     ["Centeno", "280 g de fuerza y 120 g de centeno", "270 ml", "4 g", "Básico o integral", "[pan-de-centeno-en-panificadora|Ver]"],
     ["Avena", "360 g de fuerza y 90 g de copos", "300 ml de leche", "5 g", "Básico", "[pan-de-avena-en-panificadora|Ver]"],
     ["Masa madre", "400 g y 150 g de masa madre", "230 ml", "No lleva", "Masa y solo hornear", "[pan-de-masa-madre-en-panificadora|Ver]"],
     ["Brioche", "400 g de fuerza", "270 ml con los huevos", "4 g", "Brioche o dulce", "[brioche-en-panificadora|Ver]"],
     ["Masa de pizza", "500 g de fuerza", "300 ml", "5 g", "Masa", "[masa-de-pizza-en-panificadora|Ver]"],
     ["Bizcocho", "3 medidas de yogur", "1 yogur y 3 huevos", "Química, 16 g", "Bizcocho", "[bizcocho-de-yogur-en-panificadora|Ver]"],
     ["Mermelada", "500 g de fruta", "Limón", "250 g de azúcar", "Mermelada", "[mermelada-de-fresa-en-panificadora|Ver]"]]),
     p("Medidas contrastadas con manuales y recetas publicadas, y redondeadas. Cada harina absorbe distinto: considéralas el primer intento."), ancla="af-pasos")
 + seccion("La prueba de los 10 minutos", p("Abre la tapa cuando lleve 10 minutos amasando. Es el único momento en que puedes corregir."),
     lista("<strong>Bola lisa que gira entera:</strong> perfecta, cierra.", "<strong>Charco que no despega:</strong> una cucharada de harina y espera dos minutos.", "<strong>Trozos secos o golpes:</strong> una cucharada de agua.", "<strong>Sin gluten, centeno y avena:</strong> no hacen bola. Ayuda con una espátula y no añadas harina."))
 + seccion("Por qué se hunde, no sube o sale duro", tabla(["Lo que ves", "Lo que pasó", "La próxima vez"], [
     ["Techo hundido", "Mucha agua o mucha levadura", "15 ml menos de agua"],
     ["Bajo y denso", "Poca agua, levadura vieja o harina floja", "Harina de fuerza y levadura nueva"],
     ["Corteza muy dura", "Se quedó dentro al acabar", "Sácalo en cuanto avise"],
     ["Huele a levadura", "Demasiada", "Un gramo menos"],
     ["Harina en las esquinas", "No se mezcló", "Espátula a los 5 minutos"]]))
 + seccion("Qué panificadora elegir",
     modelo("Panasonic SD-B2510: para hacer pan a menudo", "B092DHPJWV", "Panasonic SD-B2510", "21 programas, cuatro de ellos sin gluten, y masas, mermelada y compota. Tres tamaños, de unos 640 g a 1,1 kg, e inicio programado de hasta 13 horas, según su ficha."),
     modelo("Moulinex Home Bread Baguette: para barras y familias", "B00C5A14ZS", "Moulinex Home Bread", "16 programas, hasta 1,5 kg y accesorios para hornear baguettes. Es más grande."),
     p("Antes de comprar, comprueba que tenga los programas de solo masa y solo hornear. Son los que más juego dan."))
 + seccion("Recetas de panificadora", "{RECETAS}")
 + seccion("¿Panificadora o freidora de aire?", p("En la freidora también sale [pan-casero-en-freidora-de-aire|pan casero], con mejor corteza y piezas pequeñas. La panificadora gana en pan de molde y en no tocar la masa. Mucha gente junta las dos: amasa en una y hornea en la otra."))
 + fuentes(("manual de la Panasonic SD-B2510", "https://manualslib.com/manual/2240912/Panasonic-Sd-B2510.html?page=13"),
           ("pan sin gluten en panificadora, Julia y sus recetas", "https://www.juliaysusrecetas.com/2017/10/pan-de-molde-sin-gluten-en-panificadora.html"),
           ("pan de espelta, Dalicia's Recetas", "https://daliciasrecetas.es/pan-espelta-integral-panificadora/"),
           ("pan de avena, Little Sunny Kitchen", "https://littlesunnykitchen.com/bread-machine-oatmeal-bread/"),
           ("pan de centeno, Panasonic", "https://www.panasonic.com/nz/consumer/home-appliances-learn/recipes/recipe-top-page/rye-bread.html")),
 "faq": [("¿Puedo dejarla programada por la noche?", "Sí, con harina, agua, sal y levadura seca. Nunca con leche, huevo o mantequilla, que pasarían horas templados."),
         ("¿Qué levadura uso?", "Seca de panadero. Un gramo equivale a unos tres de fresca. La de repostería es otra cosa y solo vale para el bizcocho."),
         ("¿En qué orden van los ingredientes?", "En la mayoría, líquidos abajo y levadura arriba. En algunas Panasonic, al revés. Manda tu manual."),
         ("¿Cómo evito el agujero de la pala?", "Sácala después del último amasado, con las manos mojadas. Algunas máquinas avisan con un pitido.")]},
]
