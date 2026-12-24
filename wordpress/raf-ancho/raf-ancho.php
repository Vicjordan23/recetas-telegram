<?php
/**
 * Plugin Name: RAF Ancho (la web a todo el ancho en ordenador)
 * Description: En pantallas de 1500 px o más, recetas, guías, opiniones, listados y páginas ocupan todo el ancho: los pasos salen en tarjetas y los bloques cortos, de dos en dos. En móvil, tableta y portátil no cambia nada. No modifica el contenido guardado: al desactivarlo la web queda como antes.
 * Version: 1.1.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action(
	'wp_head',
	function () {
		echo '<style id="raf-ancho">' . file_get_contents( __DIR__ . '/ancho.css' ) . '</style>'; // phpcs:ignore
	},
	PHP_INT_MAX
);

add_action(
	'wp_footer',
	function () {
		if ( is_singular() ) {
			echo '<script id="raf-ancho-js">' . file_get_contents( __DIR__ . '/ancho.js' ) . '</script>'; // phpcs:ignore
		}
	},
	PHP_INT_MAX
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafanc_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafanc_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafanc_vaciar_cache' );
