<?php
/**
 * Plugin Name: RAF Kits (accesorios juntos en un clic)
 * Description: El código corto [raf_kits] enseña kits de accesorios para la freidora con un botón que los añade todos a la cesta de Amazon. También pone un enlace a esa página en el bloque «Lo que necesitas» de las recetas. No modifica nada guardado: al desactivarlo desaparece.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFK_ETIQUETA = 'freidoras002-21';
const RAFK_PAGINA   = 'kits-accesorios-freidora-de-aire';
const RAFK_DATOS    = 'https://raw.githubusercontent.com/vicjordan23/tesla-telegram/main/ofertas_recetas.json';

/** Productos de los kits tal como los dio Amazon: fecha, hora y, por ASIN, título, foto y precio. */
function rafk_datos() {
	$d = get_transient( 'rafk_datos' );
	if ( ! is_array( $d ) ) {
		$d    = array( 'f' => '', 'h' => '', 'p' => array() );
		$r    = wp_remote_get( RAFK_DATOS, array( 'timeout' => 4 ) );
		$json = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( isset( $json['f'], $json['productos'] ) && is_array( $json['productos'] ) ) {
			$d['f'] = (string) $json['f'];
			$d['h'] = (string) ( $json['h'] ?? '' );
			$suyos  = array();
			foreach ( require __DIR__ . '/kits.php' as $k ) {
				foreach ( $k['piezas'] as $p ) {
					$suyos += array_flip( $p[2] );
				}
			}
			foreach ( $json['productos'] as $x ) {
				if ( isset( $x['a'], $suyos[ $x['a'] ] ) && ! empty( $x['p'] ) && ! empty( $x['img'] ) ) {
					$d['p'][ $x['a'] ] = array( 't' => (string) ( $x['t'] ?? '' ), 'img' => (string) $x['img'], 'p' => (int) $x['p'] );
				}
			}
		}
		set_transient( 'rafk_datos', $d, wp_date( 'Y-m-d' ) === $d['f'] ? HOUR_IN_SECONDS : 5 * MINUTE_IN_SECONDS );
	}
	return $d;
}

/** «23/12/2026 a las 9:04 (hora peninsular)», o vacío si la fecha no vale. */
function rafk_cuando( $d ) {
	if ( ! preg_match( '~^(\d{4})-(\d\d)-(\d\d)$~', $d['f'], $m ) ) {
		return '';
	}
	return "$m[3]/$m[2]/$m[1]" . ( preg_match( '~^\d{1,2}:\d\d$~', $d['h'] ) ? " a las {$d['h']} (hora peninsular)" : '' );
}

function rafk_euros( $centimos ) {
	return number_format( $centimos / 100, 2, ',', '.' ) . ' €';
}

function rafk_cesta( $asins ) {
	$q = array( 'AssociateTag' => RAFK_ETIQUETA );
	foreach ( array_values( $asins ) as $i => $a ) {
		$q[ 'ASIN.' . ( $i + 1 ) ]     = $a;
		$q[ 'Quantity.' . ( $i + 1 ) ] = 1;
	}
	return 'https://www.amazon.es/gp/aws/cart/add.html?' . http_build_query( $q );
}

