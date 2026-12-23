<?php
/**
 * Plugin Name: RAF Comparador (dos o tres freidoras cara a cara)
 * Description: El código corto [raf_comparador] compara dos o tres freidoras de aire de las que analiza la web, con los datos de su ficha. También pone un enlace para compararlas en los análisis y en las guías «una contra otra», solo cuando la página está publicada. No modifica nada guardado: al desactivarlo desaparece.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFCMP_VERSION  = '1.0.0';
const RAFCMP_PAGINA   = 'comparador-freidoras-de-aire';
const RAFCMP_ETIQUETA = 'freidoras002-21';

/** Modelos por slug de su análisis. Los crea generar.py con las fichas publicadas. */
function rafcmp_modelos() {
	static $modelos = null;
	if ( null === $modelos ) {
		$lista   = json_decode( (string) file_get_contents( __DIR__ . '/modelos.json' ), true ); // phpcs:ignore WordPress.WP.AlternativeFunctions
		$modelos = is_array( $lista ) ? array_column( $lista, null, 's' ) : array();
	}
	return $modelos;
}

/** Marca para agrupar la lista; las que solo tienen un modelo van juntas en «Otras marcas». */
function rafcmp_por_marca() {
	$grupos = array();
	foreach ( rafcmp_modelos() as $m ) {
		preg_match( '~^(Amazon Basics|Russell Hobbs|Instant Pot|Taylor Swoden|\S+)~u', $m['n'], $x );
		$marca              = 'Instant Pot' === $x[1] ? 'Instant' : $x[1];
		$clave              = mb_strtolower( $marca );
		$grupos[ $clave ][0] = $grupos[ $clave ][0] ?? ( mb_strtoupper( $marca ) === $marca && mb_strlen( $marca ) > 3 ? mb_convert_case( $marca, MB_CASE_TITLE ) : $marca );
		$grupos[ $clave ][1][] = $m;
	}
	$otras = array();
	foreach ( $grupos as $clave => $g ) {
		if ( count( $g[1] ) < 2 ) {
			$otras[] = $g[1][0];
			unset( $grupos[ $clave ] );
		}
	}
	ksort( $grupos );
	if ( $otras ) {
		$grupos['~'] = array( 'Otras marcas', $otras );
	}
	return $grupos;
}

function rafcmp_url( $slugs = array() ) {
	$letras = array( 'a', 'b', 'c' );
	$q      = array();
	foreach ( array_values( $slugs ) as $i => $s ) {
		$q[ $letras[ $i ] ] = $s;
	}
	return add_query_arg( $q, home_url( '/' . RAFCMP_PAGINA . '/' ) );
}

/** Parejas que más se buscan: abren el comparador con los dos modelos puestos. */
function rafcmp_parejas() {
	$parejas = array(
		array( 'ninja-foodi-max-9-5l-analisis-y-opinion', 'cosori-dual-blaze-twinfry-review' ),
		array( 'ninja-double-stack-xl-analisis-y-opinion', 'cecotec-cecofry-duolevel-10000-review' ),
		array( 'ninja-double-stack-xl-analisis-y-opinion', 'cosori-turbo-tower-10-8l-review' ),
		array( 'ninja-max-pro-6-2l-analisis-y-opinion', 'cosori-turbo-blaze' ),
		array( 'philips-serie-3000-doble-cesta-9l-review', 'ninja-foodi-max-9-5l-analisis-y-opinion' ),
		array( 'cecotec-cecofry-grill-duoheat-6500-plus-review', 'cosori-turbo-blaze' ),
	);
	$modelos = rafcmp_modelos();
	return array_filter( $parejas, fn( $p ) => isset( $modelos[ $p[0] ], $modelos[ $p[1] ] ) );
}

function rafcmp_selector( $letra, $titulo, $vacio ) {
	$h = '<label class="rafcmp-campo"><span>' . esc_html( $titulo ) . '</span><select data-letra="' . $letra . '"><option value="">' . esc_html( $vacio ) . '</option>';
	foreach ( rafcmp_por_marca() as $g ) {
		$h .= '<optgroup label="' . esc_attr( $g[0] ) . '">';
		foreach ( $g[1] as $m ) {
			$h .= '<option value="' . esc_attr( $m['s'] ) . '">' . esc_html( $m['n'] ) . '</option>';
		}
		$h .= '</optgroup>';
	}
	return $h . '</select></label>';
}

