<?php
/**
 * Qué comprar y qué cocinar en cada supermercado.
 * Plato: [slug sin «-en-freidora-de-aire», [producto => cantidad de la receta], nota, minutos si no valen los de la ficha]. El aceite, la sal y las especias no se listan.
 * 'mira' => fecha en la que se vieron los nombres en la tienda en línea; si falta, los productos van por su nombre genérico.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	'mercadona' => array(
		'pagina' => 'recetas-con-productos-de-mercadona-en-freidora-de-aire',
		'nombre' => 'Mercadona',
		'corto'  => 'Hacendado: congelados, masas y pasta fresca',
		'mira'   => '30/12/2026',
		'eco'    => array( 'De temporada', 'En su tienda en línea no hemos visto ningún alimento con la palabra «ecológico». Aquí van dos platos de verdura fresca, sin nada procesado.' ),
		'guia'   => array( 'mejor-papel-para-freidora-de-aire', 'Qué papel usar en la freidora' ),
		'platos' => array(
			'sano'      => array(
				array( 'merluza-congelada', array( 'Lomos y centros de merluza del Cabo Hacendado' => '2 lomos', 'Limón' => '1', 'Ensalada mezcla brotes tiernos lavada' => 'para acompañar' ), 'Va directa del congelador' ),
				array( 'tofu-crujiente', array( 'Tofu firme Hacendado' => '400 g', 'Salsa de Soja Hacendado' => '2 cucharadas', 'Almidón de maíz (maicena)' => '3 cucharadas' ), 'Sécalo bien antes de rebozar' ),
			),
			'eco'       => array(
				array( 'calabaza-asada', array( 'Media calabaza para asar' => '500 g' ), '' ),
				array( 'alcachofas-en-freidora-de-aire-doradas', array( 'Alcachofa' => 'las que quieras', 'Limón' => '1' ), '' ),
			),
			'fritos'    => array(
				array( 'tequenos-congelados', array( 'Tequeños de queso Hacendado' => '12 unidades' ), 'Sin descongelar' ),
				array( 'patatas-fritas-congeladas-y-gajos', array( 'Patatas fritas horno y air fryer Hacendado' => 'una capa en la cesta' ), 'Sigue los minutos del envase' ),
				array( 'croquetas-empanadillas-congeladas-freidora-aire', array( 'Croquetas de jamón Hacendado' => 'sin que se toquen' ), 'También sirve para las de cocido' ),
			),
			'desayunos' => array(
				array( 'churros-congelados', array( 'Churros Hacendado ultracongelados' => '300 g', 'Azúcar' => '3 cucharadas' ), '' ),
				array( 'avena-horneada', array( 'Copos de avena Brüggen' => '100 g', 'Plátano de Canarias IGP' => '1 muy maduro', 'Huevos' => '1', 'Leche' => '100 ml', 'Arándanos' => 'un puñado' ), '' ),
			),
			'ninos'     => array(
				array( 'nuggets-congelados', array( 'Nuggets de pollo Hacendado' => '300 g', 'Palitos de zanahoria' => 'para acompañar' ), '' ),
				array( 'pizza-de-pan-de-molde', array( 'Pan de molde' => '2 rebanadas', 'Tomate frito Hacendado' => '2 cucharadas', 'Queso rallado mozzarella pizza-Roma Hacendado' => '50 g', 'Jamón cocido extra Hacendado finas lonchas' => '2 lonchas' ), 'La montan ellos' ),
			),
			'cenas'     => array(
				array( 'noquis', array( 'Pasta fresca gnocchi Hacendado' => '400 g', 'Salsa Pesto con albahaca Hacendado' => 'para mojar' ), 'Crudos, sin hervir' ),
				array( 'gyozas', array( 'Gyozas de pollo y verduras Hacendado' => 'una capa en la cesta', 'Salsa de Soja Hacendado' => 'para mojar' ), 'Congeladas, van sin descongelar', 9 ),
			),
			'familia'   => array(
				array( 'pollo-y-patatas-en-freidora-de-aire-todo-en-una-tanda', array( 'Contramuslos de pollo deshuesados y sin piel' => '500 g', 'Patatas' => '3 medianas' ), '' ),
				array( 'macarrones-gratinados', array( 'Macarrón Hacendado' => '350 g', 'Tomate frito Hacendado' => '400 g', 'Chorizo dulce extra Hacendado' => '100 g', 'Cebollas' => '1 pequeña', 'Queso rallado mozzarella pizza-Roma Hacendado' => '150 g' ), '' ),
			),
			'postres'   => array(
				array( 'palmeritas', array( 'Masa fresca hojaldre Hacendado' => '1 lámina', 'Azúcar' => '5 cucharadas' ), 'Dos ingredientes' ),
				array( 'manzana-asada-con-canela', array( 'Manzanas Golden' => '2', 'Canela molida Hacendado' => '1 cucharadita' ), '' ),
			),
		),
	),
	'carrefour' => array(
		'pagina' => 'recetas-con-productos-de-carrefour-en-freidora-de-aire',
		'nombre' => 'Carrefour',
		'corto'  => 'Mucho donde elegir: cocina de varios países',
		'eco'    => array( 'Ecológico', 'Busca el sello de la hoja verde de la Unión Europea en el envase.' ),
		'guia'   => array( 'freidoras-de-aire-en-carrefour', 'Las freidoras de aire que vende Carrefour' ),
		'platos' => array(
			'sano'      => array(
				array( 'salmon-con-verduras', array( 'Lomos de salmón' => '2 de 150 g', 'Calabacín' => '1', 'Pimiento rojo' => '1', 'Cebolla morada' => '1' ), '' ),
				array( 'hamburguesas-de-lentejas', array( 'Lentejas cocidas' => '400 g escurridas', 'Copos de avena finos' => '60 g', 'Nueces' => '40 g', 'Cebolla' => 'media', 'Tomate concentrado' => '1 cucharada', 'Salsa de soja' => '1 cucharada' ), 'Se congelan por raciones' ),
			),
			'eco'       => array(
				array( 'garbanzos-crujientes', array( 'Garbanzos cocidos ecológicos' => '400 g' ), 'De picoteo o en la ensalada' ),
				array( 'zanahorias-glaseadas-con-miel-freidora-de-aire', array( 'Zanahorias ecológicas' => '500 g', 'Miel ecológica' => '2 cucharadas' ), '' ),
			),
			'fritos'    => array(
				array( 'aros-de-cebolla-congelados', array( 'Aros de cebolla congelados' => '300 g', 'Salsa barbacoa' => 'para mojar' ), '' ),
				array( 'calamares-congelados', array( 'Anillas de calamar rebozadas congeladas' => '300 g', 'Limón' => 'medio' ), '' ),
			),
			'desayunos' => array(
				array( 'bagel-salmon-queso-crema-freidora-aire', array( 'Bagels' => '2', 'Queso crema' => '120 g', 'Salmón ahumado' => '150 g', 'Cebolla morada' => 'un cuarto', 'Alcaparras' => '2 cucharadas' ), 'Para el domingo' ),
				array( 'magdalenas', array( 'Huevos' => '2', 'Azúcar' => '150 g', 'Harina' => '200 g', 'Leche' => '50 ml', 'Aceite de girasol' => '100 ml', 'Levadura química' => '1 sobre' ), '' ),
			),
			'ninos'     => array(
				array( 'fingers-de-pollo', array( 'Pechuga de pollo' => '500 g', 'Huevos' => '2', 'Panko o pan rallado grueso' => '120 g', 'Harina' => '50 g' ), 'Caseros, no congelados' ),
				array( 'tostas-de-pizza', array( 'Pan de barra' => '6 rebanadas', 'Salsa de tomate para pizza' => '100 g', 'Mozzarella rallada' => '100 g' ), '' ),
			),
			'cenas'     => array(
				array( 'provolone', array( 'Queso provolone' => '200-250 g', 'Tomates cherry' => '100 g', 'Pan' => 'para mojar' ), '' ),
				array( 'fajitas-de-pollo', array( 'Pechuga de pollo' => '500 g', 'Pimiento rojo' => '1', 'Pimiento verde' => '1', 'Cebolla' => '1 grande', 'Tortillas de trigo' => '8' ), '' ),
			),
			'familia'   => array(
				array( 'kebab-casero', array( 'Carne picada de ternera' => '400 g', 'Pechuga de pollo' => '300 g', 'Pan de pita' => '4', 'Cebolla' => '1', 'Lechuga y tomate' => 'para el relleno' ), '' ),
				array( 'costillas-adobadas', array( 'Costillas de cerdo adobadas' => '1 kg' ), 'Un solo ingrediente' ),
			),
			'postres'   => array(
				array( 'flan-de-huevo-freidora-de-aire', array( 'Huevos' => '4', 'Leche entera' => '500 ml', 'Azúcar' => '100 g', 'Caramelo líquido' => 'para el molde' ), '' ),
				array( 'crumble-de-manzana', array( 'Manzanas' => '4', 'Harina' => '80 g', 'Copos de avena' => '50 g', 'Azúcar moreno' => '60 g', 'Mantequilla' => '70 g', 'Limón' => '1' ), '' ),
			),
		),
	),
	'lidl'      => array(
		'pagina' => 'recetas-con-productos-de-lidl-en-freidora-de-aire',
		'nombre' => 'Lidl',
		'corto'  => 'Compra corta: pocos ingredientes por plato',
		'eco'    => array( 'Ecológico', 'Busca el sello de la hoja verde de la Unión Europea en el envase.' ),
		'guia'   => array( 'freidora-de-aire-lidl-silvercrest', 'La freidora de aire de Lidl, a examen' ),
		'platos' => array(
			'sano'      => array(
				array( 'pollo-con-verduras', array( 'Pechuga o contramuslo de pollo' => '500 g', 'Calabacín' => '1', 'Pimiento rojo' => '1', 'Cebolla' => '1', 'Limón' => '1' ), '' ),
				array( 'brocoli-congelado', array( 'Brócoli congelado en ramilletes' => '400 g', 'Limón' => '1' ), 'Sin descongelar' ),
			),
			'eco'       => array(
				array( 'galletas-de-avena-y-platano', array( 'Copos de avena ecológicos' => '150 g', 'Plátanos ecológicos' => '2 muy maduros', 'Chocolate negro' => '40 g' ), 'Sin azúcar añadido, salvo la del chocolate' ),
				array( 'hamburguesas-veganas-de-garbanzos', array( 'Garbanzos cocidos ecológicos' => '400 g escurridos', 'Zanahoria' => '1 pequeña', 'Cebolla morada' => 'media', 'Copos de avena ecológicos' => '40 g', 'Harina de garbanzo' => '2 cucharadas', 'Tahini' => '1 cucharada', 'Pan de hamburguesa' => '4' ), '' ),
			),
			'fritos'    => array(
				array( 'rollitos-de-primavera-congelados', array( 'Rollitos de primavera congelados' => '6-8', 'Salsa agridulce' => 'para mojar' ), '' ),
				array( 'torreznos-crujientes', array( 'Panceta de cerdo fresca con corteza' => '500 g', 'Limón' => '1' ), 'Con su corteza, bien seca' ),
			),
			'desayunos' => array(
				array( 'croissants-de-nutella', array( 'Masa de hojaldre' => '1 lámina', 'Crema de cacao y avellanas' => '100 g', 'Pepitas de chocolate' => '50 g', 'Huevos' => '1' ), '' ),
				array( 'granola', array( 'Copos de avena' => '150 g', 'Almendras y avellanas crudas' => '75 g', 'Semillas de chía' => '30 g', 'Miel' => '70 g' ), 'Un bote para la semana' ),
			),
			'ninos'     => array(
				array( 'rollitos-de-jamon-y-queso', array( 'Pan de brioche o de molde' => '6 rebanadas', 'Jamón cocido' => '6 lonchas', 'Mozzarella rallada' => '60 g', 'Huevos' => '1' ), '' ),
				array( 'empanadillas-de-atun', array( 'Obleas para empanadillas' => '12', 'Atún en aceite' => '2 latas', 'Huevos' => '3', 'Tomate frito' => '4 cucharadas' ), 'Ellos cierran los bordes' ),
			),
			'cenas'     => array(
				array( 'quesadillas-de-pollo', array( 'Tortillas de trigo grandes' => '4', 'Pollo cocido' => '300 g', 'Queso rallado' => '200 g', 'Aguacate' => '1', 'Tomate' => '1' ), 'Vale el pollo que sobró' ),
				array( 'camembert-empanado-en-freidora-de-aire-crujiente-y-fundente', array( 'Queso camembert entero' => '250 g', 'Pan rallado' => '80 g', 'Harina' => '40 g', 'Huevos' => '1', 'Mermelada de frutos rojos' => 'para servir' ), '' ),
			),
			'familia'   => array(
				array( 'lomo-adobado-con-patatas', array( 'Lomo de cerdo adobado en filetes' => '500 g', 'Patatas' => '600 g' ), '' ),
				array( 'pizza-casera-freidora-de-aire', array( 'Harina de fuerza' => '400 g', 'Levadura fresca' => '9 g', 'Salsa de tomate' => 'al gusto', 'Mozzarella' => 'al gusto' ), 'Cada uno elige la suya' ),
			),
			'postres'   => array(
				array( 'strudel-de-manzana', array( 'Masa de hojaldre rectangular' => '1 lámina', 'Manzanas' => '3', 'Pasas' => '40 g', 'Nueces' => '30 g', 'Pan rallado' => '3 cucharadas', 'Azúcar' => '3 cucharadas', 'Huevos' => '1' ), '' ),
				array( 'pina-asada', array( 'Piña madura' => '1', 'Azúcar moreno' => '2 cucharadas', 'Mantequilla' => '20 g' ), '' ),
			),
		),
	),
	'dia'       => array(
		'pagina' => 'recetas-con-productos-de-dia-en-freidora-de-aire',
		'nombre' => 'Dia',
		'corto'  => 'El súper de abajo: compra rápida de diario',
		'mira'   => '30/12/2026',
		'eco'    => array( 'Ecológico', 'Estos productos llevaban «ecológico» o «bio» en el nombre en su tienda en línea.' ),
		'guia'   => array( 'primer-dia-con-tu-freidora-de-aire-nueva', 'Tu primer día con la freidora' ),
		'platos' => array(
			'sano'      => array(
				array( 'bacalao-congelado', array( 'Solomillo de bacalao sin piel MSC Dia Mari Marinera' => '300 g', 'Limón' => '1' ), 'Directo del congelador' ),
				array( 'pisto', array( 'Calabacín' => '1', 'Berenjena' => '1 pequeña', 'Pimiento rojo' => '1', 'Pimiento verde' => '1', 'Cebolla' => '1', 'Tomate triturado' => '250 g' ), 'Con un huevo, cena completa' ),
			),
			'eco'       => array(
				array( 'filetes-rusos', array( 'Carne picada de vacuno ecológico baja en grasa Selección de Dia' => '500 g', 'Huevos ecológicos Dia' => '1', 'Pan rallado' => '2 cucharadas', 'Ajo y perejil' => 'un poco' ), '' ),
				array( 'pan-de-platano', array( 'Plátano bio' => '3 muy maduros', 'Huevos ecológicos Dia' => '2', 'Harina' => '180 g', 'Azúcar' => '80 g', 'Levadura química' => '1 cucharadita' ), 'Para plátanos que ya nadie quiere' ),
			),
			'fritos'    => array(
				array( 'san-jacobos-congelados', array( 'San jacobo Dia Al Punto' => '4 unidades' ), '' ),
				array( 'croquetas-empanadillas-congeladas-freidora-aire', array( 'Croquetas de jamón Dia Al Punto' => 'sin que se toquen' ), 'Sirve igual para las de pollo o cocido' ),
			),
			'desayunos' => array(
				array( 'pan-tostado', array( 'Hogaza de centeno y avena El Molino de Dia' => '4 rebanadas', 'Tomate' => '1' ), 'Listo en 5 minutos' ),
				array( 'bizcocho-de-yogur', array( 'Yogur natural Dia Láctea' => '1', 'Huevos' => '2', 'Azúcar' => '2 vasos de yogur', 'Harina' => '3 vasos de yogur', 'Aceite de girasol' => '1 vaso de yogur', 'Levadura química' => '1 sobre' ), 'Dura toda la semana' ),
			),
			'ninos'     => array(
				array( 'varitas-de-merluza', array( 'Varitas de merluza MSC Dia Mari Marinera' => '450 g', 'Limón' => '1' ), '' ),
				array( 'sandwich-mixto', array( 'Pan de molde blanco El Molino de Dia' => '4 rebanadas', 'Jamón cocido' => '4 lonchas', 'Queso en lonchas' => '4 lonchas', 'Mantequilla' => 'para untar' ), '' ),
			),
			'cenas'     => array(
				array( 'gulas-al-ajillo', array( 'Sucedáneo de angulas refrigerado MSC Dia Mari Marinera' => '200 g', 'Ajo' => '2 dientes', 'Guindilla' => '1' ), '' ),
				array( 'arroz-tres-delicias-congelado', array( 'Arroz tres delicias Dia Al Punto' => '250 g', 'Salsa de soja' => '1 cucharada', 'Huevos' => '1, si quieres' ), 'En un molde' ),
			),
			'familia'   => array(
				array( 'pollo-al-limon', array( 'Contramuslos de pollo deshuesados' => '700 g', 'Limón' => '2', 'Miel' => '2 cucharadas', 'Ajo' => '3 dientes' ), '' ),
				array( 'longanizas', array( 'Longaniza fresca Selección de Dia' => '500 g', 'Limón' => '1' ), 'Con patatas asadas' ),
			),
			'postres'   => array(
				array( 'tarta-de-manzana', array( 'Masa de hojaldre Dia Al Punto' => '1 lámina', 'Manzanas Golden' => '3', 'Azúcar' => '2 cucharadas', 'Mantequilla' => '30 g', 'Mermelada de albaricoque' => '2 cucharadas' ), '' ),
				array( 'mug-cake', array( 'Harina' => '4 cucharadas', 'Azúcar' => '2 cucharadas', 'Cacao puro' => '1 cucharada', 'Leche' => '4 cucharadas', 'Chocolate' => '1 onza' ), 'Con lo que ya hay en casa' ),
			),
		),
	),
	'alcampo'   => array(
		'pagina' => 'recetas-con-productos-de-alcampo-en-freidora-de-aire',
		'nombre' => 'Alcampo',
		'corto'  => 'Con marca propia ecológica: verdura, tofu y legumbre',
		'mira'   => '30/12/2026',
		'eco'    => array( 'Ecológico', 'Tiene marca propia ecológica de verdura, legumbre, pasta y tofu.' ),
		'guia'   => array( 'freidora-de-aire-alcampo-qilive-opiniones', 'La freidora Qilive de Alcampo: opiniones' ),
		'platos' => array(
			'sano'      => array(
				array( 'gambas-congeladas', array( 'Gambas peladas grandes Auchan' => '400 g', 'Ajo' => '2 dientes', 'Limón' => '1' ), '' ),
				array( 'alcachofas-congeladas', array( 'Alcachofas baby Auchan' => '300 g' ), 'Sin pelar ni limpiar' ),
			),
			'eco'       => array(
				array( 'tofu-crujiente', array( 'Tofu Alcampo Ecológico' => '400 g', 'Salsa de soja' => '2 cucharadas', 'Maicena' => '3 cucharadas' ), 'Viene en dos bloques de 200 g' ),
				array( 'espaguetis-de-calabacin', array( 'Calabacín eco Alcampo Cultivamos lo Bueno' => '2 grandes', 'Tomate frito' => '150 g', 'Parmesano rallado' => '30 g' ), '' ),
			),
			'fritos'    => array(
				array( 'tequenos-congelados', array( 'Tequeños de queso P.A.N.' => '12 unidades', 'Miel' => 'para mojar' ), '' ),
				array( 'croquetas-empanadillas-congeladas-freidora-aire', array( 'Croquetas de pollo Auchan' => 'sin que se toquen' ), '' ),
			),
			'desayunos' => array(
				array( 'churros-congelados', array( 'Churros con forma de lazo Auchan' => '300 g', 'Azúcar' => '3 cucharadas' ), '' ),
				array( 'tortitas', array( 'Harina' => '150 g', 'Huevos' => '1', 'Leche' => '180 ml', 'Azúcar' => '30 g', 'Mantequilla' => '20 g', 'Levadura química' => '1 cucharadita' ), 'Sin estar delante de la sartén' ),
			),
			'ninos'     => array(
				array( 'nuggets-congelados', array( 'Nuggets de pollo Auchan' => '300 g' ), '' ),
				array( 'perritos-calientes', array( 'Salchichas tipo Frankfurt' => '2', 'Panecillos para perrito' => '2', 'Kétchup y mostaza' => 'al gusto' ), 'Para menores de 5 años, corta la salchicha a lo largo' ),
			),
			'cenas'     => array(
				array( 'pasta-con-tomates-cherry-y-feta', array( 'Queso feta Producto Alcampo Collection' => '200 g', 'Tomates cherry' => '500 g', 'Pasta corta' => '320 g', 'Ajo' => '3 dientes' ), 'El envase es de 150 g: coge dos' ),
				array( 'wrap-de-pollo', array( 'Tortillas de trigo wraps Producto Alcampo' => '4', 'Pechuga de pollo' => '2', 'Cereales de maíz sin azúcar' => '2 tazas', 'Huevos' => '2', 'Lechuga' => '1 taza', 'Tomate' => '1', 'Yogur natural' => '4 cucharadas' ), '' ),
			),
			'familia'   => array(
				array( 'pollo-entero', array( 'Pollo entero' => '1, de 1,3 a 1,8 kg', 'Ajo' => '2 dientes' ), 'Mira antes si cabe en tu cesta' ),
				array( 'hamburguesas-caseras-freidora-de-aire', array( 'Carne picada de vacuno' => '500 g', 'Pan de hamburguesa' => '4', 'Queso en lonchas' => '4 lonchas', 'Lechuga y tomate' => 'al gusto' ), '' ),
			),
			'postres'   => array(
				array( 'napolitanas-de-chocolate', array( 'Masa rectangular de hojaldre Auchan' => '1 lámina', 'Chocolate negro o con leche' => '120 g', 'Huevos' => '1' ), '' ),
				array( 'arroz-con-leche-cremoso', array( 'Arroz redondo' => '100 g', 'Leche entera' => '750 ml', 'Azúcar' => '70 g', 'Canela en rama' => '1', 'Limón' => '1' ), '' ),
			),
		),
	),
);
