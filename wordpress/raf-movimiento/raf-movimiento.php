<?php
/**
 * Plugin Name: RAF Movimiento (animaciones)
 * Description: Tarjetas que entran con el scroll, brillo en los botones de Amazon y «Ahorras X €». Va aparte de RAF Chollo: al desactivarlo la web queda como antes.
 * Version: 1.1.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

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

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_feed() || is_admin() || false === strpos( $html, 'raf2-precio' ) ) {
			return $html;
		}
		return rafm_ahorro( $html );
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
