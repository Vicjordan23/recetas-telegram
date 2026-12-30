<?php
/**
 * Plugin Name: RAF Personas (para quién cocinas)
 * Description: Apartado «Para quién cocinas»: estudiantes, vivir solo, en pareja y personas mayores. [raf_persona tipo="estudiantes|solo|pareja|mayores"] pinta el menú de la semana, la lista de la compra y las recetas; [raf_personas] pinta las cuatro puertas. Añade el grupo al menú lateral y un recuadro a la portada. No modifica nada guardado: al desactivarlo, menú y portada vuelven a ser los de antes (pasa antes a borrador sus cinco páginas).
 * Version: 1.0.2
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFPE_VERSION = '1.0.2';
const RAFPE_PORTADA = 'recetas-freidora-de-aire-para-cada-persona';
const RAFPE_DIAS    = array( 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo' );

function rafpe_datos() {
	static $datos = null;
	if ( null === $datos ) {
		$datos = require __DIR__ . '/datos.php';
	}
	return $datos;
}

/** Dirección de una página o entrada publicada, o cadena vacía. */
function rafpe_url( $slug, $tipo = 'page' ) {
	$p = get_page_by_path( $slug, OBJECT, $tipo );
	return $p && 'publish' === $p->post_status ? get_permalink( $p ) : '';
}

/** Receta publicada a partir del nombre corto de datos.php, o null. */
function rafpe_receta( $slug ) {
	static $vistas = array();
	if ( ! array_key_exists( $slug, $vistas ) ) {
		$entero          = preg_match( '~(freidora-de-aire|airfryer|air-fryer)~', $slug ) ? $slug : $slug . '-en-freidora-de-aire';
		$p               = get_page_by_path( $entero, OBJECT, 'post' );
		$vistas[ $slug ] = $p && 'publish' === $p->post_status ? $p : null;
	}
	return $vistas[ $slug ];
}

function rafpe_nombre( $p ) {
	$t = html_entity_decode( get_the_title( $p ), ENT_QUOTES, 'UTF-8' );
	return preg_replace( '~\s*(:|\s(en|a la|para)\s+(la\s+)?(freidora( de aire)?|air ?fryer)\b).*$~iu', '', $t );
}

/** Calorías que ya calcula RAF Nutrición; si no está, no se dice nada. */
function rafpe_kcal( $p ) {
	$n = function_exists( 'rafnu_datos' ) ? ( rafnu_datos()[ $p->post_name ] ?? null ) : null;
	return $n ? (int) $n[0] . ' kcal por ' . $n[4] : '';
}

function rafpe_plato( $plato, $momento ) {
	$h = '<div class="rafpe-plato"><small>' . $momento . '</small>';
	if ( is_string( $plato ) ) {
		return $h . '<strong class="rafpe-hecho">♻️ ' . esc_html( $plato ) . '</strong></div>';
	}
	$p = rafpe_receta( $plato[0] );
	if ( ! $p ) {
		return '';
	}
	$datos = array_filter( array( '⏱️ ' . (int) $plato[1] . ' min', rafpe_kcal( $p ), 'Cocina ' . (int) $plato[2] . ( 1 === $plato[2] ? ' ración' : ' raciones' ) ) );
	return $h . '<a href="' . esc_url( get_permalink( $p ) ) . '">' . get_the_post_thumbnail( $p, 'medium', array( 'alt' => '', 'loading' => 'lazy' ) ) . '<strong>' . esc_html( rafpe_nombre( $p ) ) . '</strong></a>'
		. '<span>' . implode( ' · ', $datos ) . '</span>' . ( empty( $plato[3] ) ? '' : '<em>' . esc_html( $plato[3] ) . '</em>' ) . '</div>';
}

/** Las cuatro puertas. $actual marca la página en la que ya estás. */
function rafpe_puertas( $actual = '' ) {
	$h = '';
	foreach ( rafpe_datos() as $tipo => $d ) {
		$url = rafpe_url( $d['pagina'] );
		if ( $url ) {
			$dentro = '<b aria-hidden="true">' . $d['icono'] . '</b><strong>' . $d['nombre'] . '</strong><span>' . $d['corto'] . '</span>';
			$h     .= $tipo === $actual ? '<span class="rafpe-puerta" aria-current="page">' . $dentro . '</span>' : '<a class="rafpe-puerta" href="' . esc_url( $url ) . '">' . $dentro . '</a>';
		}
	}
	return $h ? '<nav class="rafpe-puertas" aria-label="Para quién cocinas">' . $h . '</nav>' : '';
}

