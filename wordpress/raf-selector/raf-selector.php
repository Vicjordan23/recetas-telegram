<?php
/**
 * Plugin Name: RAF Selector (qué freidora me compro)
 * Description: Convierte «¿Qué freidora de aire necesito?» en un selector de 5 preguntas con 22 modelos y lo anuncia en las guías de compra. No modifica el contenido guardado: al desactivarlo vuelve el test de antes.
 * Version: 1.0.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFS_ETIQUETA = 'freidoras002-21';
const RAFS_PAGINA   = 'que-freidora-de-aire-necesito';
const RAFS_TITULO   = '¿Qué freidora de aire necesito? Test de 5 preguntas';
const RAFS_RESUMEN  = 'Responde 5 preguntas (personas, uso, sitio, presupuesto y extras) y te digo qué freidora de aire te encaja entre 22 modelos, con lo bueno y lo malo.';
const RAFS_DATOS    = 'https://raw.githubusercontent.com/vicjordan23/tesla-telegram/main/ofertas_recetas.json';
const RAFS_FOTO     = 'https://recetasdeairfryer.com/wp-content/uploads/2026/12/media-generation-foto-hiperrealista-para-la-ima-0-18fbea77-1b24-4ae3-b141-6ac056b46bd8.webp';

/** Precios de hoy en céntimos por ASIN; vacío si no son de hoy o no se pueden leer. */
function rafs_precios() {
	$precios = get_transient( 'rafs_precios' );
	if ( ! is_array( $precios ) ) {
		$precios = array();
		$r       = wp_remote_get( RAFS_DATOS, array( 'timeout' => 4 ) );
		$json    = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( isset( $json['f'], $json['productos'] ) && is_array( $json['productos'] ) && wp_date( 'Y-m-d' ) === $json['f'] ) {
			foreach ( $json['productos'] as $x ) {
				if ( ! empty( $x['a'] ) && ! empty( $x['p'] ) ) {
					$precios[ $x['a'] ] = (int) $x['p'];
				}
			}
		}
		set_transient( 'rafs_precios', $precios, $precios ? 3 * HOUR_IN_SECONDS : 20 * MINUTE_IN_SECONDS );
	}
	return $precios;
}

/**
 * Modelos con su gama de precio de hoy. Los que hoy no tienen precio no se recomiendan;
 * si no hay datos fiables del día, salen todos con la gama escrita en el catálogo.
 */
function rafs_modelos( $precios ) {
	$modelos = array();
	$todos   = require __DIR__ . '/catalogo.php';
	$hay     = count( array_intersect_key( array_flip( array_column( $todos, 'asin' ) ), $precios ) ) >= 10;
	foreach ( $todos as $i => $m ) {
		if ( $hay ) {
			if ( empty( $precios[ $m['asin'] ] ) ) {
				continue;
			}
			$p         = $precios[ $m['asin'] ];
			$m['gama'] = $p <= 7000 ? 1 : ( $p <= 13000 ? 2 : ( $p <= 20000 ? 3 : 4 ) );
		}
		$m['orden'] = $i;
		$m['url']   = home_url( '/' . $m['slug'] . '/' );
		unset( $m['slug'] );
		$modelos[] = $m;
	}
	return $modelos;
}

function rafs_preguntas() {
	return array(
		'personas' => array( '¿Cuántos coméis en casa a diario?', array( 'p1' => array( 'Uno o dos', '' ), 'p3' => array( 'Tres o cuatro', '' ), 'p5' => array( 'Cinco o más', '' ) ) ),
		'uso'      => array(
			'¿Qué vas a cocinar más?',
			array(
				'diario' => array( 'Lo de cada día', 'Patatas, pollo, verduras, congelados' ),
				'dos'    => array( 'Dos cosas a la vez', 'El plato y la guarnición juntos' ),
				'grande' => array( 'Piezas grandes', 'Pollo entero, asados, pizzas' ),
			),
		),
		'sitio'    => array(
			'¿Cuánto sitio tienes en la encimera?',
			array(
				'poco'   => array( 'Poco', 'Un hueco de unos 30 cm' ),
				'normal' => array( 'Lo normal', 'Unos 40 cm' ),
				'mucho'  => array( 'De sobra', '' ),
			),
		),
		'tope'     => array( '¿Cuánto quieres gastar como mucho?', array( '1' => array( 'Hasta 70 €', '' ), '2' => array( 'Hasta 130 €', '' ), '3' => array( 'Hasta 200 €', '' ), '4' => array( 'Me da igual', 'Quiero la que mejor encaje' ) ) ),
		'extra'    => array(
			'¿Hay algo que no quieras perderte?',
			array(
				'lava'    => array( 'Que vaya al lavavajillas', '' ),
				'ventana' => array( 'Ventana', 'Ver la comida sin abrir' ),
				'pfas'    => array( 'Revestimiento sin PFAS', 'Según el fabricante' ),
				'nada'    => array( 'Nada en especial', '' ),
			),
		),
	);
}

