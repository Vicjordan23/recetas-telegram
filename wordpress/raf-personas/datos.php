<?php
/**
 * Menús, compra y recetas de cada grupo.
 * Plato: [slug sin «-en-freidora-de-aire», minutos, raciones que se cocinan, nota]. Un texto suelto es un plato que ya está hecho.
 * Las cantidades de la compra salen de las recetas, ajustadas a las raciones que indica cada plato.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	'estudiantes' => array(
		'pagina' => 'recetas-freidora-de-aire-para-estudiantes',
		'icono'  => '🎓',
		'nombre' => 'Estudiantes',
		'corto'  => 'Barato, rápido y con táper para la uni',
		'para'   => 'Para una persona. Los platos que dejan táper se cocinan para 2 raciones.',
		'menu'   => array(
			array( array( 'pasta-con-tomates-cherry-y-feta', 20, 2, 'Guarda la mitad en un táper' ), array( 'quesadillas-de-pollo', 8, 1 ) ),
			array( 'Táper de pasta del lunes', array( 'pollo-y-patatas-en-freidora-de-aire-todo-en-una-tanda', 25, 2, 'Guarda la mitad en un táper' ) ),
			array( 'Táper de pollo con patatas del martes', array( 'merluza-congelada', 16, 1, 'Con ensalada o pan' ) ),
			array( array( 'filetes-rusos', 15, 2, 'Guarda la mitad en un táper' ), array( 'calabacin-asado-a-los-tres-quesos', 18, 1, 'Con pan' ) ),
			array( 'Táper de filetes rusos del jueves', array( 'wrap-de-pollo', 14, 1 ) ),
			array( array( 'fideos-yakisoba', 12, 2, 'Guarda la mitad para el domingo' ), array( 'alitas-de-pollo-bbq-en-freidora-de-aire-crujientes-y-jugosas', 39, 1, 'Si vienen amigos, haz la receta entera' ) ),
			array( 'Los fideos que sobraron el sábado', array( 'huevos-fritos', 8, 2, 'Dos huevos para ti, con pan' ) ),
		),
		'compra' => array(
			'🥩 Carne y pescado'   => array( '300 g de pechuga de pollo (quesadilla, wrap y fideos)', '250 g de contramuslos de pollo deshuesados', '250 g de carne picada de ternera', '250 g de alitas de pollo', '1 lomo de merluza congelado' ),
			'🥦 Fruta y verdura'   => array( '250 g de tomates cherry', '1 tomate', '1 calabacín pequeño', '2 patatas medianas', '1 zanahoria', '1 cuarto de col', '1 cebolla', 'Lechuga', '1 aguacate', '1 limón', '1 cabeza de ajos' ),
			'🥚 Nevera'            => array( '4 huevos', '100 g de queso feta', '100 g de queso rallado', 'Un trozo pequeño de parmesano y otro de queso de cabra', '1 yogur natural' ),
			'🫙 Despensa'          => array( '160 g de pasta corta', '150 g de fideos yakisoba o de trigo', '2 tortillas de trigo grandes', 'Cereales de maíz sin azúcar', 'Pan rallado', 'Salsa barbacoa', 'Salsa yakisoba o de soja', 'Aceite de oliva y sal', 'Pimentón, ajo en polvo, orégano y comino', 'Pan' ),
		),
		'mas'    => array(
			'🎒 Baratos y sin complicarse' => array( 'pizza-de-pan-de-molde', 'arroz-tres-delicias-congelado', 'pollo-agridulce' ),
			'💸 Con lo que hay en casa'       => array( 'huevos-rotos', 'sandwich-de-3-quesos', 'garbanzos-crujientes', 'patatas-bravas', 'salchichas', 'hamburguesas-de-lentejas' ),
			'🍕 Para compartir en el piso' => array( 'nachos-freidora-de-aire', 'pizza-de-hojaldre', 'korean-fried-chicken-en-freidora-de-aire-crujiente-y-picante-dulce', 'tostas-de-pizza', 'choripan', 'palomitas-en-freidora-de-aire-con-especias-sin-aceite-de-sobra' ),
		),
		'guia'   => array( 'freidora-de-aire-para-estudiantes', 'Qué freidora comprar para un piso de estudiantes' ),
	),
	'solo'        => array(
		'pagina' => 'recetas-freidora-de-aire-para-una-persona',
		'icono'  => '🙋',
		'nombre' => 'Vivo solo o sola',
		'corto'  => 'Raciones de uno y nada que tirar',
		'para'   => 'Para una persona. Cuatro platos se cocinan de más a propósito: son la comida de otro día o van al congelador.',
		'menu'   => array(
			array( array( 'salteado-de-pollo-con-zanahoria-y-patatas-en-airfryer', 22, 2, 'Guarda la mitad para mañana' ), array( 'salmon-congelado', 14, 1, 'Con ensalada' ) ),
			array( 'El salteado que guardaste ayer', array( 'espaguetis-de-calabacin', 8, 1, 'Con pan' ) ),
			array( array( 'filetes-rusos', 15, 2, 'Guarda la mitad para mañana' ), array( 'merluza-congelada', 16, 1 ) ),
			array( 'Los filetes rusos que guardaste ayer', array( 'champinones-portobello-rellenos', 15, 1, 'Es ligera: acompáñala con pan o ensalada' ) ),
			array( array( 'pisto', 25, 4, 'Haz la receta entera: una ración para el domingo y dos al congelador' ), array( 'atun', 10, 1 ) ),
			array( array( 'entrecot-de-ternera', 12, 1 ), array( 'pechuga-de-pollo', 17, 1, 'Con ensalada' ) ),
			array( array( 'pollo-al-limon', 18, 2, 'Congela la mitad para la semana que viene' ), 'El pisto del viernes con un huevo frito' ),
		),
		'compra' => array(
			'🥩 Carne y pescado' => array( '400 g de pechuga de pollo (salteado y plancha)', '350 g de contramuslos de pollo deshuesados', '250 g de carne picada de ternera', '1 entrecot de ternera', '1 filete de atún (si es fresco, cómpralo el viernes)', '1 lomo de salmón congelado', '1 lomo de merluza congelado' ),
			'🥦 Fruta y verdura' => array( '200 g de patatas', '1 zanahoria', '2 calabacines', '1 berenjena pequeña', '1 pimiento rojo y 1 verde', '1 cebolla', '1 champiñón Portobello grande', 'Un puñado de espinacas', 'Lechuga o ensalada', '3 limones', '1 cabeza de ajos' ),
			'🥚 Nevera'          => array( '2 huevos', '40 g de queso crema', '25 g de parmesano rallado' ),
			'🫙 Despensa'        => array( '250 g de tomate triturado', '75 g de tomate frito', 'Pan rallado', 'Miel', 'Aceite de oliva y sal', 'Pimentón, tomillo, perejil y eneldo', 'Pan' ),
		),
		'mas'    => array(
			'🥄 Para uno, en 10 minutos' => array( 'gulas-al-ajillo', 'espinacas', 'molletes' ),
			'🍽️ Platos de una sola pieza' => array( 'pizza-individual-masa-fina-freidora-de-aire', 'filete-de-ternera', 'emperador', 'trucha', 'huevos-al-plato-con-chorizo-y-jamon', 'boniato-entero-asado' ),
			'❄️ Se congelan por raciones'  => array( 'albondigas', 'croquetas-de-jamon', 'empanadillas-de-atun', 'hamburguesas-de-lentejas', 'san-jacobo', 'samosas' ),
		),
		'guia'   => array( 'mejor-freidora-de-aire-para-1-persona', 'La mejor freidora de aire para una persona' ),
	),
	'pareja'      => array(
		'pagina' => 'recetas-freidora-de-aire-para-dos-personas',
		'icono'  => '💑',
		'nombre' => 'En pareja',
		'corto'  => 'Medidas para dos y una cena especial',
		'para'   => 'Para dos personas. Si la receta es para cuatro, usa la mitad de los ingredientes: la compra ya lo tiene en cuenta.',
		'menu'   => array(
			array( array( 'pollo-a-la-naranja', 15, 2, 'Con arroz' ), array( 'merluza-en-salsa-verde', 23, 2 ) ),
			array( array( 'fideos-yakisoba', 12, 2 ), array( 'gambas-al-ajillo', 10, 2, 'Con pan' ) ),
			array( array( 'fajitas-de-pollo', 14, 2 ), array( 'espaguetis-de-calabacin', 8, 2 ) ),
			array( array( 'lomo-adobado-con-patatas', 25, 2 ), array( 'champinones-portobello-rellenos', 15, 2, 'Con ensalada' ) ),
			array( array( 'dorada', 15, 2, 'Si no caben las dos, hazlas en dos tandas' ), array( 'calabacin-asado-a-los-tres-quesos', 18, 2 ) ),
			array( array( 'salmon-en-papillote', 15, 2 ), array( 'presa-iberica', 14, 2, 'La cena especial, con coulant de postre' ) ),
			array( array( 'codornices', 18, 2, 'Con patatas' ), array( 'quesadillas-de-pollo', 8, 2 ) ),
		),
		'postre' => array( 'coulant-de-chocolate', 9, 2, 'El postre del sábado: uno para cada uno' ),
		'compra' => array(
			'🥩 Carne'           => array( '850 g de pechuga de pollo (naranja, fideos, fajitas y quesadillas)', '250 g de lomo de cerdo adobado', '250-300 g de presa ibérica', '4 codornices' ),
			'🐟 Pescado'         => array( '2 lomos de merluza', '200 g de gambas peladas', '2 doradas de ración', '2 lomos de salmón de 150 g' ),
			'🥦 Fruta y verdura' => array( '2 calabacines grandes, 1 mediano y 1 pequeño', '2 zanahorias', '1 cuarto de col', '2 cebollas', '1 pimiento rojo y 1 verde', '600 g de patatas', '2 champiñones Portobello grandes', '40 g de espinacas', '1 aguacate y 1 tomate', '1 naranja grande', '3 limones', 'Ensalada', '1 cabeza de ajos y un poco de jengibre' ),
			'🥚 Nevera'          => array( '2 huevos', '100 g de mantequilla', '75 g de queso crema', '65 g de parmesano rallado', '120 g de mozzarella u otro queso rallado', '20 g de queso de cabra' ),
			'🫙 Despensa'        => array( '150 g de fideos yakisoba o de trigo', '6 tortillas de trigo', 'Arroz', '150 g de tomate frito', '100 g de chocolate negro', '60 g de azúcar', 'Harina y maicena', 'Salsa yakisoba y de soja', 'Miel', '75 ml de vino blanco y 75 ml de caldo de pescado', 'Aceite de oliva, sal, guindilla, pimentón, comino y hierbas', 'Pan' ),
		),
		'mas'    => array(
			'🍷 Platos para dos' => array( 'dorada-a-la-sal', 'pollo-al-ajillo', 'costillas-con-patatas' ),
			'🕯️ Para una noche especial' => array( 'solomillo-wellington-individual', 'bogavante', 'rodaballo', 'risotto-de-champinones', 'mejillones-gratinados', 'cachopo' ),
			'📺 De picoteo y peli'        => array( 'provolone', 'datiles-con-bacon', 'panini-de-pollo', 'huevos-rotos', 'pimientos-de-padron', 'camembert-empanado-en-freidora-de-aire-crujiente-y-fundente' ),
		),
		'guia'   => array( 'mejor-freidora-de-aire-para-2-personas', 'La mejor freidora de aire para dos personas' ),
	),
	'mayores'     => array(
		'pagina' => 'recetas-freidora-de-aire-para-personas-mayores',
		'icono'  => '👵',
		'nombre' => 'Personas mayores',
		'corto'  => 'Platos de siempre, tiernos y sin líos',
		'para'   => 'Para dos personas. Si cocinas para una, guarda la otra ración para el día siguiente o congélala.',
		'menu'   => array(
			array( array( 'merluza-en-salsa-verde', 23, 2 ), array( 'pisto', 25, 4, 'Haz la receta entera y guarda la mitad. Con un huevo' ) ),
			array( array( 'pollo-al-limon', 18, 2 ), array( 'calabacin-asado-a-los-tres-quesos', 18, 2 ) ),
			array( array( 'albondigas', 15, 2, 'Más tiernas con un poco de tomate frito' ), array( 'champinones-portobello-rellenos', 15, 2 ) ),
			array( array( 'salmon-en-papillote', 15, 2, 'Queda jugoso y casi no mancha' ), 'El pisto que guardaste el lunes' ),
			array( array( 'bacalao', 12, 2, 'Repasa bien las espinas' ), array( 'espaguetis-de-calabacin', 8, 2 ) ),
			array( array( 'solomillo-de-cerdo', 32, 2, 'En rodajas finas' ), array( 'berenjenas-a-la-parmesana', 22, 2 ) ),
			array( array( 'filetes-rusos', 15, 2 ), array( 'huevos-revueltos', 8, 2 ) ),
		),
		'postre' => array( 'manzana-asada-con-canela', 20, 2, 'Un postre sencillo para cualquier día' ),
		'compra' => array(
			'🥩 Carne'           => array( '350 g de contramuslos de pollo deshuesados', '500 g de carne picada (albóndigas y filetes rusos)', 'Medio solomillo de cerdo, unos 300-350 g' ),
			'🐟 Pescado'         => array( '2 lomos de merluza', '2 lomos de salmón de 150 g', '2 lomos de bacalao fresco o desalado' ),
			'🥦 Fruta y verdura' => array( '2 calabacines grandes, 2 medianos y 1 pequeño', '1 berenjena pequeña y 1 mediana', '1 pimiento rojo y 1 verde', '2 cebollas', '1 zanahoria', '2 champiñones Portobello grandes', '40 g de espinacas', '2 manzanas', '3 limones', '1 cabeza de ajos' ),
			'🥚 Nevera'          => array( '9 huevos', '75 g de queso crema', '85 g de parmesano rallado', '120 g de mozzarella rallada', '20 g de queso de cabra', 'Un poco de leche' ),
			'🫙 Despensa'        => array( '250 g de tomate triturado', '300 g de tomate frito', '100 g de pan rallado', 'Harina', 'Miel, mostaza y azúcar moreno', '75 ml de vino blanco y 75 ml de caldo de pescado', 'Aceite de oliva y sal', 'Pimentón, perejil, orégano, tomillo y canela', 'Pan' ),
		),
		'mas'    => array(
			'🍲 Como los de casa' => array( 'pescadilla', 'tortilla-de-calabacin', 'compota-de-manzana' ),
			'🥄 Tiernos y fáciles de comer' => array( 'tortilla-de-patatas-en-freidora-de-aire-jugosa-en-6-pasos', 'pechuga-de-pavo', 'rape', 'calabaza-asada', 'puerros-asados', 'berenjenas-rellenas-de-carne' ),
			'🍮 Dulces de siempre'          => array( 'arroz-con-leche-cremoso', 'pudin-de-pan', 'leche-frita', 'bizcocho-de-yogur', 'torrijas-freidora-de-aire', 'magdalenas' ),
		),
		'guia'   => array( 'freidora-de-aire-para-mayores', 'Freidoras fáciles de usar para personas mayores' ),
	),
);