function rafpe_persona( $atributos ) {
	$tipo = shortcode_atts( array( 'tipo' => '' ), $atributos )['tipo'];
	$d    = rafpe_datos()[ $tipo ] ?? null;
	if ( ! $d ) {
		return '';
	}
	$h = '<div class="rafpe-hoja"><h2>🗓️ Menú de la semana</h2><p class="rafpe-para">' . esc_html( $d['para'] ) . '</p><div class="rafpe-semana">';
	foreach ( $d['menu'] as $i => $dia ) {
		$h .= '<section class="rafpe-dia"><h3>' . RAFPE_DIAS[ $i ] . '</h3>' . rafpe_plato( $dia[0], 'Comida' ) . rafpe_plato( $dia[1], 'Cena' ) . '</section>';
	}
	if ( isset( $d['postre'] ) ) {
		$h .= '<section class="rafpe-dia"><h3>Y de postre</h3>' . rafpe_plato( $d['postre'], 'Postre' ) . '</section>';
	}
	$h .= '</div><h2>🛒 Lista de la compra</h2><p class="rafpe-para">Marca lo que ya tienes en casa. Lo demás es lo que falta.</p><div class="rafpe-compra">';
	foreach ( $d['compra'] as $zona => $cosas ) {
		$h .= '<fieldset><legend>' . $zona . '</legend>';
		foreach ( $cosas as $c ) {
			$h .= '<label><input type="checkbox"> <span>' . esc_html( $c ) . '</span></label>';
		}
		$h .= '</fieldset>';
	}
	$h .= '</div></div><p class="rafpe-botones"><button type="button" data-rafpe="whatsapp">📲 Enviarme la compra por WhatsApp</button><button type="button" data-rafpe="imprimir">🖨️ Imprimir el plan</button></p>';
	foreach ( $d['mas'] as $titulo => $slugs ) {
		$fichas = '';
		foreach ( $slugs as $s ) {
			$p = rafpe_receta( $s );
			if ( $p ) {
				$fichas .= '<li><a href="' . esc_url( get_permalink( $p ) ) . '">' . get_the_post_thumbnail( $p, 'medium', array( 'alt' => '', 'loading' => 'lazy' ) ) . '<strong>' . esc_html( rafpe_nombre( $p ) ) . '</strong><span>' . rafpe_kcal( $p ) . '</span></a></li>';
			}
		}
		$h .= $fichas ? '<h2>' . $titulo . '</h2><ul class="rafpe-lista">' . $fichas . '</ul>' : '';
	}
	$guia = rafpe_url( $d['guia'][0], 'post' );
	$menu = rafpe_url( 'menu-semanal-freidora-de-aire' );
	$h   .= '<div class="rafpe-sigue">' . ( $guia ? '<a href="' . esc_url( $guia ) . '">🍟 ' . esc_html( $d['guia'][1] ) . '</a>' : '' )
		. ( $menu ? '<a href="' . esc_url( $menu ) . '">🔀 Hacer otro menú con más recetas</a>' : '' )
		. '<a href="https://t.me/recetasdeairfryer_es" rel="noopener" target="_blank">✈️ Recetas y ofertas en Telegram</a></div>';
	return $h . '<h2>¿Cocinas para otra persona?</h2>' . rafpe_puertas( $tipo ) . '<p class="rafpe-nota">Las calorías son aproximadas y no cuentan el pan, el arroz ni la ensalada que añadas. Este plan es una idea para organizarse, no una dieta ni un consejo médico.</p>';
}
add_shortcode( 'raf_persona', 'rafpe_persona' );
add_shortcode(
	'raf_personas',
	function () {
		return rafpe_puertas();
	}
);

/* ---------- Menú lateral y portada ---------- */

function rafpe_enlaces() {
	$h = '';
	foreach ( rafpe_datos() as $d ) {
		$url = rafpe_url( $d['pagina'] );
		$h  .= $url ? '<a href="' . esc_url( $url ) . '">' . $d['icono'] . ' ' . $d['nombre'] . '</a>' : '';
	}
	return $h;
}

/** Cambios sobre la página ya montada, como hace RAF Aparatos. Si algo no se encuentra, se deja igual. */
function rafpe_pagina( $html ) {
	$enlaces = $GLOBALS['rafpe_enlaces'] ?? '';
	$lado    = strpos( $html, '<aside class="raf2 raf2-lado"' );
	if ( $enlaces && false !== $lado ) {
		$todas = strpos( $html, '<a href="' . home_url( '/todas-las-recetas/' ) . '">📋', $lado );
		$antes = strpos( $html, '<div class="rafsec-dietas">', $lado );
		$fin   = strpos( $html, '</aside>', $lado );
		$sitio = false !== $antes && $antes < $fin ? $antes : $todas; // El primero de los grupos.
		if ( false !== $sitio && $sitio < $fin ) {
			$html = substr_replace( $html, '<div class="rafsec-dietas"><b>Para quién cocinas</b>' . $enlaces . '</div>', $sitio, 0 );
		}
	}
	$panel = $GLOBALS['rafpe_panel'] ?? '';
	if ( $panel ) {
		foreach ( array( 'otros-aparatos', 'guias' ) as $id ) {
			$sitio = strpos( $html, '<div class="raf2-sec" id="' . $id . '"' );
			if ( false !== $sitio ) {
				return substr_replace( $html, $panel, $sitio, 0 );
			}
		}
	}
	return $html;
}

add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		// Se preparan antes: dentro del búfer no conviene consultar la base de datos.
		$GLOBALS['rafpe_enlaces'] = rafpe_enlaces();
		$puertas                  = is_front_page() ? rafpe_puertas() : '';
		$GLOBALS['rafpe_panel']   = $puertas ? '<div class="raf2-sec" id="para-quien"><div class="raf2-h"><h2>🧑‍🍳 ¿Para quién cocinas?</h2></div>' . $puertas . '</div>' : '';
		ob_start( 'rafpe_pagina' );
	},
	1 // Por fuera de los demás: así encuentra ya puestos los otros grupos y se coloca el primero.
);

add_action(
	'wp_enqueue_scripts',
	function () {
		$paginas = array_column( rafpe_datos(), 'pagina' );
		if ( is_front_page() || is_page( array_merge( $paginas, array( RAFPE_PORTADA ) ) ) ) {
			wp_enqueue_style( 'raf-personas', plugins_url( 'personas.css', __FILE__ ), array(), RAFPE_VERSION );
		}
		if ( is_page( $paginas ) ) {
			wp_enqueue_script( 'raf-personas', plugins_url( 'personas.js', __FILE__ ), array(), RAFPE_VERSION, true );
		}
	}
);

/** Al activarlo o desactivarlo, las páginas en caché llevarían todavía el menú anterior. */
function rafpe_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafpe_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafpe_vaciar_cache' );
