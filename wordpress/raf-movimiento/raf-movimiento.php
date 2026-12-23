<?php
/**
 * Plugin Name: RAF Movimiento (animaciones)
 * Description: Cinta con las mejores ofertas de hoy, tarjetas que entran con el scroll, brillo en los botones de Amazon y «Ahorras X €». Va aparte de RAF Chollo: al desactivarlo la web queda como antes.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFM_CINTA_MAXIMO = 12;
const RAFM_CINTA_MINIMO = 6; // Con menos, la cinta no llena el ancho.

/** «1.099,00 €» → 109900 céntimos; null si no es un precio. */
function rafm_centimos( $texto ) {
	if ( ! preg_match( '/(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})/', $texto, $m ) ) {
		return null;
	}
	return (int) str_replace( '.', '', $m[1] ) * 100 + (int) $m[2];
}

/** Añade «Ahorras X €» bajo cada precio con precio anterior. */
function rafm_ahorro( $html ) {
	$nuevo = preg_replace_callback(
		'~(<span class="raf2-precio"><b>([^<]+)</b>\s*<s>([^<]+)</s>)(</span>)~u',
		function ( $m ) {
			$ahora = rafm_centimos( $m[2] );
			$antes = rafm_centimos( $m[3] );
			if ( null === $ahora || null === $antes || $antes <= $ahora ) {
				return $m[0];
			}
			return $m[1] . '<span class="rafm-ahorro">Ahorras ' . number_format( ( $antes - $ahora ) / 100, 2, ',', '.' ) . ' €</span>' . $m[4];
		},
		$html
	);
	return null === $nuevo ? $html : $nuevo;
}

/** Cinta con las primeras ofertas de hoy, sacadas de las tarjetas que ya pinta RAF Chollo (mismos enlaces y etiquetas). */
function rafm_cinta( $html ) {
	$inicio = strpos( $html, '<p class="raf2-vigencia"' );
	if ( false === $inicio ) {
		return $html;
	}
	$patron = '~<a class="raf2-ver" href="([^"]+)"[^>]*data-pos="ofertas-hoy"[^>]*><span class="raf2-desc">([^<]+)</span>.*?<img[^>]*\ssrc="(https://m\.media-amazon\.com/[^"]+)"[^>]*>.*?<span class="raf2-nom">([^<]+)</span><span class="raf2-precio"><b>([^<]+)</b>~su';
	if ( ! preg_match_all( $patron, substr( $html, $inicio ), $ofertas, PREG_SET_ORDER ) || count( $ofertas ) < RAFM_CINTA_MINIMO ) {
		return $html;
	}
	$ofertas = array_slice( $ofertas, 0, RAFM_CINTA_MAXIMO );
	$tira    = function ( $copia ) use ( $ofertas ) {
		$li = '';
		foreach ( $ofertas as $o ) {
			$foto = preg_replace( '/\._[^\/]*_\.(jpe?g|png|webp)$/i', '._AC_SL120_.$1', $o[3] );
			$li  .= '<li><a href="' . $o[1] . '" target="_blank" rel="nofollow sponsored noopener" data-pos="ofertas-hoy-cinta"' . ( $copia ? ' tabindex="-1"' : '' ) . '>'
				. '<img data-no-lazy="1" loading="lazy" width="48" height="48" alt="" src="' . $foto . '">'
				. '<span><span class="rafm-nom">' . $o[4] . '</span><span><b>' . $o[5] . '</b> <i>' . $o[2] . '</i></span></span></a></li>';
		}
		// La segunda tira es una copia para que la vuelta no tenga salto.
		return '<ul' . ( $copia ? ' aria-hidden="true"' : '' ) . '>' . $li . '</ul>';
	};
	$cinta = '<div class="rafm-cinta" role="region" aria-label="Mejores ofertas de hoy en Amazon" style="--rafm-d:' . count( $ofertas ) * 5 . 's">'
		. '<div class="rafm-pista">' . $tira( false ) . $tira( true ) . '</div>'
		. '<label class="rafm-pausa"><input type="checkbox" aria-label="Parar el movimiento"><span aria-hidden="true"></span></label></div>';
	return substr_replace( $html, $cinta, $inicio, 0 );
}

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_feed() || is_admin() || false === strpos( $html, 'raf2-precio' ) ) {
			return $html;
		}
		return rafm_ahorro( is_front_page() ? rafm_cinta( $html ) : $html );
	},
	PHP_INT_MAX
);

add_action(
	'wp_head',
	function () {
		echo '<style id="raf-movimiento">' . file_get_contents( __DIR__ . '/movimiento.css' ) . '</style>'; // phpcs:ignore
	},
	99
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafm_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafm_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafm_vaciar_cache' );
