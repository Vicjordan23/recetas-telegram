<?php
/**
 * Plugin Name: RAF Etiqueta (una sola etiqueta de Amazon)
 * Description: Al servir cada página cambia las etiquetas antiguas de Amazon (portada, guías, opiniones, recetas y redes) por freidoras002-21. No modifica el contenido guardado: al desactivarlo, cada página vuelve a su etiqueta de antes.
 * Version: 1.0.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFET_ETIQUETA = 'freidoras002-21';

/** Solo toca el valor de tag= y AssociateTag= (también si el enlace va codificado) y la etiqueta que usa el modo cocina; el resto de la página no cambia. */
function rafet_cambiar( $html ) {
	$nuevo = preg_replace(
		'/((?:tag|AssociateTag)(?:=|%3D|\\\\u003d)|"etiqueta":")freidoras(?:portada|guia|resena|receta|telegram|facebook|instagram|tiktok|youtube|pinterest)-21\b/i',
		'${1}' . RAFET_ETIQUETA,
		$html
	);
	return null === $nuevo ? $html : $nuevo;
}

add_action(
	'template_redirect',
	function () {
		ob_start( 'rafet_cambiar' );
	},
	0
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafet_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafet_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafet_vaciar_cache' );
