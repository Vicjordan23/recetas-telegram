<?php
/**
 * Plugin Name: RAF Formatos (fotos de receta para Google)
 * Description: En los datos que lee Google, añade la foto de la receta en 16:9, 4:3 y 1:1 y la fecha de publicación si falta. No cambia nada a la vista ni nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Recetas con las fotos recortadas en img/<slug>-<formato>.jpg => día desde el que se usan (las que se miden, el 8/1/2027). */
function raffo_recetas() {
	return array(
		'carrilleras-de-cerdo-en-freidora-de-aire' => '20270101',
		'cochinillo-en-freidora-de-aire'           => '20270108',
		'pierna-de-cordero-en-freidora-de-aire'    => '20270108',
		'zamburinas-en-freidora-de-aire'           => '20270108',
	);
}

/** Nombre y descripción de la receta que se corrigen. */
function raffo_textos( $slug ) {
	$t = array(
		'cochinillo-en-freidora-de-aire' => array(
			'name'        => 'Cochinillo en freidora de aire',
			'description' => 'Cochinillo en freidora de aire con la piel crujiente: careta a 200 ºC y medio cochinillo a 180 ºC.',
		),
	);
	return $t[ $slug ] ?? array();
}

/** Cambia solo el bloque de datos de la receta; si no es el esperado o deja de ser JSON válido, lo deja igual. */
function raffo_cambiar( $html, $slug, $fecha ) {
	return preg_replace_callback(
		'~(<script[^>]*application/ld\+json[^>]*>)(.*?)(</script>)~s',
		function ( $m ) use ( $slug, $fecha ) {
			$d = json_decode( $m[2], true );
			if ( ! is_array( $d ) ) {
				return $m[0];
			}
			if ( 'Recipe' === ( $d['@type'] ?? '' ) ) {
				$r = &$d;
			} else {
				foreach ( $d['@graph'] ?? array() as $i => $x ) {
					if ( 'Recipe' === ( $x['@type'] ?? '' ) ) {
						$r = &$d['@graph'][ $i ];
						break;
					}
				}
			}
			if ( ! isset( $r ) ) {
				return $m[0];
			}
			$fotos = (array) ( $r['image'] ?? array() );
			foreach ( array( '16x9', '4x3', '1x1' ) as $f ) {
				$fotos[] = plugins_url( "img/$slug-$f.jpg", __FILE__ );
			}
			$r['image'] = array_values( array_unique( $fotos ) );
			$r          = raffo_textos( $slug ) + $r + array( 'datePublished' => $fecha );
			$json       = wp_json_encode( $d, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG );
			return $json ? $m[1] . $json . $m[3] : $m[0];
		},
		$html
	) ?? $html;
}

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! in_the_loop() || ! is_main_query() || ! is_singular( 'post' ) ) {
			return $html;
		}
		$slug  = get_post_field( 'post_name', get_queried_object_id() );
		$desde = raffo_recetas()[ $slug ] ?? '';
		return $desde && wp_date( 'Ymd' ) >= $desde ? raffo_cambiar( $html, $slug, get_the_date( 'c', get_queried_object_id() ) ) : $html;
	},
	PHP_INT_MAX // Detrás de RAF Nutrición y RAF Votos, que añaden sus datos buscando el texto original.
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function raffo_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'raffo_vaciar_cache' );
register_deactivation_hook( __FILE__, 'raffo_vaciar_cache' );