/** Un kit; vacío si hoy tiene menos de tres productos. */
function rafk_kit( $id, $k, $d ) {
	$filas = '';
	$dentro = array();
	$total  = 0;
	$n      = 0;
	foreach ( $k['piezas'] as $p ) {
		$hay = array_values( array_filter( $p[2], fn( $a ) => isset( $d['p'][ $a ] ) ) );
		if ( ! $hay ) {
			continue;
		}
		++$n;
		$asin = $hay[0];
		$x    = $d['p'][ $asin ];
		$pone = empty( $p[3] );
		if ( $pone ) {
			$dentro[] = $asin;
			$total   += $x['p'];
		}
		$filas .= '<li><input type="checkbox" value="' . esc_attr( $asin ) . '" data-p="' . $x['p'] . '"' . ( $pone ? ' checked' : '' ) . ' aria-label="' . esc_attr( 'Incluir ' . $p[0] ) . '">'
			. '<img src="' . esc_url( $x['img'] ) . '" alt="" width="96" height="96" loading="lazy">'
			. '<span class="rafk-que"><b>' . esc_html( $p[0] ) . '</b><span>' . esc_html( $p[1] ) . '</span>'
			. '<a href="' . esc_url( 'https://www.amazon.es/dp/' . $asin . '?tag=' . RAFK_ETIQUETA ) . '" target="_blank" rel="nofollow sponsored noopener" data-pos="kit-' . esc_attr( $id ) . '">' . esc_html( wp_html_excerpt( $x['t'], 80, '…' ) ) . '</a></span>'
			. '<span class="rafk-precio">' . rafk_euros( $x['p'] ) . '</span></li>';
	}
	if ( $n < 3 ) {
		return '';
	}
	return '<section class="raf-section rafk-kit" id="' . esc_attr( $id ) . '"><h2>' . $k['icono'] . ' ' . esc_html( $k['nombre'] ) . '</h2>'
		. '<p>' . esc_html( $k['texto'] ) . '</p><ul class="rafk-lista">' . $filas . '</ul>'
		. '<div class="rafk-pie"><span aria-live="polite"><span class="rafk-n">' . count( $dentro ) . ' de ' . $n . ' productos</span> <b class="rafk-total">' . rafk_euros( $total ) . '</b></span>'
		. '<a class="rafk-boton" href="' . esc_url( rafk_cesta( $dentro ) ) . '" target="_blank" rel="nofollow sponsored noopener" data-pos="kit-' . esc_attr( $id ) . '-cesta">Añadir a la cesta de Amazon</a></div>'
		. '<p class="rafk-ojo"><b>Antes de comprar:</b> ' . esc_html( $k['ojo'] ) . '</p></section>';
}

function rafk_kits() {
	$d    = rafk_datos();
	$kits = '';
	foreach ( require __DIR__ . '/kits.php' as $id => $k ) {
		$kits .= rafk_kit( $id, $k, $d );
	}
	if ( '' === $kits ) {
		return '<p>Ahora mismo no podemos enseñar los kits. Vuelve en un rato.</p>';
	}
	$cuando = rafk_cuando( $d );
	return '<style>' . file_get_contents( __DIR__ . '/kits.css' ) . '</style>' // phpcs:ignore WordPress.WP.AlternativeFunctions
		. '<div class="rafk" data-tag="' . esc_attr( RAFK_ETIQUETA ) . '">'
		. '<p class="rafk-sello">Precios de Amazon.es' . ( $cuando ? " del $cuando" : '' ) . '.</p>' . $kits
		. '<p class="rafk-sello">Los precios y la disponibilidad del producto son precisos en la fecha y hora indicadas y están sujetos a cambios. Se aplicará a la compra el precio y la disponibilidad que aparezcan en Amazon.es en el momento de la compra. En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos.</p></div>'
		. '<script>' . file_get_contents( __DIR__ . '/kits.js' ) . '</script>'; // phpcs:ignore WordPress.WP.AlternativeFunctions
}
add_shortcode( 'raf_kits', 'rafk_kits' );

/** Enlace a los kits al final del bloque «Lo que necesitas» de cada receta, solo cuando la página ya está publicada. */
function rafk_enlace( $html ) {
	$ini = strpos( $html, 'id="necesitas"' );
	$fin = false === $ini ? false : strpos( $html, '</section>', $ini );
	if ( false === $fin ) {
		return $html;
	}
	$pagina = get_page_by_path( RAFK_PAGINA );
	if ( ! $pagina || 'publish' !== $pagina->post_status ) {
		return $html;
	}
	return substr_replace( $html, '<p><a href="' . esc_url( get_permalink( $pagina ) ) . '"><b>¿Estrenas freidora? Mira los kits de accesorios para añadirlos de una vez →</b></a></p>', $fin, 0 );
}
add_filter( 'the_content', fn( $html ) => is_admin() || is_feed() || ! is_singular( 'post' ) ? $html : rafk_enlace( $html ), PHP_INT_MAX );

/** Con datos nuevos en GitHub, se vuelven a leer (mismo aviso que usan RAF Chollo y RAF Sello). */
add_filter(
	'rest_pre_dispatch',
	function ( $r, $servidor, $peticion ) {
		if ( '/raf2/v1/refrescar' === $peticion->get_route() ) {
			delete_transient( 'rafk_datos' );
		}
		return $r;
	},
	10,
	3
);

function rafk_vaciar_cache() {
	delete_transient( 'rafk_datos' );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafk_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafk_vaciar_cache' );
