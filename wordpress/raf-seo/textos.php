<?php
/**
 * Título y descripción para Google de páginas que no reciben visitas de Google (Search Console, 3 meses a 29/12/2026).
 * slug => array( título o '', descripción o '' ). Las categorías llevan «categoria:» delante.
 * No añadir aquí páginas con clics: un título nuevo puede moverlas de sitio.
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	// Categorías.
	'categoria:aperitivos-y-picoteo'   => array( 'Aperitivos en freidora de aire: recetas para picar', 'Croquetas, empanadillas, rebozados y bolitas en freidora de aire: recetas para picar con su tiempo, su temperatura y cuántas piezas caben por tanda.' ),
	'categoria:carne'                  => array( 'Carne en freidora de aire: recetas con tiempo y temperatura', 'Recetas de carne en freidora de aire: pollo, cerdo, ternera y cordero, con los minutos según el grosor y la temperatura segura del centro.' ),
	'categoria:desayunos-y-meriendas'  => array( '', 'Desayunos y meriendas en freidora de aire: tostadas, gofres, bollería, magdalenas y bizcochos, con los minutos según el molde y el grosor.' ),
	'categoria:panes-y-masas'          => array( 'Pan y masas en freidora de aire: recetas paso a paso', 'Panes, bollería y masas en freidora de aire: fermentación, tamaño que cabe en la cesta y minutos para que se hagan por dentro sin quemarse.' ),
	'categoria:pescado-y-marisco'      => array( 'Pescado y marisco en freidora de aire: recetas', 'Recetas de pescado y marisco en freidora de aire, fresco, congelado o rebozado: minutos según el grosor para que quede jugoso y no seco.' ),
	'categoria:postres'                => array( '', 'Postres en freidora de aire: bizcochos, tartas, flanes y galletas, con el molde que usa cada uno y los minutos para que cuajen en el centro.' ),
	'categoria:verduras-y-vegetariano' => array( 'Verduras en freidora de aire y recetas vegetarianas', 'Verduras en freidora de aire y platos vegetarianos: cómo cortarlas, cuánto aceite poner y los minutos para que salgan doradas y no blandas.' ),
	'categoria:olla-lenta'             => array( 'Recetas en olla lenta (Crockpot): guisos y carnes', 'Recetas para olla lenta o Crockpot: pollo, ternera, costillas y guisos, con las horas en alta y en baja y cómo dorarlos al final.' ),
	'categoria:ninja-creami'           => array( 'Recetas para Ninja Creami: helados caseros', 'Helados y sorbetes para la Ninja Creami: ingredientes, horas de congelado, programa que usar y qué hacer si la mezcla sale en polvo.' ),
	'categoria:guias'                  => array( 'Guías de freidora de aire: elegir, usar y limpiar', 'Guías de freidora de aire: qué modelo elegir, cómo limpiarla, qué no meter, tiempos y temperaturas, accesorios y comparativas de compra.' ),
	'categoria:reviews'                => array( 'Análisis de freidoras de aire, marca a marca', 'Análisis de freidoras de aire de Cosori, Cecotec, Philips, Ninja, Xiaomi, Taurus y más: qué dice su ficha, para quién es cada una y sus pegas.' ),

	// Herramientas y listas: el nombre de la web no dejaba ver el título entero.
	'que-cocino-con-lo-que-tengo'               => array( '¿Qué cocino con lo que tengo? Recetas de freidora de aire', '' ),
	'todo-listo-a-la-vez-freidora-de-aire'      => array( 'Planificador de freidora de aire: todo listo a la vez', '' ),
	'recetas-altas-en-proteina-en-freidora-de-aire' => array( 'Recetas altas en proteína en freidora de aire', '' ),
	'recetas-con-pocos-hidratos-en-freidora-de-aire' => array( 'Recetas con pocos hidratos en freidora de aire', '' ),
	'comparador-freidoras-de-aire'              => array( 'Comparador de freidoras de aire: dos o tres cara a cara', '' ),

	// Guías y análisis con el título cortado en Google.
	'accesorios-freidora-de-aire-xiaomi'        => array( 'Accesorios para freidora de aire Xiaomi, modelo a modelo', '' ),
	'batch-cooking-freidora-de-aire'            => array( 'Batch cooking con freidora de aire para toda la semana', '' ),
	'botti-maxifry-8l-review'                   => array( 'Botti MaxiFry 8 L: análisis y diferencias con la BestFry', '' ),
	'create-air-fryer-studio-easy-4-5l-review'  => array( 'Create Air Fryer Studio Easy 4,5 L: análisis', '' ),
	'evvo-tasty-fryer-view-6-5l-review'         => array( 'EVVO Tasty Fryer View 6,5 L con ventana: análisis', '' ),
	'freidora-de-aire-flama-opiniones'          => array( 'Freidoras de aire Flama: opiniones y cuál elegir', '' ),
	'freidora-de-aire-koenic-opiniones'         => array( 'Freidora de aire Koenic (MediaMarkt): opiniones', '' ),
	'freidora-de-aire-orbegozo-opiniones'       => array( 'Freidoras de aire Orbegozo: opiniones y modelos', '' ),
	'freidora-de-aire-segunda-vivienda'         => array( 'Freidora de aire para segunda vivienda o vacaciones', '' ),
	'orbegozo-fdz-1500-cristal-review'          => array( 'Orbegozo FDZ 1500 de cristal, 4 + 2 L: análisis', '' ),
	'pyrex-o-lekue-recipiente-vidrio-freidora-de-aire-cual-elegir' => array( 'Pyrex o Lékué: qué vidrio elegir para tu freidora', '' ),
	'termometro-de-cocina-para-freidora-de-aire' => array( 'Termómetro para freidora de aire: temperaturas seguras', '' ),
	'ufesa-flamingo-duo-11-5l-review'           => array( 'Ufesa Flamingo Duo 11,5 L vertical: análisis', '' ),
	'ufesa-swan-elegance-7-5l-review'           => array( 'Ufesa Swan Elegance 7,5 L con app: análisis', '' ),

	// Recetas con la descripción cortada en Google.
	'cardo-con-almendras-en-freidora-de-aire'   => array( '', 'Cardo con almendras en freidora de aire: cocido primero y gratinado 10-12 minutos a 190 °C con salsa de almendras, sin encender el horno.' ),
	'champinones-al-ajillo-en-freidora-de-aire' => array( '', 'Champiñones al ajillo en freidora de aire: 400 g asados a 195 °C en una sola capa, con el ajo y el perejil en los últimos 2 minutos.' ),
	'chicharrones-en-freidora-de-aire'          => array( '', 'Chicharrones en freidora de aire: hervido previo de 10-12 minutos, bien secos y dorados a 200 °C durante 14 minutos para una piel crujiente.' ),
	'croquetas-de-bacalao-en-freidora-de-aire'  => array( '', 'Croquetas de bacalao en freidora de aire: bechamel con bacalao desalado, 4 horas de frío y 8-10 minutos a 200 °C con vuelta a mitad.' ),
	'habas-congeladas-en-freidora-de-aire'      => array( '', 'Habas congeladas en freidora de aire: sofrito de cebolla y ajo, jamón y las habas directas del congelador a 180 °C durante 15-20 minutos.' ),
	'higado-de-ternera-y-pollo-en-freidora-de-aire' => array( '', 'Hígado en freidora de aire a 180 °C: el de ternera, encebollado y 6 minutos; los higadillos de pollo, encebollados o empanados hasta 74 °C.' ),
	'mejillones-tigre-en-freidora-de-aire'      => array( '', 'Mejillones tigre en freidora de aire: bechamel con gambas y mejillón, gratinados 8-10 minutos a 190 °C hasta dorar, sin freír.' ),
	'roscon-de-reyes-relleno-de-nata-en-freidora-de-aire' => array( '', 'Roscón de Reyes relleno de nata en freidora de aire: masa de brioche al azahar, 18-22 minutos a 160 °C, y cómo rellenarlo sin que se baje.' ),
	'varitas-de-merluza-en-freidora-de-aire'    => array( '', 'Varitas de merluza en freidora de aire: directas del congelador, 8-10 minutos a 200 °C en una sola capa y con vuelta a mitad.' ),
	'freidora-de-aire-cuisinart-opiniones'      => array( '', 'Opiniones de las freidoras de aire Cuisinart: ClearView de cristal, la doble de 10,4 litros y la Tri Zone con horno. Diferencias y pegas.' ),
);
