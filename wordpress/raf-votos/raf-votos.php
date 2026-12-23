<?php
/**
 * Plugin Name: RAF Votos (estrellas de lectores)
 * Description: En cada receta: el lector la puntúa de 1 a 5 estrellas. Con 3 votos o más enseña la nota y la añade a los datos para Google. No modifica el contenido guardado: al desactivarlo desaparece todo.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFVOT_VERSION = '1.0.0';
const RAFVOT_META    = '_rafvot_estrellas';
const RAFVOT_MINIMO  = 3;  // Con menos votos no se enseña nota ni se manda a Google.
const RAFVOT_TOPE    = 30; // Votos por receta y hora: freno a los abusos sin guardar la IP de nadie.

function rafvot_es_receta( $post ) {
	return false !== strpos( (string) get_post_field( 'post_content', $post ), 'class="raf-step"' );
}

/** [número de votos, media con un decimal]. */
function rafvot_nota( $post ) {
	$votos = get_post_meta( $post, RAFVOT_META, true );
	$n     = 0;
	$suma  = 0;
	foreach ( is_array( $votos ) ? $votos : array() as $estrellas => $cuantos ) {
		$n    += (int) $cuantos;
		$suma += (int) $estrellas * (int) $cuantos;
	}
	return array( $n, $n ? round( $suma / $n, 1 ) : 0 );
}

function rafvot_votar( WP_REST_Request $r ) {
	$post      = (int) $r['receta'];
	$estrellas = (int) $r['estrellas'];
	if ( 'post' !== get_post_type( $post ) || 'publish' !== get_post_status( $post ) || ! rafvot_es_receta( $post ) ) {
		return new WP_Error( 'rafvot_receta', 'Receta no encontrada.', array( 'status' => 404 ) );
	}
	if ( $estrellas < 1 || $estrellas > 5 ) {
		return new WP_Error( 'rafvot_datos', 'Datos no válidos.', array( 'status' => 400 ) );
	}
	$freno = 'rafvot_freno_' . $post . '_' . gmdate( 'YmdH' );
	$van   = (int) get_transient( $freno );
	if ( $van >= RAFVOT_TOPE ) {
		return new WP_Error( 'rafvot_freno', 'Demasiados votos seguidos. Prueba más tarde.', array( 'status' => 429 ) );
	}
	set_transient( $freno, $van + 1, HOUR_IN_SECONDS );

	$votos               = get_post_meta( $post, RAFVOT_META, true );
	$votos               = is_array( $votos ) ? $votos : array();
	$votos[ $estrellas ] = 1 + (int) ( $votos[ $estrellas ] ?? 0 );
	update_post_meta( $post, RAFVOT_META, $votos );
	do_action( 'litespeed_purge_post', $post );
	return array( 'texto' => rafvot_texto( $post ) );
}

add_action(
	'rest_api_init',
	function () {
		register_rest_route(
			'raf-votos/v1',
			'/voto',
			array(
				'methods'             => 'POST',
				'callback'            => 'rafvot_votar',
				'permission_callback' => '__return_true', // Voto anónimo: no se guarda ningún dato personal.
				'args'                => array(
					'receta'    => array( 'required' => true, 'type' => 'integer' ),
					'estrellas' => array( 'required' => true, 'type' => 'integer' ),
				),
			)
		);
	}
);

/** «4,6 de 5 (12 votos de lectores)», o vacío si aún hay pocos. */
function rafvot_texto( $post ) {
	list( $n, $media ) = rafvot_nota( $post );
	return $n < RAFVOT_MINIMO ? '' : str_replace( '.', ',', (string) $media ) . ' de 5 (' . $n . ' votos de lectores)';
}

function rafvot_caja( $post ) {
	$h = '<div class="rafvot" id="rafvot" data-receta="' . (int) $post . '" data-api="' . esc_url( rest_url( 'raf-votos/v1/voto' ) ) . '">'
		. '<h2 class="rafvot-tit">¿La has hecho? Ponle nota</h2><div class="rafvot-estrellas" role="group" aria-label="Nota de 1 a 5 estrellas">';
	for ( $i = 1; $i <= 5; $i++ ) {
		$h .= '<button type="button" data-v="' . $i . '" aria-label="' . $i . ( 1 === $i ? ' estrella' : ' estrellas' ) . '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5L2.6 9.4l6.5-.9z"/></svg></button>';
	}
	return $h . '</div><p class="rafvot-nota" aria-live="polite">' . esc_html( rafvot_texto( $post ) ) . '</p></div>';
}

function rafvot_montar( $html, $post ) {
	list( $n, $media ) = rafvot_nota( $post );
	if ( $n >= RAFVOT_MINIMO ) {
		$nota = '"aggregateRating":{"@type":"AggregateRating","ratingValue":"' . $media . '","ratingCount":"' . $n . '","bestRating":"5","worstRating":"1"},';
		$html = preg_replace( '~("@type"\s*:\s*"Recipe"\s*,)~', '$1' . $nota, $html, 1 );
	}
	// Detrás de la sección que tiene el último paso.
	$paso = strrpos( $html, 'class="raf-step"' );
	$fin  = false === $paso ? false : strpos( $html, '</section>', $paso );
	return false === $fin ? $html : substr_replace( $html, rafvot_caja( $post ), $fin + strlen( '</section>' ), 0 );
}
add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() ) {
			return $html;
		}
		$post = get_queried_object_id();
		return rafvot_es_receta( $post ) ? rafvot_montar( $html, $post ) : $html;
	},
	PHP_INT_MAX - 1
);

add_action(
	'wp_enqueue_scripts',
	function () {
		if ( ! is_singular( 'post' ) || ! rafvot_es_receta( get_queried_object_id() ) ) {
			return;
		}
		wp_enqueue_style( 'raf-votos', plugins_url( 'votos.css', __FILE__ ), array(), RAFVOT_VERSION );
		wp_enqueue_script( 'raf-votos', plugins_url( 'votos.js', __FILE__ ), array(), RAFVOT_VERSION, true );
	}
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafvot_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafvot_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafvot_vaciar_cache' );
