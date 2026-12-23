<?php
/**
 * Kits de la página. Cada pieza: nombre, para qué sirve, ASIN por orden de preferencia (entra el primero con precio) y si sale sin marcar.
 * Las fotos y los precios se leen cada día; un ASIN nuevo tiene que estar en ofertas_recetas.json (repo tesla-telegram).
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$pinzas     = array( 'Pinzas de silicona', 'Dan la vuelta sin rayar la cesta.', array( 'B07MQ2CT98', 'B0749KYFXX' ) );
$termometro = array( 'Termómetro de cocina', 'La carne, en su punto y sin abrirla.', array( 'B01LXI5HYH', 'B0DP4LH25S' ) );

return array(
	'recien-estrenada'  => array(
		'icono'  => '✨',
		'nombre' => 'Freidora recién estrenada',
		'texto'  => 'Lo que más se usa el primer mes, para ensuciar menos y no rayar la cesta.',
		'ojo'    => 'El papel es de 20 a 24 cm, para cestas de una zona de 5 a 8 litros. Mide la tuya y no lo pongas nunca vacío al precalentar: puede volar y quemarse.',
		'piezas' => array(
			array( 'Papel para la cesta', 'Menos fregar con adobos y rebozados.', array( 'B0D3VCV459' ) ),
			array( 'Pulverizador de aceite', 'Una capa fina y pareja, que es lo que dora.', array( 'B0D25YFS8F', 'B0G3927BNL' ) ),
			$pinzas,
			$termometro,
			array( 'Molde de silicona', 'Para salsas, huevos y bizcochos.', array( 'B0DYDG6KPH' ), true ),
		),
	),
	'reposteria'        => array(
		'icono'  => '🧁',
		'nombre' => 'Repostería en la freidora',
		'texto'  => 'Para magdalenas, flanes, bizcochos pequeños y churros.',
		'ojo'    => 'Mide el ancho de tu cesta: el molde de silicona es para cestas de 19 a 23 cm.',
		'piezas' => array(
			array( 'Moldes de magdalenas', 'Seis de silicona, de 7 cm.', array( 'B004NIH6T8' ) ),
			array( 'Moldes de flan', 'Doce individuales.', array( 'B01FGIMMWO' ) ),
			array( 'Molde de silicona', 'Para bizcochos y brownies.', array( 'B0DYDG6KPH' ) ),
			array( 'Báscula de cocina', 'En repostería, pesar es media receta.', array( 'B0C4NVSZC1', 'B06X9NQ8GX' ) ),
			array( 'Manga pastelera', 'Para churros, merengues y rellenos.', array( 'B0G1N2HB36' ), true ),
		),
	),
	'pollo-y-carne'     => array(
		'icono'  => '🍗',
		'nombre' => 'Pollo y carne en su punto',
		'texto'  => 'Para alitas, muslos, solomillo y costillas doradas por fuera y jugosas por dentro.',
		'ojo'    => 'El pollo está hecho a 74 °C en la parte más gruesa, sin tocar el hueso.',
		'piezas' => array(
			$termometro,
			$pinzas,
			array( 'Pinceles de silicona', 'Para adobos y salsas.', array( 'B09CKWG9YV' ) ),
			array( 'Manoplas', 'La cesta sale muy caliente.', array( 'B0BDMCGRQG', 'B018SRXX64' ) ),
			array( 'Especias para pollo', 'Mezcla lista para adobar.', array( 'B08TGM69T3', 'B09JCPLJWF' ), true ),
		),
	),
	'doble-cesta'       => array(
		'icono'  => '🍽️',
		'nombre' => 'Freidora de doble cesta',
		'texto'  => 'Accesorios rectangulares, que son los que entran en los cajones de una freidora doble.',
		'ojo'    => 'No todas las dobles miden igual. Mide el fondo de un cajón y compáralo con la ficha antes de comprar.',
		'piezas' => array(
			array( 'Papel rectangular', 'De 20,5 x 14 cm.', array( 'B0C2PZQ1JT', 'B0DJQVG8YL' ) ),
			array( 'Moldes de silicona', 'Uno para cada cajón.', array( 'B0CN6FYFVG' ) ),
			array( 'Rejillas', 'Para cocinar en dos alturas.', array( 'B0F48C73S1' ) ),
			$pinzas,
		),
	),
);
