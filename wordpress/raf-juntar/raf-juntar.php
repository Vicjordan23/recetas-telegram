<?php
/**
 * Plugin Name: RAF Juntar (opiniones repetidas)
 * Description: Lleva los análisis casi repetidos al análisis bueno del mismo modelo (redirección 301), cambia los enlaces internos y los quita de los listados y del mapa del sitio. No borra ni modifica nada: al desactivarlo las páginas viejas vuelven.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Página vieja => página que se queda. Con «true», la que se queda tiene un apartado con el id de la vieja
 * (mejoras/juntar/) y se llega directamente a él. Una página que se queda no puede estar también en la izquierda.
 */
function rafj_mapa() {
	return array(
		// Tanda 1, 22/12/2026.
		'cosori-8-5l-doble-cesta-ventana-review'                       => array( 'cosori-doble-cesta-8-5l-ventana-review', false ),
		'cosori-turbo-blaze-6l-9-en-1-review'                          => array( 'cosori-turbo-blaze', false ),
		'medion-e40-xl-md11740-5-2l-freidora-de-aire-review'           => array( 'medion-e40-xl-md11740-review', false ),
		'cecotec-cecofry-duolevel-10000-duosize-10l-review'            => array( 'cecotec-cecofry-duolevel-10000-review', true ),
		'cecotec-cecofry-advance-9l-digital-review'                    => array( 'cecotec-cecofry-advance-9000-window-total-review', true ),
		'cecotec-cecofry-grill-duoheat-6500-review'                    => array( 'cecotec-cecofry-grill-duoheat-6500-plus-review', true ),
		'ninja-max-2-cajones-independientes-review'                    => array( 'ninja-foodi-max-9-5l-analisis-y-opinion', true ),
		'ninja-freidora-6-2l-cajon-familiar-review'                    => array( 'ninja-max-pro-6-2l-analisis-y-opinion', true ),
		'philips-airfryer-dualbasket-review'                           => array( 'philips-serie-3000-doble-cesta-9l-review', true ),
		'tefal-easy-fry-ey831g-7l-infrarrojos-freidora-de-aire-review' => array( 'tefal-easy-fry-ey832he0-7l-infrarrojos-freidora-de-aire-review', true ),
	);
}

/** Dirección nueva de una página vieja, o '' si no está en el mapa o la que se queda no está publicada. */
function rafj_destino( $slug ) {
	$mapa = rafj_mapa();
	if ( ! isset( $mapa[ $slug ] ) ) {
		return '';
	}
	list( $nuevo, $apartado ) = $mapa[ $slug ];
	$p = get_page_by_path( $nuevo, OBJECT, 'post' );
	if ( ! $p || 'publish' !== $p->post_status ) {
		return '';
	}
	return home_url( '/' . $nuevo . '/' ) . ( $apartado ? '#' . $slug : '' );
}

add_action(
	'template_redirect',
	function () {
		if ( ! is_singular( 'post' ) || is_preview() ) {
			return;
		}
		$url = rafj_destino( get_post_field( 'post_name', get_queried_object_id() ) );
		if ( $url ) {
			wp_safe_redirect( $url, 301, 'RAF Juntar' );
			exit;
		}
	},
	1
);

/** Los enlaces de otras entradas van directos a la página que se queda, sin pasar por la redirección. */
add_filter(
	'the_content',
	function ( $html ) {
		foreach ( rafj_mapa() as $viejo => $nuevo ) {
			if ( false === strpos( $html, '/' . $viejo . '/' ) ) {
				continue;
			}
			$url  = rafj_destino( $viejo );
			$html = $url ? str_replace( 'href="' . home_url( '/' . $viejo . '/' ) . '"', 'href="' . esc_url( $url ) . '"', $html ) : $html;
		}
		return $html;
	},
	99
);

/** Ids de las páginas viejas que ahora mismo se redirigen. */
function rafj_ids() {
	static $ids = null;
	if ( null === $ids ) {
		$ids = array();
		foreach ( array_keys( rafj_mapa() ) as $viejo ) {
			$p = rafj_destino( $viejo ) ? get_page_by_path( $viejo, OBJECT, 'post' ) : null;
			if ( $p ) {
				$ids[] = (int) $p->ID;
			}
		}
	}
	return $ids;
}

/** Fuera de portada, categorías, buscador y canales RSS. */
add_action(
	'pre_get_posts',
	function ( $q ) {
		if ( ! is_admin() && $q->is_main_query() && ( $q->is_home() || $q->is_archive() || $q->is_search() || $q->is_feed() ) ) {
			$q->set( 'post__not_in', array_merge( (array) $q->get( 'post__not_in' ), rafj_ids() ) );
		}
	}
);

/** Fuera del mapa del sitio de Rank Math. */
add_filter(
	'rank_math/sitemap/entry',
	function ( $url, $tipo, $objeto ) {
		return 'post' === $tipo && isset( $objeto->ID ) && in_array( (int) $objeto->ID, rafj_ids(), true ) ? false : $url;
	},
	10,
	3
);

/** Al activar o quitar: vaciar la caché de páginas y el mapa del sitio guardado. */
function rafj_vaciar() {
	do_action( 'litespeed_purge_all' );
	if ( is_callable( array( '\RankMath\Sitemap\Cache', 'invalidate_storage' ) ) ) {
		\RankMath\Sitemap\Cache::invalidate_storage();
	}
}
register_activation_hook( __FILE__, 'rafj_vaciar' );
register_deactivation_hook( __FILE__, 'rafj_vaciar' );
