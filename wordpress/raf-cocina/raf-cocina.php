<?php
/**
 * Plugin Name: RAF Cocina (Mi freidora, modo cocina y minutos reales)
 * Description: En cada receta: el lector guarda su freidora y ve tandas, minutos orientativos y accesorios de su medida; modo cocina paso a paso con temporizadores y raciones; y votos de «¿cuánto tardó en la tuya?». No modifica el contenido guardado: al desactivarlo desaparece todo.
 * Version: 1.0.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFK_VERSION  = '1.0.1';
const RAFK_ETIQUETA = 'freidorasreceta-21';
const RAFK_VOTOS    = '_rafk_votos';
const RAFK_TOPE     = 30; // Votos por receta y hora: freno a los abusos sin guardar la IP de nadie.

function rafk_es_receta() {
	return is_singular( 'post' ) && false !== strpos( (string) get_post_field( 'post_content', get_queried_object_id() ), 'class="raf-step"' );
}

/** Modelos por identificador: slug => [slug, nombre, litros, tipo]. */
function rafk_modelos() {
	static $modelos = null;
	if ( null === $modelos ) {
		$lista   = json_decode( (string) file_get_contents( __DIR__ . '/modelos.json' ), true );
		$modelos = is_array( $lista ) ? array_column( $lista, null, 0 ) : array();
	}
	return $modelos;
}

/** Comprueba la freidora que manda el navegador; devuelve [id, litros, tipo] o null. */
function rafk_freidora( $id, $litros, $tipo ) {
	$modelos = rafk_modelos();
	if ( isset( $modelos[ $id ] ) ) {
		return array( $id, (float) $modelos[ $id ][2], $modelos[ $id ][3] );
	}
	$litros = round( (float) $litros * 2 ) / 2;
	if ( $litros < 1 || $litros > 40 || ! in_array( $tipo, array( 'una', 'doble', 'flex', 'horno' ), true ) ) {
		return null;
	}
	return array( 'otra-' . $tipo . '-' . $litros, $litros, $tipo );
}

/** Votos de una receta: lista de [freidora, litros, tipo, {minutos: votos}]. */
function rafk_votos( $post ) {
	$votos = get_post_meta( $post, RAFK_VOTOS, true );
	return is_array( $votos ) ? $votos : array();
}

function rafk_votar( WP_REST_Request $r ) {
	$post = (int) $r['receta'];
	$min  = (int) $r['minutos'];
	$suya = rafk_freidora( sanitize_title( (string) $r['freidora'] ), $r['litros'], (string) $r['tipo'] );
	if ( 'publish' !== get_post_status( $post ) || false === strpos( (string) get_post_field( 'post_content', $post ), 'class="raf-step"' ) ) {
		return new WP_Error( 'rafk_receta', 'Receta no encontrada.', array( 'status' => 404 ) );
	}
	if ( ! $suya || $min < 1 || $min > 240 ) {
		return new WP_Error( 'rafk_datos', 'Datos no válidos.', array( 'status' => 400 ) );
	}
	$freno = 'rafk_freno_' . $post . '_' . gmdate( 'YmdH' );
	$van   = (int) get_transient( $freno );
	if ( $van >= RAFK_TOPE ) {
		return new WP_Error( 'rafk_freno', 'Demasiados votos seguidos. Prueba más tarde.', array( 'status' => 429 ) );
	}
	set_transient( $freno, $van + 1, HOUR_IN_SECONDS );

	$votos = rafk_votos( $post );
	$clave = $suya[0];
	if ( ! isset( $votos[ $clave ] ) ) {
		$votos[ $clave ] = array( $suya[1], $suya[2], array() );
	}
	$votos[ $clave ][2][ $min ] = 1 + (int) ( $votos[ $clave ][2][ $min ] ?? 0 );
	update_post_meta( $post, RAFK_VOTOS, $votos );
	do_action( 'litespeed_purge_post', $post );
	return array( 'votos' => (object) $votos );
}

add_action(
	'rest_api_init',
	function () {
		register_rest_route(
			'raf-cocina/v1',
			'/voto',
			array(
				'methods'             => 'POST',
				'callback'            => 'rafk_votar',
				'permission_callback' => '__return_true', // Voto anónimo: no se guarda ningún dato personal.
				'args'                => array(
					'receta'   => array( 'required' => true, 'type' => 'integer' ),
					'minutos'  => array( 'required' => true, 'type' => 'integer' ),
					'freidora' => array( 'required' => true, 'type' => 'string' ),
					'litros'   => array( 'required' => true, 'type' => 'number' ),
					'tipo'     => array( 'required' => true, 'type' => 'string' ),
				),
			)
		);
	}
);

add_action(
	'wp_enqueue_scripts',
	function () {
		if ( ! rafk_es_receta() ) {
			return;
		}
		wp_enqueue_style( 'raf-cocina', plugins_url( 'cocina.css', __FILE__ ), array(), RAFK_VERSION );
		wp_enqueue_script( 'raf-cocina', plugins_url( 'cocina.js', __FILE__ ), array(), RAFK_VERSION, true );
	}
);

// Los datos van como JSON en la página, no como script: así LiteSpeed no los retrasa ni los reordena.
add_action(
	'wp_footer',
	function () {
		if ( ! rafk_es_receta() ) {
			return;
		}
		$id    = get_queried_object_id();
		$datos = array(
			'receta'   => $id,
			'votos'    => (object) rafk_votos( $id ),
			'api'      => esc_url_raw( rest_url( 'raf-cocina/v1/voto' ) ),
			'modelos'  => plugins_url( 'modelos.json', __FILE__ ) . '?ver=' . RAFK_VERSION,
			'etiqueta' => RAFK_ETIQUETA,
			'web'      => home_url( '/' ),
		);
		echo '<script type="application/json" id="rafk-datos">' . wp_json_encode( $datos, JSON_HEX_TAG | JSON_HEX_AMP ) . '</script>';
	},
	5
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafk_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafk_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafk_vaciar_cache' );
