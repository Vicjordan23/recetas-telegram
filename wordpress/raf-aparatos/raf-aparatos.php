<?php
/**
 * Plugin Name: RAF Aparatos (olla lenta, olla rápida, robot, panificadora y Ninja Creami)
 * Description: Añade al menú lateral el grupo «Otros aparatos» y a la portada un recuadro con sus recetas. Solo enseña lo que esté publicado. No modifica nada guardado: al desactivarlo, el menú y la portada vuelven a ser los de antes.
 * Version: 1.1.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Categoría => icono, nombre en el menú y guía a la que enlaza. */
function rafap_aparatos() {
	return array(
		'olla-lenta'      => array( '🍲', 'Olla lenta (Crockpot)', 'olla-lenta-tiempos-y-recetas' ),
		'olla-rapida'     => array( '⏱️', 'Olla rápida', 'olla-rapida-tiempos-y-recetas' ),
		'robot-de-cocina' => array( '🥣', 'Robot (Thermomix, Mambo…)', 'robot-de-cocina-tiempos-y-recetas' ),
		'panificadora'    => array( '🍞', 'Panificadora', 'panificadora-recetas-y-tabla' ),
		'ninja-creami'    => array( '🍦', 'Ninja Creami', 'ninja-creami-como-funciona-y-recetas' ),
	);
}

/** Dirección de una entrada publicada, o cadena vacía. */
function rafap_url( $slug ) {
	$p = get_page_by_path( $slug, OBJECT, 'post' );
	return $p && 'publish' === $p->post_status ? get_permalink( $p ) : '';
}

function rafap_enlaces() {
	$html = '';
	foreach ( rafap_aparatos() as $a ) {
		$url = rafap_url( $a[2] );
		if ( $url ) {
			$html .= '<a href="' . esc_url( $url ) . '">' . $a[0] . ' ' . esc_html( $a[1] ) . '</a>';
		}
	}
	return $html;
}

/** Recuadro de la portada: dos recetas de cada aparato, con las tarjetas de RAF Chollo. Pocas, para que siga mandando la freidora. */
function rafap_portada() {
	$tarjetas = '';
	$cuantas  = count( array_filter( rafap_aparatos(), function ( $a ) { return '' !== rafap_url( $a[2] ); } ) ) > 2 ? 2 : 4;
	foreach ( rafap_aparatos() as $cat => $a ) {
		$consulta = array(
			'category_name'       => $cat,
			'posts_per_page'      => $cuantas,
			'post_status'         => 'publish',
			'no_found_rows'       => true,
			'ignore_sticky_posts' => true,
		);
		foreach ( get_posts( $consulta ) as $p ) {
			$foto = get_the_post_thumbnail_url( $p, 'medium_large' );
			if ( $foto ) {
				$tarjetas .= '<a class="raf2-card raf2-rec" href="' . esc_url( get_permalink( $p ) ) . '"><img data-no-lazy="1" loading="lazy" width="400" height="300" src="' . esc_url( $foto ) . '" alt=""><span class="raf2-nom">' . esc_html( html_entity_decode( get_the_title( $p ), ENT_QUOTES, 'UTF-8' ) ) . '</span></a>';
			}
		}
	}
	$enlaces = rafap_enlaces();
	if ( ! $tarjetas || ! $enlaces ) {
		return '';
	}
	return '<div class="raf2-sec" id="otros-aparatos"><div class="raf2-h"><h2>🍲 Recetas para otros aparatos</h2></div><nav class="rafap-guias" aria-label="Guías por aparato">' . $enlaces . '</nav><div class="raf2-grid">' . $tarjetas . '</div></div>';
}

/** Cambios sobre la página ya montada, como hace RAF Secciones. Si algo no se encuentra, se deja igual. */
function rafap_pagina( $html ) {
	$enlaces = $GLOBALS['rafap_enlaces'] ?? '';
	$lado    = strpos( $html, '<aside class="raf2 raf2-lado"' );
	if ( $enlaces && false !== $lado ) {
		$todas = strpos( $html, '<a href="' . home_url( '/todas-las-recetas/' ) . '">📋', $lado );
		$fin   = strpos( $html, '</aside>', $lado );
		if ( false !== $todas && $todas < $fin ) {
			$html = substr_replace( $html, '<div class="rafsec-dietas"><b>Otros aparatos</b>' . $enlaces . '</div>', $todas, 0 );
		}
	}
	$panel = $GLOBALS['rafap_portada'] ?? '';
	$guias = $panel ? strpos( $html, '<div class="raf2-sec" id="guias"' ) : false;
	return false === $guias ? $html : substr_replace( $html, $panel, $guias, 0 );
}

add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		// Se preparan antes: dentro del búfer no conviene consultar la base de datos.
		$GLOBALS['rafap_enlaces'] = rafap_enlaces();
		$GLOBALS['rafap_portada'] = is_front_page() ? rafap_portada() : '';
		ob_start( 'rafap_pagina' );
	},
	2 // Después de RAF Secciones, para que sea él quien ponga el icono y el color del título.
);

add_action(
	'wp_head',
	function () {
		// En estas recetas no pintan nada los recuadros que hablan de la freidora del lector.
		if ( is_single() && in_category( array_keys( rafap_aparatos() ) ) ) {
			echo '<style>#mi-freidora,#minutos-reales,.rafat-estreno{display:none !important}</style>';
		}
		if ( is_front_page() ) {
			echo '<style>.home .raf2 #otros-aparatos{--c:#5b3a8c;--f:#f5f1fb}.rafap-guias{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 16px}.rafap-guias a{padding:9px 16px;border:2px solid #5b3a8c;border-radius:99px;background:#fff;color:#5b3a8c !important;font-weight:700;text-decoration:none}.rafap-guias a:hover,.rafap-guias a:focus-visible{background:#5b3a8c;color:#fff !important}</style>';
		}
	}
);

/** Al activarlo o desactivarlo, las páginas en caché llevarían todavía el menú anterior. */
foreach ( array( 'activated_plugin', 'deactivated_plugin' ) as $rafap_aviso ) {
	add_action(
		$rafap_aviso,
		function ( $plugin ) {
			if ( plugin_basename( __FILE__ ) === $plugin ) {
				do_action( 'litespeed_purge_all' );
			}
		}
	);
}