function rafcmp_pagina() {
	$modelos = rafcmp_modelos();
	$parejas = rafcmp_parejas();
	$datos   = array(
		'etiqueta' => RAFCMP_ETIQUETA,
		'web'      => home_url( '/' ),
		'primera'  => $parejas ? reset( $parejas ) : array(),
		'modelos'  => array_values( $modelos ),
	);
	$h = '<style>' . file_get_contents( __DIR__ . '/comparador.css' ) . '</style>' // phpcs:ignore WordPress.WP.AlternativeFunctions
		. '<div class="rafcmp" id="rafcmp"><div class="rafcmp-campos">'
		. rafcmp_selector( 'a', 'Primera freidora', 'Elige un modelo' )
		. rafcmp_selector( 'b', 'Segunda freidora', 'Elige un modelo' )
		. rafcmp_selector( 'c', 'Tercera (si quieres)', 'Ninguna' )
		. '</div><div class="rafcmp-res" aria-live="polite"></div>'
		. '<noscript><p>Para comparar hace falta JavaScript. En <a href="' . esc_url( home_url( '/category/reviews/' ) ) . '">las opiniones por modelo</a> tienes la ficha de cada freidora.</p></noscript>'
		. '<p class="rafcmp-nota">Datos de la ficha de cada modelo, no de pruebas propias. «Sin confirmar» quiere decir que la ficha no lo dice o que da dos cifras distintas. Enlaces de afiliado: en calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables.</p></div>';
	if ( $parejas ) {
		$h .= '<h2>Comparaciones para empezar</h2><ul class="rafcmp-parejas">';
		foreach ( $parejas as $p ) {
			$h .= '<li><a rel="nofollow" href="' . esc_url( rafcmp_url( $p ) ) . '">' . esc_html( $modelos[ $p[0] ]['n'] . ' o ' . $modelos[ $p[1] ]['n'] ) . '</a></li>';
		}
		$h .= '</ul>';
	}
	// Los datos van como JSON, no como script: así LiteSpeed no los retrasa ni los reordena.
	return $h . '<script type="application/json" id="rafcmp-datos">' . wp_json_encode( $datos, JSON_HEX_TAG | JSON_HEX_AMP ) . '</script>'
		. '<script>' . file_get_contents( __DIR__ . '/comparador.js' ) . '</script>'; // phpcs:ignore WordPress.WP.AlternativeFunctions
}
add_shortcode( 'raf_comparador', 'rafcmp_pagina' );

function rafcmp_publicada() {
	$pagina = get_page_by_path( RAFCMP_PAGINA );
	return $pagina && 'publish' === $pagina->post_status;
}

/** Enlace al comparador detrás de la primera tabla: con el modelo puesto en un análisis, vacío en una guía «A contra B». */
function rafcmp_enlace( $html, $slug ) {
	$modelos = rafcmp_modelos();
	if ( isset( $modelos[ $slug ] ) ) {
		$url   = rafcmp_url( array( $slug ) );
		$texto = array( '¿Dudas con otro modelo?', 'Pon la ' . $modelos[ $slug ]['n'] . ' al lado de otra freidora y mira en qué se diferencian.' );
	} elseif ( preg_match( '~-vs-~', $slug ) && ! preg_match( '~-vs-(horno|microondas|freidora)|^horno-~', $slug ) ) {
		$url   = rafcmp_url();
		$texto = array( '¿Tienes dos modelos concretos en mente?', 'Ponlos uno al lado del otro y mira en qué se diferencian.' );
	} else {
		return $html;
	}
	$tabla = strpos( $html, '</table>' );
	$fin   = false === $tabla ? false : strpos( $html, '</section>', $tabla );
	if ( false === $fin || ! rafcmp_publicada() ) {
		return $html;
	}
	$caja = '<style>' . file_get_contents( __DIR__ . '/enlace.css' ) . '</style>' // phpcs:ignore WordPress.WP.AlternativeFunctions
		. '<p class="rafcmp-enlace"><span><b>' . esc_html( $texto[0] ) . '</b> ' . esc_html( $texto[1] ) . '</span><a rel="nofollow" href="' . esc_url( $url ) . '">Comparar</a></p>';
	return substr_replace( $html, $caja, $fin, 0 );
}
add_filter(
	'the_content',
	fn( $html ) => is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() ? $html : rafcmp_enlace( $html, get_post_field( 'post_name', get_queried_object_id() ) ),
	PHP_INT_MAX
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafcmp_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafcmp_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafcmp_vaciar_cache' );