/** Dibujos propios por formato: no se usan fotos de Amazon. */
function rafs_dibujos() {
	$d = array(
		'una'   => '<path d="M20 14h32a8 8 0 0 1 8 8v32a6 6 0 0 1-6 6H18a6 6 0 0 1-6-6V22a8 8 0 0 1 8-8z"/><path d="M12 34h48M30 44h12"/><circle cx="36" cy="24" r="4"/>',
		'doble' => '<path d="M12 14h48a6 6 0 0 1 6 6v34a6 6 0 0 1-6 6H12a6 6 0 0 1-6-6V20a6 6 0 0 1 6-6z"/><path d="M6 30h60M36 30v30M16 44h10M46 44h10M28 22h16"/>',
		'flex'  => '<path d="M12 14h48a6 6 0 0 1 6 6v34a6 6 0 0 1-6 6H12a6 6 0 0 1-6-6V20a6 6 0 0 1 6-6z"/><path d="M6 30h60M28 22h16M30 50h12"/><path d="M36 30v14" stroke-dasharray="4 4"/>',
		'horno' => '<path d="M10 12h52a4 4 0 0 1 4 4v38a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4V16a4 4 0 0 1 4-4z"/><path d="M13 20h36v30H13zM13 35h36M12 58v4M60 58v4"/><circle cx="58" cy="24" r="2"/><circle cx="58" cy="34" r="2"/>',
	);
	$h = '';
	foreach ( $d as $tipo => $trazos ) {
		$h .= '<template id="rafs-dibujo-' . $tipo . '"><svg viewBox="0 0 72 72" fill="none" stroke="#B5451B" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' . $trazos . '</svg></template>';
	}
	return $h;
}

function rafs_selector( $modelos ) {
	$datos = wp_json_encode( array( 'etiqueta' => RAFS_ETIQUETA, 'modelos' => $modelos ) );
	$h     = '<div class="rafs" id="rafs" data-modelos="' . esc_attr( $datos ) . '" hidden>'
		. '<div class="rafs-arriba"><button type="button" class="rafs-atras" hidden>Atrás</button><span class="rafs-cuenta" aria-live="polite"></span></div><div class="rafs-barra"><i></i></div>';
	foreach ( rafs_preguntas() as $q => $p ) {
		$h .= '<fieldset class="rafs-paso" data-q="' . $q . '" hidden><legend tabindex="-1">' . esc_html( $p[0] ) . '</legend><div class="rafs-ops">';
		foreach ( $p[1] as $v => $t ) {
			$h .= '<button type="button" data-v="' . $v . '" aria-pressed="false">' . esc_html( $t[0] ) . ( $t[1] ? '<small>' . esc_html( $t[1] ) . '</small>' : '' ) . '</button>';
		}
		$h .= '</div></fieldset>';
	}
	return $h . '<div class="rafs-res" id="rafs-res" hidden><h3 tabindex="-1">Estas son las tuyas</h3>'
		. '<p class="rafs-legal">Enlaces de afiliado: en calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables. A ti te cuesta lo mismo.</p>'
		. '<div id="rafs-cartas"></div><p class="rafs-legal">El precio cambia a menudo: el bueno es el que veas en Amazon. No hemos probado estos aparatos; comparamos sus fichas y análisis.</p>'
		. '<button type="button" class="rafs-otra">Volver a empezar</button></div></div>' . rafs_dibujos()
		. '<noscript><p>Para hacer el test hace falta JavaScript. Debajo tienes la lista completa de modelos.</p></noscript>';
}

function rafs_tabla( $modelos ) {
	$tipos = array( 'una' => 'Una cesta', 'doble' => 'Dos cajones', 'flex' => 'Cesta con divisor', 'horno' => 'Horno de sobremesa' );
	$h     = '<div class="rafs-tabla" tabindex="0" role="region" aria-label="Modelos que compara el test"><table><thead><tr><th scope="col">Modelo</th><th scope="col">Formato</th><th scope="col">Litros</th><th scope="col">Ancho</th></tr></thead><tbody>';
	foreach ( $modelos as $m ) {
		$h .= '<tr><td><a href="' . esc_url( $m['url'] ) . '">' . esc_html( $m['nombre'] ) . '</a></td><td>' . $tipos[ $m['tipo'] ] . '</td><td>' . str_replace( '.', ',', (string) $m['litros'] ) . '</td><td>' . ( $m['ancho'] ? str_replace( '.', ',', (string) $m['ancho'] ) . ' cm' : 'Sin confirmar' ) . '</td></tr>';
	}
	return $h . '</tbody></table></div>';
}

