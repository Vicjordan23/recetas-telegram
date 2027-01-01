<?php
/**
 * Plugin Name: RAF Receta (ingredientes y pasos a mano)
 * Description: En cada receta, arriba salen dos botones («Ingredientes» y «Pasos») en vez de uno, y en el móvil una barra fija abajo lleva a los ingredientes, a los pasos y a las ofertas. No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.0.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Marca el apartado de ingredientes y cambia el botón de arriba. Si falta algo, deja la receta igual. */
function rafr_receta( $html ) {
	if ( false === strpos( $html, 'id="af-pasos"' ) || false !== strpos( $html, 'id="raf-ingredientes"' ) ) {
		return $html;
	}
	$con = preg_replace( '~<h2(?![^>]*\sid=)([^>]*>[^<]*Ingredientes)~u', '<h2 id="raf-ingredientes"$1', $html, 1, $n );
	if ( ! $n || null === $con ) {
		return $html;
	}
	$dos = '<div class="rafr-ir"><a href="#raf-ingredientes">🛒 Ingredientes</a><a href="#af-pasos">👩‍🍳 Pasos</a></div>';
	return preg_replace( '~<a\b(?=[^>]*\braf-main-cta\b)(?=[^>]*href="#af-pasos")[^>]*>[^<]*</a>~', $dos, $con, 1 ) ?? $html;
}

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() || has_category( array( 'guias', 'reviews' ) ) ) {
			return $html;
		}
		return rafr_receta( $html );
	},
	9990
);

/** La barra de abajo la pinta RAF Chollo fuera del texto: se cambia con la página ya montada. */
function rafr_barra( $html ) {
	if ( false === strpos( $html, 'id="raf-ingredientes"' ) ) {
		return $html;
	}
	return preg_replace(
		'~<div class="raf2 raf2-fija">\s*(<a\b[^>]*>)[^<]*</a>\s*</div>~',
		'<div class="raf2 raf2-fija rafr-fija"><a class="rafr-gris" href="#raf-ingredientes">Ingredientes</a><a class="rafr-gris" href="#af-pasos">Pasos</a>$1🔥 Ofertas</a></div>',
		$html,
		1
	) ?? $html;
}

add_action(
	'template_redirect',
	function () {
		if ( ! is_feed() && is_singular( 'post' ) && ! has_category( array( 'guias', 'reviews' ) ) ) {
			ob_start( 'rafr_barra' );
		}
	},
	3
);

add_action(
	'wp_head',
	function () {
		// En el móvil, «Cookies» y «subir» quedaban encima de la barra fija y tapaban sus botones.
		echo '<style id="rafr-barra">@media(max-width:900px){body:has(.raf2-fija) #raf-cc-open{bottom:72px!important}body:has(.raf2-fija) #raf-top{bottom:76px!important}}</style>';
		if ( is_singular( 'post' ) ) {
			echo '<style id="raf-receta">.rafr-ir{display:flex;gap:10px;max-width:560px;margin:22px auto 0;padding:0 14px}'
				. '.rafr-ir a{flex:1;display:flex;align-items:center;justify-content:center;min-height:52px;padding:0 10px;border-radius:14px;background:#7c1d14;border:2px solid #7c1d14;color:#fff!important;font-size:17px;font-weight:800;text-decoration:none!important}'
				. '.rafr-ir a+a{background:#fff;color:#7c1d14!important}.rafr-ir a:focus-visible{outline:3px solid #d9a441;outline-offset:2px}'
				. '#raf-ingredientes,#af-pasos{scroll-margin-top:84px}'
				. '@media(max-width:900px){.raf2-fija.rafr-fija{display:flex;gap:8px}}.raf2.raf2-fija.rafr-fija a{flex:1;padding:11px 4px;font-size:14px;white-space:nowrap}'
				. '.raf2.raf2-fija.rafr-fija a.rafr-gris{background:#7c1d14}</style>';
		}
	},
	99
);

function rafr_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafr_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafr_vaciar_cache' );
