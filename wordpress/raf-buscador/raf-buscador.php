<?php
/**
 * Plugin Name: RAF Buscador (resultados en tarjetas)
 * Description: Los resultados del buscador salen en tarjetas pequeñas, primero lo que empieza por lo buscado, con botones para quedarse solo con recetas, guías u opiniones, y con ideas cuando no hay nada. No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.0.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Botones: valor de la dirección => texto y categoría. */
function rafbu_tipos() {
	return array(
		''         => array( 'Todo', '' ),
		'recetas'  => array( '🍽️ Recetas', 'recetas' ),
		'guias'    => array( '⚖️ Guías', 'guias' ),
		'opinion'  => array( '🔎 Opiniones', 'reviews' ),
	);
}

function rafbu_tipo() {
	$t = isset( $_GET['tipo'] ) ? sanitize_key( wp_unslash( $_GET['tipo'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	return isset( rafbu_tipos()[ $t ] ) ? $t : '';
}

add_action(
	'pre_get_posts',
	function ( $q ) {
		if ( is_admin() || ! $q->is_main_query() || ! $q->is_search() || $q->is_feed() ) {
			return;
		}
		$q->set( 'posts_per_page', 24 );
		if ( rafbu_tipo() ) {
			$q->set( 'category_name', rafbu_tipos()[ rafbu_tipo() ][1] );
		}
	}
);

/** «pollo» enseña antes «Pollo entero…» que «Arroz con pollo», y antes la freidora que los demás aparatos. */
add_filter(
	'posts_search_orderby',
	function ( $orden, $q ) {
		global $wpdb;
		$s = trim( (string) $q->get( 's' ) );
		if ( is_admin() || ! $q->is_main_query() || '' === $s ) {
			return $orden;
		}
		$titulo = $wpdb->posts . '.post_title';
		$nuevo  = $wpdb->prepare( "($titulo LIKE %s) DESC, ($titulo LIKE %s AND $titulo LIKE %s) DESC", $wpdb->esc_like( $s ) . '%', '%' . $wpdb->esc_like( $s ) . '%', '%freidora%' ); // phpcs:ignore
		return $nuevo . ( $orden ? ', ' . $orden : '' );
	},
	10,
	2
);

function rafbu_botones() {
	$s   = get_search_query( false );
	$out = '';
	foreach ( rafbu_tipos() as $t => $x ) {
		$url  = add_query_arg( array_filter( array( 's' => rawurlencode( $s ), 'tipo' => $t ) ), home_url( '/' ) );
		$out .= '<a href="' . esc_url( $url ) . '"' . ( rafbu_tipo() === $t ? ' aria-current="true"' : '' ) . ' rel="nofollow">' . esc_html( $x[0] ) . '</a>';
	}
	return '<nav class="rafbu-tipos" aria-label="Filtrar resultados">' . $out . '</nav>';
}

add_action(
	'loop_start',
	function ( $q ) {
		if ( ! $q->is_main_query() || ! $q->is_search() || is_admin() || is_feed() ) {
			return;
		}
		$n = (int) $q->found_posts;
		echo rafbu_botones() . '<p class="rafbu-cuantos">' . esc_html( number_format_i18n( $n ) . ( 1 === $n ? ' resultado' : ' resultados' ) ) . '</p>'; // phpcs:ignore
	}
);

/** Sin resultados: los filtros, si había uno puesto, y por dónde seguir. */
add_action(
	'generate_before_main_content',
	function () {
		if ( ! is_search() || have_posts() ) {
			return;
		}
		$ideas = array(
			'que-cocino-con-lo-que-tengo'                     => '🧺 ¿Qué cocino con lo que tengo?',
			'todas-las-recetas'                               => '📖 Todas las recetas',
			'tiempos-y-temperatura-de-freidora-de-aire-tabla-2026' => '⏱️ Tabla de tiempos',
			'category/guias'                                  => '⚖️ Guías de compra',
		);
		$li = '';
		foreach ( $ideas as $ruta => $texto ) {
			$li .= '<a href="' . esc_url( home_url( "/$ruta/" ) ) . '">' . $texto . '</a>';
		}
		echo ( rafbu_tipo() ? rafbu_botones() : '' ) . '<div class="rafbu-nada"><p>Prueba con una sola palabra, por ejemplo «pollo» o «patatas», o sigue por aquí:</p><nav class="rafbu-tipos" aria-label="Por dónde seguir">' . $li . '</nav></div>'; // phpcs:ignore
	}
);

/** Las fotos se pintan a unos 300 px: no hace falta bajar la grande. */
add_filter(
	'wp_get_attachment_image_attributes',
	function ( $a ) {
		if ( is_search() && ! empty( $a['srcset'] ) ) {
			$a['sizes'] = '(max-width:767px) 46vw, 300px';
		}
		return $a;
	}
);

add_action(
	'wp_head',
	function () {
		if ( ! is_search() ) {
			return;
		}
		echo '<style id="raf-buscador">' . file_get_contents( __DIR__ . '/buscador.css' ) . '</style>'; // phpcs:ignore
	},
	99
);

function rafbu_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafbu_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafbu_vaciar_cache' );