function rafs_pagina( $modelos ) {
	ob_start();
	require __DIR__ . '/pagina.php';
	return ob_get_clean();
}

function rafs_es_pagina() {
	return is_singular( 'post' ) && RAFS_PAGINA === get_post_field( 'post_name', get_queried_object_id() );
}

/** Guías en las que la gente está eligiendo freidora. Fuera accesorios, libros, hornos empotrables, microondas y análisis de un modelo. */
function rafs_es_guia( $slug ) {
	if ( RAFS_PAGINA === $slug || preg_match( '~^horno-|bolero-hexa|accesorio|papel|molde|libro|empotrable|microondas|olla|aceite|limpi|-vs-(horno|microondas|freidora)|-o-horno~', $slug ) ) {
		return false;
	}
	return (bool) preg_match( '~^(las-7-)?mejor(es)?-(freidoras?|marcas-de-freidoras|hornos-freidora)|cual-elegir$|-vs-|^freidoras?-de-aire-(para|de|segun|en|mas-vendidas|pequenas?|con|aptas|aldi)|^que-freidora|^cesta-simple|^tamano-freidora|^errores-al-comprar-freidora~', $slug );
}

/** Aviso delante del segundo apartado de la guía; si no lo encuentra, no pone nada. */
function rafs_aviso( $html ) {
	$marca = '<section class="raf-section';
	$uno   = strpos( $html, $marca );
	$dos   = false === $uno ? false : strpos( $html, $marca, $uno + 10 );
	if ( false === $dos ) {
		return $html;
	}
	$aviso = '<a class="rafs-aviso" href="' . esc_url( home_url( '/' . RAFS_PAGINA . '/' ) ) . '"><span><strong>¿Dudas entre varias?</strong>Responde 5 preguntas y te digo cuál te encaja.</span><i>Hacer el test</i></a>';
	return substr_replace( $html, $aviso, $dos, 0 );
}

// Antes que los bloques y que RAF Chollo, para que el resto del diseño se aplique como siempre.
add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() ) {
			return $html;
		}
		if ( rafs_es_pagina() ) {
			return "<!-- wp:html -->\n" . rafs_pagina( rafs_modelos( rafs_precios() ) ) . "\n<!-- /wp:html -->";
		}
		return rafs_es_guia( get_post_field( 'post_name', get_queried_object_id() ) ) ? rafs_aviso( $html ) : $html;
	},
	1
);

add_action(
	'wp_enqueue_scripts',
	function () {
		$pagina = rafs_es_pagina();
		if ( ! $pagina && ! ( is_singular( 'post' ) && rafs_es_guia( get_post_field( 'post_name', get_queried_object_id() ) ) ) ) {
			return;
		}
		wp_enqueue_style( 'raf-selector', plugins_url( 'selector.css', __FILE__ ), array(), '1.0.1' );
		if ( $pagina ) {
			wp_enqueue_script( 'raf-selector', plugins_url( 'selector.js', __FILE__ ), array(), '1.0.1', true );
		}
	}
);

// La gama de precio y la disponibilidad salen de datos del día: la página no puede quedarse días en caché.
add_action(
	'template_redirect',
	function () {
		if ( rafs_es_pagina() ) {
			do_action( 'litespeed_control_set_ttl', 3 * HOUR_IN_SECONDS );
		}
	}
);

$rafs_titulo  = function ( $t ) {
	return rafs_es_pagina() ? RAFS_TITULO : $t;
};
$rafs_resumen = function ( $t ) {
	return rafs_es_pagina() ? RAFS_RESUMEN : $t;
};
add_filter( 'rank_math/frontend/title', $rafs_titulo );
add_filter( 'rank_math/frontend/description', $rafs_resumen );
foreach ( array( 'facebook', 'twitter' ) as $rafs_red ) {
	add_filter( "rank_math/opengraph/$rafs_red/title", $rafs_titulo );
	add_filter( "rank_math/opengraph/$rafs_red/description", $rafs_resumen );
}

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafs_vaciar_cache() {
	delete_transient( 'rafs_precios' );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafs_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafs_vaciar_cache' );
