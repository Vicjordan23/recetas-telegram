<?php
/**
 * Plugin Name: RAF Pinterest (canales para pins automáticos)
 * Description: Sirve en /?feed=pinterest-postres (carne, pescado, verduras, panes, desayunos, aperitivos) los canales RSS que prepara cada día el repositorio recetas-telegram, para que Pinterest publique las recetas solo. No cambia nada más: al desactivarlo los canales dejan de existir.
 * Version: 1.0.0
 * Author: Recetas de Airfryer
 * Requires PHP: 7.4
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAF_PIN_ORIGEN   = 'https://raw.githubusercontent.com/Vicjordan23/recetas-telegram/pines/';
const RAF_PIN_TABLEROS = array( 'postres', 'pescado', 'verduras', 'carne', 'panes', 'desayunos', 'aperitivos' );

add_action( 'init', function () {
	foreach ( RAF_PIN_TABLEROS as $tablero ) {
		add_feed( 'pinterest-' . $tablero, function () use ( $tablero ) {
			raf_pin_servir( $tablero );
		} );
	}
} );

/** El RSS del día; si GitHub no responde, el último que se pudo leer. */
function raf_pin_servir( $tablero ) {
	$clave = 'raf_pin_' . $tablero;
	$xml   = get_transient( $clave );
	if ( ! $xml ) {
		$r   = wp_remote_get( RAF_PIN_ORIGEN . $tablero . '.xml', array( 'timeout' => 8 ) );
		$xml = ! is_wp_error( $r ) && 200 === wp_remote_retrieve_response_code( $r ) ? wp_remote_retrieve_body( $r ) : '';
		if ( 0 === strpos( $xml, '<?xml' ) ) {
			set_transient( $clave, $xml, HOUR_IN_SECONDS );
			update_option( $clave . '_ultimo', $xml, false );
		} else {
			$xml = get_option( $clave . '_ultimo', '' );
		}
	}
	if ( ! $xml ) {
		status_header( 503 );
		exit;
	}
	header( 'Content-Type: application/rss+xml; charset=UTF-8' );
	echo $xml; // phpcs:ignore WordPress.Security.EscapeOutput -- XML propio ya formado.
	exit;
}
